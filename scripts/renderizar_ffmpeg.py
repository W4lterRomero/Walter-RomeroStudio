"""Motor de render Pro basado 100% en FFmpeg + ASS (calidad estudio, cero bloqueos).

Incluye:
- Limpieza y nivelacion automatica de voz (highpass + afftdn + acompressor + loudnorm -16 LUFS)
- Nivelacion automatica de memes (-22 LUFS = -6 dB respecto a la voz, cero saltos bruscos)
- Musica de fondo Lo-Fi suave (-26 dB) en bucle debajo de la voz
- Recorte opcional de barra del navegador / barra de tareas de Windows (recorteEscritorio)
- Gancho inicial de alto impacto (gancho) mostrando el resultado en los primeros segundos
- Subtitulos sin solapamientos (modo "gancho" para YouTube 16:9 o "todo" para Shorts) + .srt limpio
- Zooms suaves, capitulos, teclas gamer HUD, badges, efectos (error/flash), memes PiP y SFX.

Uso:
    python scripts/renderizar_ffmpeg.py grabaciones/nuevas/mi_video.plan.json [--formato youtube|short|ambos] [--sufijo _v3]
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
BRAND_LOGO = RAIZ / "brand" / "logo.jpg"
BRAND_INTRO_MUSIC = RAIZ / "brand" / "intro_music.mp3"
BRAND_BGM = RAIZ / "brand" / "bgm_lofi.mp3"
BRAND_RNNOISE = RAIZ / "brand" / "rnnoise_voz.rnnn"
VIDEOS_FINALES = RAIZ / "videos_finales"

INTRO_SEG = 2.0
OUTRO_SEG = 5.0


def encontrar_bin(nombre: str) -> str:
    encontrado = shutil.which(nombre)
    if encontrado:
        return encontrado
    base = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    for p in base.rglob(f"{nombre}.exe"):
        return str(p)
    raise FileNotFoundError(f"No se encontro {nombre}.exe")


def duracion_media(ffprobe: str, archivo: Path) -> float:
    out = subprocess.check_output(
        [ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(archivo)],
        text=True,
    ).strip()
    return float(out)


def tiene_audio(ffprobe: str, archivo: Path) -> bool:
    out = subprocess.check_output(
        [ffprobe, "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(archivo)],
        text=True,
    ).strip()
    return bool(out)


def esc_ff_path(p: Path) -> str:
    return str(p).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")


def fmt_ass_time(t: float) -> str:
    t = max(0.0, t)
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def fmt_srt_time(t: float) -> str:
    t = max(0.0, t)
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = int(t % 60)
    ms = int(round((t % 1) * 1000))
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def esc_ass(txt: str) -> str:
    return txt.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}").replace("\n", "\\N")


def aplicar_correcciones_frase(texto: str, correcciones_frase: dict[str, str]) -> str:
    for k, v in correcciones_frase.items():
        texto = re.sub(re.escape(k), v, texto, flags=re.IGNORECASE)
    return texto


def mapear_palabras(ffprobe: str, trans: dict, cortes: list[dict], correcciones: dict[str, str]) -> list[dict]:
    todas = [w for seg in trans.get("segmentos", []) for w in seg.get("words", [])]
    resultado = []
    acc = 0.0
    for c in cortes:
        if "meme" in c:
            mpath = RAIZ / c["meme"]
            dur_m = float(c.get("dur", duracion_media(ffprobe, mpath)))
            acc += dur_m
            continue
        ini, fin = float(c["inicio"]), float(c["fin"])
        for w in todas:
            ws, we = float(w["start"]), float(w["end"])
            mid = (ws + we) / 2
            if ini <= mid <= fin:
                texto = w["w"]
                for k, v in correcciones.items():
                    texto = re.sub(rf"\b{re.escape(k)}\b", v, texto, flags=re.IGNORECASE)
                texto = texto.strip()
                if not texto:
                    continue
                t0 = round(acc + max(0.0, ws - ini), 3)
                t1 = round(acc + min(fin - ini, max(we - ini, ws - ini + 0.08)), 3)
                resultado.append({"w": texto, "t": t0, "fin": t1})
        acc += fin - ini
    return resultado


def exportar_srt(palabras: list[dict], correcciones_frase: dict[str, str], offset_seg: float, salida: Path) -> None:
    lineas = []
    idx = 1
    for i in range(0, len(palabras), 8):
        grupo = palabras[i : i + 8]
        if not grupo:
            continue
        t0 = grupo[0]["t"] + offset_seg
        t1 = grupo[-1]["fin"] + offset_seg
        txt = aplicar_correcciones_frase(" ".join(p["w"] for p in grupo), correcciones_frase)
        lineas.append(f"{idx}\n{fmt_srt_time(t0)} --> {fmt_srt_time(t1)}\n{txt}\n")
        idx += 1
    salida.write_text("\n".join(lineas), encoding="utf-8")


def generar_ass(plan: dict, palabras: list[dict], W: int, H: int, vertical: bool, salida: Path) -> None:
    por_linea = 3 if vertical else 7
    sub_size = 76 if vertical else 46
    sub_margin_v = 480 if vertical else 135  # mas arriba para no tapar la barra de inventario
    cap_size = 58 if vertical else 44

    modo_sub = plan.get("subtitulos", "todo" if vertical else "gancho")
    limite_gancho = float(plan.get("subtitulosGanchoSeg", 12.0))
    corr_frase = plan.get("correccionesFrase", {})

    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Segoe UI,{sub_size},&H00F7F5F5,&H00FFE500,&H00120B0A,&H50120B0A,-1,0,0,0,100,100,0,0,{'1' if vertical else '3'},{'5' if vertical else '13'},0,2,60,60,{sub_margin_v},1
Style: Cap,Segoe UI,{cap_size},&H004AB5E5,&H004AB5E5,&H00120B0A,&H20120B0A,-1,0,0,0,100,100,2,0,3,16,0,7,55,55,55,1
Style: CapBar,Segoe UI,{cap_size},&H00FFE500,&H00FFE500,&H00FFE500,&H00FFE500,-1,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: CalloutBox,Segoe UI,36,&H00FFE500,&H00FFE500,&H00FFE500,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: CalloutTxt,Segoe UI,34,&H00120B0A,&H00120B0A,&H004AB5E5,&H004AB5E5,-1,0,0,0,100,100,1,0,3,10,0,7,0,0,0,1
Style: KeyCap,Segoe UI,46,&H00FFE500,&H00FFE500,&H00120B0A,&H18120B0A,-1,0,0,0,100,100,1,0,3,16,0,7,0,0,0,1
Style: KeyLbl,Segoe UI,32,&H00F7F5F5,&H00F7F5F5,&H00120B0A,&H35120B0A,-1,0,0,0,100,100,1,0,3,12,0,7,0,0,0,1
Style: Badge,Segoe UI,34,&H00FFE500,&H00FFE500,&H00120B0A,&H28120B0A,-1,0,0,0,100,100,2,0,3,14,0,9,40,40,120,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []

    # 1. Subtitulos dinamicos SIN SOLAPAMIENTOS (garantizado entre grupos y palabras)
    if modo_sub != "ninguno":
        sub_eventos: list[tuple[float, float, str]] = []
        for i in range(0, len(palabras), por_linea):
            grupo = palabras[i : i + por_linea]
            if not grupo:
                continue
            if modo_sub == "gancho" and grupo[0]["t"] > limite_gancho:
                continue
            # Aplicar correcciones de frase manteniendo palabras
            for j, p in enumerate(grupo):
                t0 = p["t"]
                siguiente_en_grupo = grupo[j + 1]["t"] if j + 1 < len(grupo) else p["fin"] + 0.16
                t1 = min(siguiente_en_grupo, p["fin"] + 0.25)
                if t1 <= t0 + 0.02:
                    t1 = t0 + 0.06
                partes = []
                for k, w in enumerate(grupo):
                    txt = aplicar_correcciones_frase(w["w"], corr_frase)
                    txt = esc_ass(txt.upper() if vertical else txt)
                    if k == j:
                        partes.append(r"{\c&H00FFE500&\fscx108\fscy108}" + txt + r"{\c&H00F7F5F5&\fscx100\fscy100}")
                    else:
                        partes.append(txt)
                sub_eventos.append((t0, t1, " ".join(partes)))

        # Garantia estricta: ninguna linea se solapa con la siguiente
        for idx, (t0, t1, texto) in enumerate(sub_eventos):
            if idx + 1 < len(sub_eventos):
                prox_t0 = sub_eventos[idx + 1][0]
                t1 = min(t1, prox_t0 - 0.015)
            if t1 > t0 + 0.02:
                ev.append(f"Dialogue: 2,{fmt_ass_time(t0)},{fmt_ass_time(t1)},Sub,,0,0,0,,{texto}")

    # 2. Capitulos animados
    for c in plan.get("capitulos", []):
        t0 = float(c["t"])
        dur = float(c.get("dur", 3.5))
        tit = esc_ass(c["titulo"].upper())
        y = 200 if vertical else 55
        ev.append(
            f"Dialogue: 4,{fmt_ass_time(t0)},{fmt_ass_time(t0 + dur)},Cap,,0,0,0,,"
            f"{{\\an7\\fad(220,250)\\move(-320,{y},70,{y},0,260)}}{tit}"
        )
        bar_h = 84 if vertical else 68
        ev.append(
            f"Dialogue: 5,{fmt_ass_time(t0)},{fmt_ass_time(t0 + dur)},CapBar,,0,0,0,,"
            f"{{\\an7\\fad(220,250)\\move(-334,{y-6},56,{y-6},0,260)\\p1}}m 0 0 l 12 0 l 12 {bar_h} l 0 {bar_h}{{\\p0}}"
        )

    # 3. Callouts (solo si estan definidos)
    for c in plan.get("callouts", []):
        t0 = float(c["t"])
        dur = float(c.get("dur", 3.0))
        x, y, bw, bh, b = int(c["x"] * W), int(c["y"] * H), int(c["w"] * W), int(c["h"] * H), 5
        marco = f"m 0 0 l {bw} 0 l {bw} {bh} l 0 {bh} m {b} {b} l {b} {bh-b} l {bw-b} {bh-b} l {bw-b} {b}"
        ev.append(
            f"Dialogue: 3,{fmt_ass_time(t0)},{fmt_ass_time(t0 + dur)},CalloutBox,,0,0,0,,"
            f"{{\\an7\\pos({x},{y})\\fad(180,200)\\p1}}{marco}{{\\p0}}"
        )
        if c.get("texto"):
            ev.append(
                f"Dialogue: 4,{fmt_ass_time(t0)},{fmt_ass_time(t0 + dur)},CalloutTxt,,0,0,0,,"
                f"{{\\an7\\pos({x},{y + bh + 12})\\fad(180,200)}}{esc_ass(c['texto'])}"
            )

    # 4. Indicadores de tecla gamer (HUD practico)
    for k in plan.get("teclas", []):
        t0 = float(k["t"])
        dur = float(k.get("dur", 2.4))
        tecla = esc_ass(k["tecla"].upper())
        kx, ky = 70, (H - 230 if not vertical else 360)
        ev.append(
            f"Dialogue: 5,{fmt_ass_time(t0)},{fmt_ass_time(t0 + dur)},KeyCap,,0,0,0,,"
            f"{{\\an7\\fad(150,200)\\move({kx},{ky+40},{kx},{ky},0,180)}}[ {tecla} ]"
        )
        if k.get("texto"):
            ev.append(
                f"Dialogue: 5,{fmt_ass_time(t0)},{fmt_ass_time(t0 + dur)},KeyLbl,,0,0,0,,"
                f"{{\\an7\\fad(150,200)\\move({kx+120},{ky+48},{kx+120},{ky+8},0,180)}}{esc_ass(k['texto'])}"
            )

    # 5. Badges flotantes
    for b in plan.get("badges", []):
        t0 = float(b["t"])
        dur = float(b.get("dur", 2.6))
        txt = esc_ass(b["texto"].upper())
        bx, by = W - 40, (120 if not vertical else 260)
        ev.append(
            f"Dialogue: 4,{fmt_ass_time(t0)},{fmt_ass_time(t0 + dur)},Badge,,0,0,0,,"
            f"{{\\an9\\fad(160,180)\\move({W+220},{by},{bx},{by},0,200)}}{txt}"
        )

    salida.write_text(header + "\n".join(ev) + "\n", encoding="utf-8")


def filtro_recorte_escritorio(plan: dict, W: int, H: int, fps: int, vertical: bool) -> str:
    rec = plan.get("recorteEscritorio")
    pre = ""
    if rec:
        top = int(rec.get("top", 0))
        bot = int(rec.get("bottom", 0))
        left = int(rec.get("left", 0))
        right = int(rec.get("right", 0))
        pre = f"crop=iw-{left+right}:ih-{top+bot}:{left}:{top},"
    if vertical:
        enc_x = float(plan.get("encuadreShort", {}).get("x", 0.5))
        return f"{pre}scale=-2:{H},crop={W}:{H}:x='max(0,min(iw-{W},iw*{enc_x:.3f}-{W}/2))':y=0,fps={fps},setsar=1"
    # Mantiene el 100% del ancho visible (sin cortar bordes del editor) sobre el fondo oscuro del canal
    return f"{pre}scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=0x0A0B12,fps={fps},setsar=1"


def crear_gancho(ffmpeg: str, video: Path, plan: dict, W: int, H: int, fps: int, vertical: bool, tmp: Path) -> Path:
    g = plan["gancho"]
    ini = float(g["inicio"])
    dur = float(g["fin"]) - ini
    texto = g.get("texto", "CREA TUS PROPIOS EMOTES").replace("'", "")
    sub = g.get("subtitulo", "EDITOR DE EMOTES EN VIPERIO").replace("'", "")
    font = "C\\:/Windows/Fonts/segoeuib.ttf" if Path("C:/Windows/Fonts/segoeuib.ttf").exists() else "C\\:/Windows/Fonts/arialbd.ttf"

    vf_base = filtro_recorte_escritorio(plan, W, H, fps, vertical)
    gancho_mp4 = tmp / "gancho.mp4"
    # Zoom dinamico suave + barra superior/inferior cinematica + texto de gancho
    vf = (
        f"[0:v]{vf_base},"
        f"scale=w='trunc(iw*(1.08+0.08*t/{dur:.2f})/2)*2':h='trunc(ih*(1.08+0.08*t/{dur:.2f})/2)*2':eval=frame,"
        f"crop={W}:{H}:x='(iw-{W})*0.42':y='(ih-{H})*0.55',"
        f"drawbox=x=0:y=ih-220:w=iw:h=220:color=0x0A0B12@0.72:t=fill,"
        f"drawtext=fontfile='{font}':text='{texto}':fontcolor=0xE5B54A:fontsize={64 if not vertical else 52}:"
        f"x=(w-text_w)/2:y=h-180,"
        f"drawtext=fontfile='{font}':text='{sub}':fontcolor=0x00E5FF:fontsize={34 if not vertical else 30}:"
        f"x=(w-text_w)/2:y=h-96,"
        f"fade=t=out:st={max(0.1, dur-0.25):.2f}:d=0.25[v]"
    )
    audio_in = ["-t", f"{dur:.3f}", "-i", str(BRAND_INTRO_MUSIC)] if BRAND_INTRO_MUSIC.exists() else ["-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
    subprocess.run([
        ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
        "-ss", f"{ini:.3f}", "-t", f"{dur:.3f}", "-i", str(video),
        *audio_in,
        "-filter_complex", vf + ";[1:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.55,afade=t=out:st=" + f"{max(0.1, dur-0.4):.2f}:d=0.4[a]",
        "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        str(gancho_mp4),
    ], check=True)
    return gancho_mp4


def crear_intro_outro(ffmpeg: str, W: int, H: int, fps: int, tmp: Path) -> tuple[Path, Path]:
    font = "C\\:/Windows/Fonts/segoeuib.ttf" if Path("C:/Windows/Fonts/segoeuib.ttf").exists() else "C\\:/Windows/Fonts/arialbd.ttf"
    intro_mp4 = tmp / "intro.mp4"
    outro_mp4 = tmp / "outro.mp4"

    logo_size = 260 if W >= H else 240
    r = logo_size // 2
    logo_circ = f"scale={logo_size}:{logo_size},format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='if(lte((X-{r})^2+(Y-{r})^2,{r}^2),255,0)'"

    fc_intro = (
        f"[1:v]{logo_circ},fade=t=in:st=0:d=0.35:alpha=1[lg];"
        f"[0:v][lg]overlay=(W-w)/2:(H-h)/2-70,"
        f"drawtext=fontfile='{font}':text='WALTER ROMERO':fontcolor=0xE5B54A:fontsize={76 if W>=H else 64}:"
        f"x=(w-text_w)/2:y=(h/2)+95:alpha='min(1,t/0.4)',"
        f"drawbox=x=(iw-240)/2:y=(ih/2)+185:w=240:h=5:color=0x00E5FF@0.9:t=fill,"
        f"fade=t=out:st=1.65:d=0.35[v]"
    )
    intro_audio_in = ["-t", str(INTRO_SEG), "-i", str(BRAND_INTRO_MUSIC)] if BRAND_INTRO_MUSIC.exists() else ["-f", "lavfi", "-t", str(INTRO_SEG), "-i", "anullsrc=r=48000:cl=stereo"]
    subprocess.run([
        ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
        "-f", "lavfi", "-i", f"color=c=0x0A0B12:s={W}x{H}:r={fps}:d={INTRO_SEG}",
        "-loop", "1", "-t", str(INTRO_SEG), "-i", str(BRAND_LOGO),
        *intro_audio_in,
        "-filter_complex", fc_intro,
        "-map", "[v]", "-map", "2:a",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        str(intro_mp4),
    ], check=True)

    fc_outro = (
        f"[1:v]{logo_circ},fade=t=in:st=0:d=0.4:alpha=1[lg];"
        f"[0:v][lg]overlay=(W-w)/2:(H-h)/2-140,"
        f"drawtext=fontfile='{font}':text='GRACIAS POR VER':fontcolor=0xE5B54A:fontsize={68 if W>=H else 56}:"
        f"x=(w-text_w)/2:y=(h/2)+30:alpha='min(1,t/0.4)',"
        f"drawbox=x=(iw-320)/2:y=(ih/2)+125:w=320:h=72:color=0x00E5FF:t=fill,"
        f"drawtext=fontfile='{font}':text='SUSCRIBETE':fontcolor=0x0A0B12:fontsize=38:"
        f"x=(w-text_w)/2:y=(h/2)+143,"
        f"fade=t=out:st=4.4:d=0.6[v]"
    )
    outro_audio_in = ["-t", str(OUTRO_SEG), "-i", str(BRAND_BGM)] if BRAND_BGM.exists() else ["-f", "lavfi", "-t", str(OUTRO_SEG), "-i", "anullsrc=r=48000:cl=stereo"]
    subprocess.run([
        ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
        "-f", "lavfi", "-i", f"color=c=0x0A0B12:s={W}x{H}:r={fps}:d={OUTRO_SEG}",
        "-loop", "1", "-t", str(OUTRO_SEG), "-i", str(BRAND_LOGO),
        *outro_audio_in,
        "-filter_complex", fc_outro + ";[2:a]aresample=48000,aformat=channel_layouts=stereo,volume=-16dB,afade=t=in:st=0:d=0.5,afade=t=out:st=4.0:d=1.0[oa]",
        "-map", "[v]", "-map", "[oa]",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        str(outro_mp4),
    ], check=True)
    return intro_mp4, outro_mp4


def construir_expr_zoom(zooms: list[dict]) -> tuple[str, str, str]:
    if not zooms:
        return "1", "0.5", "0.5"
    escala_terms, cx_terms, cy_terms = [], [], []
    for z in zooms:
        t0, dur = float(z["t"]), float(z["dur"])
        t1 = t0 + dur
        ent = min(0.45, dur / 3.0)
        sc = float(z["escala"]) - 1.0
        dx = float(z["x"]) - 0.5
        dy = float(z["y"]) - 0.5
        k = f"if(between(t,{t0:.3f},{t1:.3f}),min(1,min((t-{t0:.3f})/{ent:.3f},({t1:.3f}-t)/{ent:.3f})),0)"
        escala_terms.append(f"({sc:.4f}*{k})")
        cx_terms.append(f"({dx:.4f}*{k})")
        cy_terms.append(f"({dy:.4f}*{k})")
    return "1+" + "+".join(escala_terms), "0.5+" + "+".join(cx_terms), "0.5+" + "+".join(cy_terms)


def renderizar_formato(ffmpeg: str, ffprobe: str, video: Path, plan: dict, trans: dict, vertical: bool, salida: Path, q1440: bool = False) -> None:
    if vertical:
        W, H, fps = 1080, 1920, 30
    elif q1440:
        W, H, fps = 2560, 1440, 30
    else:
        W, H, fps = 1920, 1080, 30
    cortes = plan["cortes"]
    palabras = mapear_palabras(ffprobe, trans, cortes, plan.get("correcciones", {}))
    limpiar_voz = plan.get("limpiarVoz", True)
    realce_visual = plan.get("realceVisual", True)

    # Cadena neuronal de voz de estudio: quita golpes (<75Hz) y clics (adeclick), RNNoise al 72% (natural), EQ calido y -16 LUFS
    if limpiar_voz and BRAND_RNNOISE.exists():
        af_voz = (
            f"highpass=f=75,adeclick,arnndn=m='{esc_ff_path(BRAND_RNNOISE)}':mix=0.72,"
            "equalizer=f=160:t=q:w=1.2:g=1.8,equalizer=f=3200:t=q:w=1.4:g=2.2,"
            "acompressor=threshold=-20dB:ratio=2.5:attack=10:release=120:makeup=2,"
            "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=stereo"
        )
    elif limpiar_voz:
        af_voz = (
            "highpass=f=75,adeclick,afftdn=nf=-24:tn=1,"
            "acompressor=threshold=-20dB:ratio=2.5:attack=10:release=120:makeup=2,"
            "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=stereo"
        )
    else:
        af_voz = "aresample=48000,aformat=channel_layouts=stereo"
    # Memes nivelados suavemente (-6 dB debajo de tu voz; dynaudnorm nunca falla en clips casi mudos)
    af_meme = "dynaudnorm=f=150:g=15:p=0.5,volume=-6dB,alimiter=limit=0.75,aresample=48000,aformat=channel_layouts=stereo"

    with tempfile.TemporaryDirectory(prefix="wr_render_") as tmpdir:
        tmp = Path(tmpdir)

        # 1. Cortar segmentos + procesar audio de estudio + normalizar interludios de memes
        partes = []
        ventanas_meme: list[tuple[float, float]] = []
        acc_t = 0.0
        vf_rec = filtro_recorte_escritorio(plan, W, H, fps, vertical)
        if q1440 and not vertical:
            vf_rec = vf_rec.replace(f"scale={W}:{H}:", f"scale={W}:{H}:flags=lanczos:")
        if realce_visual:
            vf_rec += ",eq=contrast=1.04:saturation=1.08,unsharp=3:3:0.35:3:3:0.0"

        for idx, c in enumerate(cortes):
            parte = tmp / f"seg_{idx:03d}.mp4"
            if "meme" in c:
                mpath = RAIZ / c["meme"]
                dur_m = float(c.get("dur", duracion_media(ffprobe, mpath)))
                vf = f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=0x0A0B12,fps={fps},setsar=1"
                if tiene_audio(ffprobe, mpath):
                    cmd = [
                        ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
                        "-t", f"{dur_m:.3f}", "-i", str(mpath),
                        "-vf", vf, "-af", af_meme,
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                        str(parte),
                    ]
                else:
                    cmd = [
                        ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
                        "-t", f"{dur_m:.3f}", "-i", str(mpath),
                        "-f", "lavfi", "-t", f"{dur_m:.3f}", "-i", "anullsrc=r=48000:cl=stereo",
                        "-vf", vf, "-map", "0:v", "-map", "1:a",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                        str(parte),
                    ]
                subprocess.run(cmd, check=True)
                ventanas_meme.append((acc_t, acc_t + dur_m))
                acc_t += dur_m
            else:
                ini = float(c["inicio"])
                dur = float(c["fin"]) - ini
                subprocess.run([
                    ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
                    "-ss", f"{ini:.3f}", "-t", f"{dur:.3f}", "-i", str(video),
                    "-vf", vf_rec, "-af", af_voz,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                    str(parte),
                ], check=True)
                acc_t += dur
            partes.append(parte)

        lista_segs = tmp / "segs.txt"
        lista_segs.write_text("\n".join(f"file '{p.as_posix()}'" for p in partes), encoding="utf-8")
        cuerpo_raw = tmp / "cuerpo_raw.mp4"
        subprocess.run([
            ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
            "-f", "concat", "-safe", "0", "-i", str(lista_segs),
            "-c", "copy", str(cuerpo_raw),
        ], check=True)

        # 2. Generar archivo ASS (subtitulos sin solapamientos, capitulos, callouts, teclas, badges)
        ass_path = tmp / "overlays.ass"
        generar_ass(plan, palabras, W, H, vertical, ass_path)

        # 3. Componer zooms + efectos + PiP + ASS + marca de agua + musica Lo-Fi (-26 dB) + SFX nivelados
        cuerpo_pro = tmp / "cuerpo_pro.mp4"
        zooms = plan.get("zooms", [])
        escala_expr, cx_expr, cy_expr = construir_expr_zoom(zooms)

        inputs = ["-i", str(cuerpo_raw)]
        in_count = 1
        fc_parts = []
        v_chain = ["[0:v]"]

        if zooms:
            v_chain.append(
                f"scale=w='trunc(iw*({escala_expr})/2)*2':h='trunc(ih*({escala_expr})/2)*2':eval=frame,"
                f"crop={W}:{H}:x='max(0,min(iw-{W},(iw)*({cx_expr})-{W}/2))':y='max(0,min(ih-{H},(ih)*({cy_expr})-{H}/2))'"
            )

        for ef in plan.get("efectos", []):
            t0, dur = float(ef["t"]), float(ef["dur"])
            if ef.get("tipo") == "error":
                v_chain.append(f"hue=s=0:enable='between(t,{t0:.3f},{t0+dur:.3f})'")
                v_chain.append(f"eq=contrast=1.25:brightness=-0.06:enable='between(t,{t0:.3f},{t0+dur:.3f})'")

        for ft in plan.get("flashes", []):
            ft = float(ft)
            v_chain.append(f"eq=brightness=0.32:enable='between(t,{ft:.3f},{ft+0.11:.3f})'")

        fc_parts.append(v_chain[0] + (",".join(v_chain[1:]) if len(v_chain) > 1 else "null") + "[vbase]")
        v_cur = "[vbase]"

        # Memes PiP en esquina
        amix_labels = ["[0:a]"]
        memes_clip = [m for m in plan.get("memes", []) if m.get("tipo") == "clip" and (RAIZ / m["archivo"]).exists()]
        for ci, m in enumerate(memes_clip):
            mpath = RAIZ / m["archivo"]
            in_idx = in_count
            in_count += 1
            t0 = float(m["t"])
            dur_m = float(m.get("dur", duracion_media(ffprobe, mpath)))
            pw = 440 if not vertical else 400
            inputs += ["-i", str(mpath)]
            fc_parts.append(
                f"[{in_idx}:v]trim=0:{dur_m:.3f},setpts=PTS-STARTPTS+{t0:.3f}/TB,"
                f"scale={pw}:-2,pad=iw+10:ih+10:5:5:color=0x00E5FF[pip{ci}]"
            )
            nx = f"[vpip{ci}]"
            fc_parts.append(
                f"{v_cur}[pip{ci}]overlay=W-w-36:H-h-135:enable='between(t,{t0:.3f},{t0+dur_m:.3f})':eof_action=pass{nx}"
            )
            v_cur = nx
            if tiene_audio(ffprobe, mpath):
                ms = max(0, int(round(t0 * 1000)))
                albl = f"[apip{ci}]"
                fc_parts.append(
                    f"[{in_idx}:a]atrim=0:{dur_m:.3f},asetpts=PTS-STARTPTS,"
                    f"dynaudnorm=f=150:g=15:p=0.45,volume=-7dB,alimiter=limit=0.7,aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}{albl}"
                )
                amix_labels.append(albl)

        fc_parts.append(f"{v_cur}ass='{esc_ff_path(ass_path)}'[vsub]")

        # Marca de agua
        if not vertical and BRAND_LOGO.exists():
            wm_idx = in_count
            in_count += 1
            inputs += ["-i", str(BRAND_LOGO)]
            fc_parts.append(
                f"[{wm_idx}:v]scale=68:68,format=rgba,"
                f"geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='if(lte((X-34)^2+(Y-34)^2,1156),145,0)'[wm];"
                f"[vsub][wm]overlay=W-w-28:28[vout]"
            )
        else:
            fc_parts.append("[vsub]copy[vout]")

        # Musica de fondo Lo-Fi suave (-26 dB) silenciada durante los interludios de memes
        bgm_rel = plan.get("bgm", "brand/bgm_lofi.mp3")
        bgm_path = (RAIZ / bgm_rel) if bgm_rel else None
        if bgm_path and bgm_path.exists():
            bgm_db = float(plan.get("bgmDb", -26.0))
            bgm_idx = in_count
            in_count += 1
            inputs += ["-stream_loop", "-1", "-i", str(bgm_path)]
            # Silencia la musica durante los clips de memes para que su audio quede limpio
            mute_conds = "+".join(f"between(t,{a:.2f},{b:.2f})" for a, b in ventanas_meme)
            vol_expr = f"if({mute_conds},0,1)" if mute_conds else "1"
            fc_parts.append(
                f"[{bgm_idx}:a]atrim=0:{acc_t:.3f},asetpts=PTS-STARTPTS,"
                f"aresample=48000,aformat=channel_layouts=stereo,"
                f"volume={bgm_db:.1f}dB,volume='{vol_expr}':eval=frame,"
                f"afade=t=in:st=0:d=1.0,afade=t=out:st={max(0, acc_t-1.5):.2f}:d=1.5[bgm]"
            )
            amix_labels.append("[bgm]")

        # Memes SFX (nivelados suavemente, nunca mas fuertes que la voz)
        memes_sfx = [m for m in plan.get("memes", []) if m.get("tipo") == "sfx" and (RAIZ / m["archivo"]).exists()]
        for m_i, m in enumerate(memes_sfx):
            in_idx = in_count
            in_count += 1
            inputs += ["-i", str(RAIZ / m["archivo"])]
            ms = max(0, int(round(float(m["t"]) * 1000)))
            vol = min(0.35, float(m.get("volumen", 0.30)))
            dur_m = float(m.get("dur", 2.5))
            lbl = f"[m{m_i}]"
            fc_parts.append(
                f"[{in_idx}:a]atrim=0:{dur_m:.3f},asetpts=PTS-STARTPTS,"
                f"aresample=48000,aformat=channel_layouts=stereo,"
                f"volume={vol:.2f},adelay={ms}|{ms}{lbl}"
            )
            amix_labels.append(lbl)

        if len(amix_labels) > 1:
            fc_parts.append(
                f"{''.join(amix_labels)}amix=inputs={len(amix_labels)}:duration=first:dropout_transition=0:normalize=0,"
                f"alimiter=limit=0.92[aout]"
            )
            a_map = "[aout]"
        else:
            a_map = "0:a"

        subprocess.run([
            ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
            *inputs,
            "-filter_complex", ";".join(fc_parts),
            "-map", "[vout]", "-map", a_map,
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            str(cuerpo_pro),
        ], check=True)

        # 4. Armar secuencia final: [Gancho] + [Intro opcional] + Cuerpo + [Outro]
        piezas = []
        offset_srt = 0.0
        if plan.get("gancho"):
            gancho_mp4 = crear_gancho(ffmpeg, video, plan, W, H, fps, vertical, tmp)
            piezas.append(gancho_mp4)
            offset_srt += float(plan["gancho"]["fin"]) - float(plan["gancho"]["inicio"])

        if plan.get("intro", False) or plan.get("outro", True):
            intro_mp4, outro_mp4 = crear_intro_outro(ffmpeg, W, H, fps, tmp)
            if plan.get("intro", False):
                piezas.append(intro_mp4)
                offset_srt += INTRO_SEG
            piezas.append(cuerpo_pro)
            if plan.get("outro", True):
                piezas.append(outro_mp4)
        else:
            piezas.append(cuerpo_pro)

        VIDEOS_FINALES.mkdir(parents=True, exist_ok=True)
        if len(piezas) == 1:
            shutil.copy2(piezas[0], salida)
        else:
            lista_final = tmp / "final.txt"
            lista_final.write_text("\n".join(f"file '{p.as_posix()}'" for p in piezas), encoding="utf-8")
            subprocess.run([
                ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
                "-f", "concat", "-safe", "0", "-i", str(lista_final),
                "-c", "copy", str(salida),
            ], check=True)

        # 5. Exportar .srt limpio y corregido para subir como CC nativo a YouTube
        exportar_srt(palabras, plan.get("correccionesFrase", {}), offset_srt, salida.with_suffix(".srt"))

    print(f"Render Pro listo: {salida}")
    print(f"Subtitulos YouTube CC: {salida.with_suffix('.srt')}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--formato", choices=["youtube", "short", "ambos"], default="youtube")
    ap.add_argument("--sufijo", default="")
    ap.add_argument("--1440p", dest="q1440", action="store_true", help="Escala YouTube a 2560x1440 (fuerza codec vp09/av01 en YouTube)")
    args = ap.parse_args()

    plan_path = Path(args.plan)
    if not plan_path.is_absolute():
        plan_path = (RAIZ / plan_path).resolve()
    plan = json.loads(plan_path.read_text(encoding="utf-8"))

    video = Path(plan["video"])
    if not video.is_absolute():
        video = (RAIZ / video).resolve()
    trans = json.loads(Path(f"{video.with_suffix('')}.transcripcion.json").read_text(encoding="utf-8"))

    ffmpeg = encontrar_bin("ffmpeg")
    ffprobe = encontrar_bin("ffprobe")
    stem = video.stem

    if args.formato in ("youtube", "ambos"):
        renderizar_formato(ffmpeg, ffprobe, video, plan, trans, False, VIDEOS_FINALES / f"{stem}_youtube{args.sufijo}.mp4", q1440=args.q1440)
    if args.formato in ("short", "ambos"):
        renderizar_formato(ffmpeg, ffprobe, video, plan, trans, True, VIDEOS_FINALES / f"{stem}_short{args.sufijo}.mp4", q1440=False)


if __name__ == "__main__":
    main()

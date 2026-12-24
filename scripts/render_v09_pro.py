import json, re, subprocess
from pathlib import Path

ffmpeg = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe"
ffprobe = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffprobe.exe"

sdir = Path(r"C:\Users\Usuario\Desktop\Proyectos\walter-romero-studio\grabaciones\shaders\shaders")
vdir = Path(r"C:\Users\Usuario\Desktop\Proyectos\walter-romero-studio\MaterialesParaVideosDeFondo\VIPER VIDEO\VIPER VIDEO")
edit_dir = Path(r"C:\Users\Usuario\.gemini\antigravity\brain\42d9ea8c-14d7-4978-81f2-0a0b5300a719\scratch\v09_edit")
segs_dir = edit_dir / "segs"
segs_dir.mkdir(parents=True, exist_ok=True)
out_dir = Path(r"C:\Users\Usuario\Desktop\YT-VIPER-IO\09_El_Salto_Visual_3D")
out_dir.mkdir(parents=True, exist_ok=True)

shader_movs = sorted(sdir.glob("*.mov"), key=lambda p: p.name)
c1, c2, c3, c4 = shader_movs[0], shader_movs[1], shader_movs[2], shader_movs[3]
old_movs = sorted(vdir.rglob("*.mov"), key=lambda p: p.name)
moto_jump = old_movs[1]   # 11.47.26
old_flat  = old_movs[2]   # 12.03.52
moto_race = old_movs[4]   # carretera 2.0

png_kuw  = sdir / "paint-kuwahara.png"
png_half = sdir / "paint-halftone.png"
png_dith = sdir / "paint-dither.png"
png_vg   = sdir / "paint-vanGogh.png"

master_audio = edit_dir / "v09_master_audio.m4a"
audio_dur = float(subprocess.check_output([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(master_audio)], text=True).strip())
print(f"Target video duration: {audio_dur:.2f}s")

# ---------- 1. CLEAN SRT ----------
trans = json.loads((edit_dir / "v09_voice_pro.transcripcion.json").read_text(encoding="utf-8"))
FIXES = [
    (r"\bbangok\b", "Van Gogh"),
    (r"\bbangkok\b", "Van Gogh"),
    (r"\bvanguard\b", "Van Gogh"),
    (r"\bvan gock\b", "Van Gogh"),
    (r"\bvan Gogh\b", "Van Gogh"),
    (r"\bsean\b", "cian"),
    (r"\brequete\b", "requiere"),
    (r"\bequisimples\b", "X simples"),
    (r"\bsilbeta\b", "silueta"),
    (r"\bfoca tan\b", "fogata"),
    (r"\bincera\b", "Instagram"),
    (r"\bencientes\b", "enciendes"),
    (r"\bdefecto de cámara\b", "efecto de cámara"),
    (r"\bfotorealismo\b", "fotorrealismo"),
    (r"\bcarrera de pérdida\b", "carrera perdida"),
    (r"\bdecir lo táctico\b", "de estilo táctico"),
    (r"\bprovea\b", "probé"),
    (r"\bpaso verde\b", "pasto verde"),
    (r"\bpensé es\b", "pienses"),
    (r"\bmejorarlo gráficos\b", "mejorar los gráficos"),
    (r"\b3d\b", "3D"),
    (r"\b4k\b", "4K"),
    (r"\b1080p\b", "1080p"),
    (r"\bchrome\b", "Chrome"),
    (r"\brayos x\b", "Rayos X"),
    (r"\bsniper\b", "Sniper"),
    (r"\bcubos de prueba\b", "cubos de prueba"),
    (r"\bcubo de prueba\b", "cubos de prueba"),
    (r"\b171 líneas\b", "161 líneas"),
    (r"\bno suscribite\b", "Suscríbete"),
    (r"\bcomenta uno\b", "Comenta 1"),
    (r"\bo dos si\b", "o 2 si"),
    (r"\ben cuanto apagás la niebla en cuanto apagás la niebla suave\b", "en cuanto apagás la niebla suave"),
]
def clean_text(t):
    for pat, rep in FIXES:
        t = re.sub(pat, rep, t, flags=re.IGNORECASE)
    return t

def fmt_srt(t):
    h, rem = divmod(max(0.0, t), 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02}:{int(m):02}:{int(s):02},{int((s % 1) * 1000):03}"

srt_lines = []
for i, seg in enumerate(trans["segmentos"], 1):
    srt_lines.append(f"{i}\n{fmt_srt(seg['start'])} --> {fmt_srt(seg['end'])}\n{clean_text(seg['text'])}\n")
srt_path = out_dir / "09_subtitulos.srt"
srt_path.write_text("\n".join(srt_lines), encoding="utf-8")
print(f"SRT saved: {srt_path}")

# ---------- 2. CLEAN FLAT ASS GRAPHICS (Veritasium/Fireship style) ----------
def fmt_ass(t):
    h, rem = divmod(max(0.0, t), 3600)
    m, s = divmod(rem, 60)
    cs = int(round((s % 1) * 100))
    if cs == 100:
        s += 1; cs = 0
    return f"{int(h)}:{int(m):02}:{int(s):02}.{cs:02}"

ass_header = """[Script Info]
Title: El Salto Visual 3D
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: HookSub,Segoe UI,54,&H00FFFFFF,&H0000E5FF,&H000B0D12,&H960B0D12,-1,0,0,0,100,100,0,0,3,10,0,2,80,80,75,1
Style: Card,Segoe UI,34,&H00FFFFFF,&H0038BDF8,&H000B0D12,&HCC0B0D12,-1,0,0,0,100,100,1.2,0,3,14,0,7,56,56,48,1
Style: Stat,Segoe UI,46,&H0049CAFF,&H0038BDF8,&H000B0D12,&HDD0B0D12,-1,0,0,0,100,100,1.0,0,3,16,0,9,56,56,48,1
Style: Vote,Segoe UI,44,&H00FFFFFF,&H0038BDF8,&H000B0D12,&HDD0B0D12,-1,0,0,0,100,100,1.0,0,3,16,0,2,80,80,85,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = []
# Burned hook subtitles ONLY 0:00 -> 0:11
hook_lines = [
    (0.05, 1.85, "DE ESTO..."),
    (1.85, 3.80, "...A ESTO."),
    (3.80, 6.20, "Mismo proyecto. Mismo navegador."),
    (6.20, 8.60, "Sin descargar nada."),
    (8.60, 11.40, "{\\c&H0049CAFF&}NO ES 4K.{\\c&H00FFFFFF&} No son más polígonos."),
]
for a, b, txt in hook_lines:
    ev.append(f"Dialogue: 2,{fmt_ass(a)},{fmt_ass(b)},HookSub,,0,0,0,,{txt}")

# Clean matte flat cards synced to Walter's voice
cards = [
    (0.10,  1.80, "Card", "{\\c&H00CBD5E1&}ANTES  ·  MAPA PLANO"),
    (1.90,  4.40, "Card", "{\\c&H0049CAFF&}DESPUÉS  ·  MISMO NAVEGADOR"),
    (36.0, 44.0,  "Card", "LUZ FÍSICA  ·  {\\c&H00F8BD38&}CICLO SOLAR EN VIVO"),
    (52.5, 60.0,  "Card", "CÁLIDO vs FRÍO  ·  {\\c&H00F8BD38&}VOLUMEN SIN POLÍGONOS"),
    (79.0, 87.5,  "Stat", "{\\c&H0049CAFF&}161 LÍNEAS · 7.5 KB{\\c&H00FFFFFF&}\\N{\\fs28}Van Gogh en tiempo real"),
    (89.0, 96.5,  "Card", "Noche azul  ·  Pincel fino  ·  Espátula"),
    (110.0,118.5, "Card", "{\\c&H00F8BD38&}FIJAR PINCELADAS AL MUNDO{\\c&H00FFFFFF&}\\N{\\fs26}No se resbalan al girar la cámara"),
    (123.6,129.0, "Card", "MISMO SISTEMA  ·  Acuarela · Cómic · Retro"),
    (138.0,147.0, "Card", "{\\c&H00F8BD38&}RAYOS X{\\c&H00FFFFFF&}  ·  90% del mundo en gris"),
    (149.5,158.0, "Card", "Quién puede ver  ·  Tecla X"),
    (175.0,183.5, "Stat", "{\\c&H0055FF55&}MIRA x16{\\c&H00FFFFFF&}\\N{\\fs28}Silueta limpia tras el muro"),
    (190.0,204.0, "Card", "{\\c&H004444EF&}LO QUE TODAVÍA FALLA{\\c&H00FFFFFF&}\\N{\\fs26}Cubos lisos · pasto plano · personaje"),
    (208.0,215.0, "Card", "{\\c&H004444EF&}CÓMIC (HALFTONE){\\c&H00FFFFFF&}\\N{\\fs26}Puntos demasiado grandes"),
    (256.0,262.8, "Stat", "{\\c&H0049CAFF&}89 LECTURAS / PÍXEL{\\c&H00FFFFFF&}\\N{\\fs26}Estilo pintura en alta calidad"),
    (263.0,269.0, "Stat", "{\\c&H004444EF&}+180 MILLONES{\\c&H00FFFFFF&}\\N{\\fs26}de lecturas en un solo frame"),
    (295.0,305.0, "Card", "ARTE ESTILIZADO EN LA WEB\\N{\\fs26\\c&H00F8BD38&}Terreno abierto"),
    (315.5,326.0, "Vote", "{\\c&H0049CAFF&}1{\\c&H00FFFFFF&} = Van Gogh    |    {\\c&H00F8BD38&}2{\\c&H00FFFFFF&} = Rayos X + Sniper\\N{\\fs30}Comenta y suscríbete para ver el que gane"),
]
for a, b, st, txt in cards:
    ev.append(f"Dialogue: 1,{fmt_ass(a)},{fmt_ass(b)},{st},,0,0,0,,{txt}")

ass_path = edit_dir / "09_graficos.ass"
ass_path.write_text(ass_header + "\n".join(ev) + "\n", encoding="utf-8")
print(f"ASS saved: {ass_path} ({len(ev)} events)")

# ---------- 3. BUILD 1080p SEGMENTS (fast -ss seeking from 3K .mov) ----------
vf_3k = "fps=30,crop=3024:1700:0:150,scale=1920:1080:flags=lanczos,setsar=1,eq=contrast=1.06:saturation=1.12,unsharp=5:5:0.35:5:5:0.0,format=yuv420p"
vf_3k_flat = "fps=30,crop=3024:1700:0:150,scale=1920:1080:flags=lanczos,setsar=1,eq=contrast=0.95:saturation=0.72,format=yuv420p"

# (type, src, seek_s, dur_s, style_flag)
shots = [
    ("vid", old_flat,  18.0,  1.90, "flat"),  # De esto...
    ("vid", c1,        46.0,  2.60, "pro"),   # ...a esto (Van Gogh sunset fire)
    ("vid", c4,        60.0,  4.00, "pro"),   # Mismo proyecto / navegador (loop!)
    ("vid", moto_race, 22.0,  7.50, "pro"),   # Multiplayer moto race (jugar/divertirse!)
    ("vid", c4,        46.0,  6.50, "pro"),   # Shooting targets painted sky
    ("vid", moto_jump, 22.0, 11.00, "pro"),   # Moto mountain jump
    ("vid", c2,         4.0,  6.50, "pro"),   # Cielo físico vs plano
    ("vid", c2,        84.0, 12.00, "pro"),   # Timeline Solar en vivo
    ("vid", c2,       102.0, 17.50, "pro"),   # Fogata en espalda contra cielo frío
    ("vid", c1,        82.0,  8.50, "pro"),   # Silueta contra sol Van Gogh
    ("vid", c1,        45.0, 10.00, "pro"),   # 161 líneas / 7.5 KB
    ("vid", c1,        66.0, 13.00, "pro"),   # Noche azul, pincel fino, espátula
    ("vid", c1,       100.0, 15.50, "pro"),   # Fijar pinceladas al mundo
    ("vid", c1,       118.0,  7.00, "pro"),   # El cuadro se mueve con vos
    ("img", png_kuw,    0.0,  1.45, "img"),   # Acuarela
    ("img", png_half,   0.0,  1.45, "img"),   # Cómic de puntos
    ("img", png_dith,   0.0,  1.45, "img"),   # Retro pocos colores
    ("img", png_vg,     0.0,  1.45, "img"),   # Van Gogh
    ("vid", c3,         6.0, 19.70, "pro"),   # Rayos X apaga 90% a gris
    ("vid", c3,       135.0, 11.00, "pro"),   # Quién puede ver / tecla X
    ("vid", c3,       286.0, 15.00, "pro"),   # Glowing neon X-Ray pillars
    ("vid", c4,        94.0, 10.00, "pro"),   # Mira x16 red player behind wall
    ("vid", c3,        82.0, 23.00, "pro"),   # La verdad: cubos blancos, pasto plano
    ("img", png_half,   0.0,  7.50, "img"),   # Halftone puntos grandes
    ("vid", c2,       155.0, 23.50, "pro"),   # Wide twilight atmospheric zoom-out
    ("vid", c4,        77.0, 15.00, "pro"),   # Factura en Chrome
    ("vid", c4,        18.0, 18.00, "pro"),   # 89 lecturas / 180M lecturas
    ("vid", c3,       110.0, 13.00, "pro"),   # Rendimiento laptop / elegir
    ("vid", c4,        58.0, 22.00, "pro"),   # Hero giant loop radial Van Gogh
    ("vid", c4,       108.0, max(5.0, audio_dur - 307.00), "fadeout"), # Cierre + votación 1 vs 2
]

# Verify total
total_v = sum(s[3] for s in shots)
print(f"Total video shots duration: {total_v:.2f}s vs audio: {audio_dur:.2f}s ({len(shots)} shots)")

concat_list = edit_dir / "segs_list.txt"
seg_paths = []
for i, (kind, src, ss, dur, mode) in enumerate(shots):
    sp = segs_dir / f"seg_{i:02d}.mp4"
    seg_paths.append(sp)
    if kind == "vid":
        vf = vf_3k_flat if mode == "flat" else vf_3k
        if mode == "fadeout":
            vf += f",fade=t=out:st={max(0.5, dur - 1.6):.2f}:d=1.6"
        cmd = [
            ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
            "-ss", f"{ss:.2f}", "-t", f"{dur:.3f}", "-i", str(src),
            "-an", "-vf", vf,
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
            "-g", "60", "-bf", "2", "-movflags", "+faststart", str(sp)
        ]
    else:
        vf_img = (
            f"scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,"
            f"crop=1920:1080,fps=30,setsar=1,format=yuv420p"
        )
        cmd = [
            ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
            "-loop", "1", "-t", f"{dur:.3f}", "-i", str(src),
            "-an", "-vf", vf_img,
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
            "-g", "60", "-bf", "2", "-movflags", "+faststart", str(sp)
        ]
    subprocess.run(cmd, check=True)
    print(f"  seg {i:02d}/{len(shots)-1} ({dur:5.2f}s) OK")

concat_list.write_text("\n".join(f"file '{p.as_posix()}'" for p in seg_paths), encoding="utf-8")

# ---------- 4. CONCAT + BURN ASS + MUX MASTER AUDIO ----------
final_mp4 = out_dir / "09_video.mp4"
ass_esc = ass_path.as_posix().replace(":", r"\:")
raw_vid = edit_dir / "v09_video_raw.mp4"
subprocess.run([
    ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
    "-f", "concat", "-safe", "0", "-i", str(concat_list),
    "-c", "copy", str(raw_vid)
], check=True)

subprocess.run([
    ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
    "-i", str(raw_vid), "-i", str(master_audio),
    "-vf", f"ass='{ass_esc}'",
    "-map", "0:v:0", "-map", "1:a:0",
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
    "-c:a", "copy", "-shortest", "-movflags", "+faststart", str(final_mp4)
], check=True)

out_dur = float(subprocess.check_output([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(final_mp4)], text=True).strip())
size_mb = final_mp4.stat().st_size / (1024 * 1024)
print(f"\nDONE FINAL VIDEO: {final_mp4} | {out_dur:.2f}s ({out_dur/60:.2f} min) | {size_mb:.1f} MB")

#!/usr/bin/env python3
"""
Walter Romero Studio — Render Pro Portable (Linux / VAAPI con fallback automático a libx264)

Uso:
  python3 scripts/linux/render_video_linux.py --video v10 --dir "$HOME/VIDEOSVIPERIO/10_Armas_Que_No_Deberian_Existir"
  python3 scripts/linux/render_video_linux.py --video v11 --dir "$HOME/VIDEOSVIPERIO/11_Moto_432kmh_Gravedad_y_Tron"

Genera:
  - <NN>_video.mp4 (1920x1080, 30 fps, gráficos ASS Veritasium/Fireship + audio master)
  - <NN>_miniatura_A.png y <NN>_miniatura_B.png (1280x720, 100% capturas reales)
  - 3 TikToks / Shorts verticales (1080x1920) en tiktoks/
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageEnhance


def detect_vaapi() -> bool:
    if os.environ.get("FORCE_X264") == "1" or not Path("/dev/dri/renderD128").exists():
        return False
    res = subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i", "color=black:s=256x256:d=0.1",
         "-vaapi_device", "/dev/dri/renderD128", "-vf", "format=nv12,hwupload", "-c:v", "h264_vaapi", "-f", "null", "-"],
        capture_output=True,
    )
    return res.returncode == 0


def find_bold_font() -> tuple[str, str]:
    candidates = [
        ("Liberation Sans", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
        ("Liberation Sans", "/usr/share/fonts/liberation-sans/LiberationSans-Bold.ttf"),
        ("DejaVu Sans", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
        ("DejaVu Sans", "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf"),
        ("Noto Sans", "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"),
    ]
    for family, fpath in candidates:
        if Path(fpath).exists():
            return family, fpath
    return "Sans", ""


def probe_dur(path: Path) -> float:
    return float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(path),
    ], text=True).strip())


def fmt_ass(t: float) -> str:
    t = max(0.0, t)
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    cs = int(round((s % 1) * 100))
    if cs == 100:
        s += 1
        cs = 0
    return f"{int(h)}:{int(m):02}:{int(s):02}.{cs:02}"


def parse_srt_ts(ts_str: str) -> float:
    h, m, rest = ts_str.strip().split(":")
    s, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0


def make_thumb(src_video: Path, ts: float, out_png: Path, line1: str, line2: str, accent_rgb, badge_text: str, font_path: str, tmp_dir: Path):
    frame_tmp = tmp_dir / f"thumb_frame_{out_png.stem}.png"
    subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-ss", f"{ts:.2f}", "-i", str(src_video),
        "-frames:v", "1", "-vf", "scale=1280:720:flags=lanczos", str(frame_tmp),
    ], check=True)
    img = Image.open(frame_tmp).convert("RGBA")
    img = ImageEnhance.Contrast(img).enhance(1.16)
    img = ImageEnhance.Color(img).enhance(1.22)
    img = ImageEnhance.Sharpness(img).enhance(1.25)

    grad = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for x in range(720):
        a = int(215 * ((1 - x / 720.0) ** 1.35))
        gd.line([(x, 0), (x, 720)], fill=(11, 13, 18, a))
    for y in range(560, 720):
        a = int(145 * ((y - 560) / 160.0))
        gd.line([(0, y), (1280, y)], fill=(11, 13, 18, a))
    img = Image.alpha_composite(img, grad)

    draw = ImageDraw.Draw(img)
    f_big = ImageFont.truetype(font_path, 118) if font_path else ImageFont.load_default()
    f_sub = ImageFont.truetype(font_path, 90) if font_path else ImageFont.load_default()
    f_badge = ImageFont.truetype(font_path, 34) if font_path else ImageFont.load_default()

    draw.rectangle([0, 0, 1280, 10], fill=(*accent_rgb, 255))
    bx, by = 54, 48
    bw = int(draw.textlength(badge_text, font=f_badge)) + 44
    draw.rounded_rectangle([bx, by, bx + bw, by + 56], radius=10, fill=(11, 13, 18, 225), outline=(*accent_rgb, 255), width=3)
    draw.text((bx + 22, by + 10), badge_text, font=f_badge, fill=(*accent_rgb, 255))

    def stroke_text(xy, text, font, fill):
        x, y = xy
        for dx in (-5, 0, 5):
            for dy in (-5, 0, 5):
                if dx or dy:
                    draw.text((x + dx, y + dy), text, font=font, fill=(11, 13, 18, 240))
        draw.text((x, y), text, font=font, fill=fill)

    stroke_text((52, 235), line1, f_big, (*accent_rgb, 255))
    stroke_text((52, 368), line2, f_sub, (248, 250, 252, 255))
    img.convert("RGB").save(out_png, quality=95)
    print(f"  [THUMB] {out_png}")


def encode_video(cmd_in, vf: str, out_path: Path, use_vaapi: bool, extra_out=None):
    extra_out = extra_out or []
    if use_vaapi:
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-vaapi_device", "/dev/dri/renderD128", *cmd_in,
            "-vf", f"{vf},format=nv12,hwupload",
            "-c:v", "h264_vaapi", "-qp", "18", "-g", "60", *extra_out, "-movflags", "+faststart", str(out_path),
        ]
    else:
        cmd = [
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            *cmd_in, "-vf", f"{vf},format=yuv420p",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-g", "60", "-bf", "2",
            *extra_out, "-movflags", "+faststart", str(out_path),
        ]
    subprocess.run(cmd, check=True)


def render_project(video_id: str, out_dir: Path):
    use_vaapi = detect_vaapi()
    font_family, font_path = find_bold_font()
    print(f"[{video_id.upper()}] Encoder: {'Intel VAAPI' if use_vaapi else 'libx264'} | Font: {font_family}")

    grab = out_dir / "grabaciones"
    edicion = out_dir / "edicion"
    cards = edicion / "cards"
    segs = edicion / f"segs_{video_id}"
    tiktoks = out_dir / "tiktoks"
    segs.mkdir(parents=True, exist_ok=True)
    tiktoks.mkdir(parents=True, exist_ok=True)

    num = "10" if video_id == "v10" else "11"
    master_audio = edicion / f"{video_id}_master_audio.m4a"
    srt_path = out_dir / f"{num}_subtitulos.srt"
    audio_dur = probe_dur(master_audio)

    if video_id == "v10":
        srcs = {
            "v01_chrome": grab / "01_chrome_y_5_armas.mkv",
            "v02_ui": grab / "02_muzzle_blast_y_100_rebotes_ui.mkv",
            "v03_pistol": grab / "03_pistola_100_rebotes_accion.mkv",
            "v04_shotgun": grab / "04_escopeta_rocket_jump.mkv",
            "v05_sniper": grab / "05_sniper_x16_vfx_y_emote.mkv",
            "v06_aerial": grab / "06_aerea_campus_y_rotondas.mkv",
            "card_5_armas": cards / "card_5_armas.png",
            "card_muzzle": cards / "card_muzzle.png",
            "card_blast_rocket": cards / "card_blast_rocket.png",
            "card_8_vfx": cards / "card_8_vfx.png",
            "card_torreta_size": cards / "card_torreta_size.png",
            "card_combat_tracker": cards / "card_combat_tracker.png",
        }
        hook_lines = [
            (0.05, 4.46, "Esto salió de una {\\c&H004AB5E5&}pistola normal.{\\c&H00FFFFFF&}"),
            (4.50, 7.40, "Sin mods. Sin descargar un parche."),
            (7.40, 10.45, "Dentro de una pestaña normal de {\\c&H00F8BD38&}Chrome.{\\c&H00FFFFFF&}"),
            (10.50, 14.20, "{\\c&H004AB5E5&}100 rebotes{\\c&H00FFFFFF&}  ·  explosión  ·  física rota"),
        ]
        badges = [
            (0.15, 4.40, "Card", "{\\c&H004AB5E5&}ORIGIN/MAIN{\\c&H00F8FAFC&}  ·  VIPER.IO EN CHROME"),
            (40.0, 48.0, "Stat", "{\\c&H00F8BD38&}5 ARMAS BASE{\\c&H00F8FAFC&}\\N{\\fs26}Sin clonar 50 iguales"),
            (80.0, 88.5, "Card", "MUZZLE EDITOR  ·  {\\c&H004AB5E5&}PRECISIÓN 0.001 m"),
            (111.0, 121.0, "Stat", "{\\c&H00F8BD38&}0 → 100 REBOTES{\\c&H00F8FAFC&}\\N{\\fs26}maxBounces por proyectil"),
            (141.0, 154.0, "Stat", "{\\c&H004AB5E5&}ROCKET-JUMP{\\c&H00F8FAFC&}\\N{\\fs26}playerImpulseUp = 15  ·  Back = 5"),
            (169.5, 180.5, "Card", "8 PERFILES VFX  ·  {\\c&H00F8BD38&}Three.Quarks + WebGPU VFX (MIT)"),
            (234.8, 240.8, "Stat", "{\\c&H004444EF&}33.31 MB{\\c&H00F8FAFC&}\\N{\\fs26}torreta.glb"),
            (242.0, 255.0, "Card", "{\\c&H004AB5E5&}MINIMAL SECURE{\\c&H00F8FAFC&}\\N{\\fs26}server/game/CombatTracker.ts"),
            (max(1.0, audio_dur - 11.0), audio_dur - 0.4, "Vote", "¿Qué pruebas primero con amigos?\\N{\\c&H004AB5E5&}Escopeta rocket-jump{\\c&H00F8FAFC&}   |   {\\c&H00F8BD38&}Pistola 100 rebotes{\\c&H00F8FAFC&}"),
        ]
        timeline = [
            ("v03_pistol", 1.8, 7.0), ("v01_chrome", 0.4, 10.5), ("v04_shotgun", 2.0, 18.33),
            ("v05_sniper", 1.2, 28.6), ("v06_aerial", 1.0, 39.35), ("v01_chrome", 5.2, 45.5),
            ("card_5_armas", 0.0, 54.7), ("v01_chrome", 10.0, 66.0), ("v04_shotgun", 10.0, 73.0),
            ("v05_sniper", 0.5, 79.5), ("v02_ui", 0.8, 87.5), ("card_muzzle", 0.0, 94.4),
            ("v03_pistol", 7.5, 106.5), ("v02_ui", 6.8, 118.0), ("v03_pistol", 13.0, 125.0),
            ("card_blast_rocket", 0.0, 139.5), ("v04_shotgun", 0.5, 154.7), ("v03_pistol", 3.5, 162.5),
            ("v02_ui", 14.5, 169.3), ("card_8_vfx", 0.0, 191.4), ("v05_sniper", 3.0, 200.5),
            ("v01_chrome", 0.2, 204.2), ("v06_aerial", 8.0, 213.75), ("v02_ui", 10.0, 224.0),
            ("v05_sniper", 16.0, 234.65), ("card_torreta_size", 0.0, 241.0), ("card_combat_tracker", 0.0, 263.5),
            ("v05_sniper", 16.5, 278.6), ("v03_pistol", 5.0, 291.8), ("v04_shotgun", 16.0, audio_dur),
        ]
        thumbs = [
            (srcs["v03_pistol"], 8.9, out_dir / "10_miniatura_A.png", "100", "REBOTES", (56, 189, 248), "PISTOLA BASE · CHROME"),
            (srcs["v04_shotgun"], 20.5, out_dir / "10_miniatura_B.png", "FÍSICA", "ROTA", (229, 181, 74), "ROCKET-JUMP · 500 DAÑO"),
        ]
        shorts = [
            ("10_tiktok_01_100_rebotes_y_rocket_jump.mp4", 111.0, 28.0, "100 REBOTES + ROCKET-JUMP"),
            ("10_tiktok_02_8_vfx_y_mira_x16.mp4", 169.3, 28.0, "8 VFX + MIRA x16 EN CHROME"),
            ("10_tiktok_03_minimal_secure_verdad.mp4", 240.8, 28.0, "SEGURIDAD: MINIMAL SECURE"),
        ]
    else:
        srcs = {
            "v01_chrome": grab / "01_chrome_vista_y_79kmh.mkv",
            "v02_432loop": grab / "02_moto_432kmh_loop_y_tron.mkv",
            "v03_stunts": grab / "03_tron_wall_trucos_y_2_asientos.mkv",
            "v04_lakitu": grab / "04_rescate_lakitu_118kb.mkv",
            "v05_aerial": grab / "05_aerea_loop_peralte_y_cierre.mkv",
            "card_1_velocidad": cards / "card_1_velocidad.png",
            "card_2_loops_peraltes": cards / "card_2_loops_peraltes.png",
            "card_3_trucos": cards / "card_3_trucos.png",
            "card_4_tron_asientos": cards / "card_4_tron_asientos.png",
            "card_5_rescate_118kb": cards / "card_5_rescate_118kb.png",
            "card_6_un_vehiculo": cards / "card_6_un_vehiculo.png",
        }
        hook_lines = [
            (0.05, 3.20, "Mira esa velocidad. {\\c&H00F8BD38&}432 km/h.{\\c&H00FFFFFF&}"),
            (3.25, 6.80, "Un loop gigante. Un {\\c&H004AB5E5&}muro de luz{\\c&H00FFFFFF&} que te borra."),
            (6.85, 9.30, "Y hasta un rescate aéreo de {\\c&H004AB5E5&}118 KB.{\\c&H00FFFFFF&}"),
            (9.35, 11.50, "Todo directo en una pestaña de {\\c&H00F8BD38&}Chrome.{\\c&H00FFFFFF&}"),
        ]
        badges = [
            (0.15, 4.00, "Card", "{\\c&H00F8BD38&}ORIGIN/MAIN{\\c&H00F8FAFC&}  ·  VIPER.IO EN CHROME"),
            (31.0, 42.5, "Stat", "{\\c&H00F8BD38&}432 km/h{\\c&H00F8FAFC&}\\N{\\fs26}120 m/s + jetpack bonus"),
            (71.0, 86.2, "Stat", "{\\c&H00F8BD38&}PERALTE 90°{\\c&H00F8FAFC&}\\N{\\fs26}Rampas suaves de entrada y salida"),
            (122.0, 144.8, "Stat", "{\\c&H004AB5E5&}COMBO ×5{\\c&H00F8FAFC&}\\N{\\fs26}Flips 250 · Roll 200 · Spin 150 · +150"),
            (152.8, 169.5, "Card", "MURO TRON LETAL  ·  {\\c&H00F8BD38&}0.3–6 m · 1–30 s · instantKill"),
            (199.5, 212.0, "Stat", "{\\c&H004AB5E5&}118 KB{\\c&H00F8FAFC&}\\N{\\fs26}lakitu.glb · rescate estilo Mario Kart"),
            (232.0, 250.0, "Card", "{\\c&H004444EF&}LA ÚNICA DEUDA HOY{\\c&H00F8FAFC&}\\N{\\fs26}Solo 1 vehículo (Motorbike.glb)"),
            (max(1.0, audio_dur - 10.0), audio_dur - 0.4, "Vote", "En carrera con amigos:\\N{\\c&H00F8BD38&}¿Piloto a 432 km/h{\\c&H00F8FAFC&}   |   {\\c&H004AB5E5&}Pasajero mirando el muro?{\\c&H00F8FAFC&}"),
        ]
        timeline = [
            ("v02_432loop", 12.0, 6.8), ("v04_lakitu", 8.6, 9.1), ("v01_chrome", 0.2, 12.0),
            ("v05_aerial", 0.5, 22.5), ("v02_432loop", 0.4, 30.6), ("card_1_velocidad", 0.0, 43.5),
            ("v02_432loop", 7.5, 56.0), ("v02_432loop", 16.5, 64.3), ("v05_aerial", 10.5, 71.5),
            ("card_2_loops_peraltes", 0.0, 86.5), ("v02_432loop", 11.0, 102.0), ("v04_lakitu", 16.5, 106.6),
            ("v03_stunts", 2.2, 121.0), ("card_3_trucos", 0.0, 138.0), ("v03_stunts", 8.0, 146.5),
            ("v03_stunts", 16.0, 155.0), ("card_4_tron_asientos", 0.0, 169.5), ("v03_stunts", 18.0, 184.0),
            ("v02_432loop", 15.5, 194.5), ("v04_lakitu", 4.5, 207.5), ("card_5_rescate_118kb", 0.0, 221.5),
            ("v04_lakitu", 10.0, 231.9), ("card_6_un_vehiculo", 0.0, 244.0), ("v05_aerial", 0.2, 249.5),
            ("v01_chrome", 0.3, 253.0), ("v02_432loop", 3.5, audio_dur),
        ]
        thumbs = [
            (srcs["v02_432loop"], 17.2, out_dir / "11_miniatura_A.png", "432", "KM/H", (56, 189, 248), "LOOP 40M · CHROME"),
            (srcs["v04_lakitu"], 10.3, out_dir / "11_miniatura_B.png", "118 KB", "RESCATE", (229, 181, 74), "LAKITU EN CHROME"),
        ]
        shorts = [
            ("11_tiktok_01_432kmh_loop_y_trucos.mp4", 106.5, 28.0, "432 KM/H + TRUCOS ×5"),
            ("11_tiktok_02_muro_tron_y_2_asientos.mp4", 152.5, 28.0, "MURO TRON + 2 ASIENTOS"),
            ("11_tiktok_03_rescate_lakitu_118kb.mp4", 194.5, 28.0, "RESCATE AÉREO DE 118 KB"),
        ]

    if any(not p.exists() for k, p in srcs.items() if k.startswith("card_")):
        cards_script = Path(__file__).resolve().parent / "make_cards.py"
        if cards_script.exists():
            print(f"[{video_id.upper()}] Generando tarjetas técnicas faltantes con {cards_script.name}...")
            subprocess.run([sys.executable, str(cards_script), "--video", video_id, "--dir", str(out_dir)], check=True)

    ass_header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: HookSub,{font_family},54,&H00FFFFFF,&H0000E5FF,&H000B0D12,&HB40B0D12,-1,0,0,0,100,100,0,0,3,12,0,2,90,90,78,1
Style: Card,{font_family},34,&H00F8FAFC,&H00F8BD38,&H000B0D12,&HD00B0D12,-1,0,0,0,100,100,1.0,0,3,14,0,7,54,54,44,1
Style: Stat,{font_family},44,&H004AB5E5,&H00F8BD38,&H000B0D12,&HDD0B0D12,-1,0,0,0,100,100,0.8,0,3,16,0,9,54,54,44,1
Style: Vote,{font_family},42,&H00F8FAFC,&H00F8BD38,&H000B0D12,&HE00B0D12,-1,0,0,0,100,100,0.8,0,3,16,0,2,80,80,76,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = [f"Dialogue: 2,{fmt_ass(a)},{fmt_ass(b)},HookSub,,0,0,0,,{txt}" for a, b, txt in hook_lines]
    ev += [f"Dialogue: 1,{fmt_ass(a)},{fmt_ass(b)},{st},,0,0,0,,{txt}" for a, b, st, txt in badges]
    ass_path = edicion / f"{num}_graficos.ass"
    ass_path.write_text(ass_header + "\n".join(ev) + "\n", encoding="utf-8")

    seg_paths = []
    cur = 0.0
    for idx, (key, ss, end_t) in enumerate(timeline):
        dur = max(0.8, end_t - cur)
        cur += dur
        sp = segs / f"seg_{idx:02d}.mp4"
        seg_paths.append(sp)
        src = srcs[key]
        is_last = idx == len(timeline) - 1
        fade = f",fade=t=out:st={max(0.5, dur - 1.5):.2f}:d=1.5" if is_last else ""
        if key.startswith("card_"):
            encode_video(["-loop", "1", "-t", f"{dur:.3f}", "-i", str(src), "-an"],
                         f"fps=30,scale=1920:1080:flags=lanczos,setsar=1{fade}", sp, use_vaapi)
        else:
            src_dur = probe_dur(src)
            loop = ["-stream_loop", "-1"] if (ss + dur > src_dur - 0.3) else []
            encode_video([*loop, "-ss", f"{ss:.2f}", "-t", f"{dur:.3f}", "-i", str(src), "-an"],
                         f"fps=30,scale=1920:1080:flags=lanczos,setsar=1,eq=contrast=1.06:saturation=1.12,unsharp=5:5:0.35:5:5:0.0{fade}",
                         sp, use_vaapi)
        print(f"  [{video_id.upper()}] seg_{idx:02d} ({key}) {dur:.2f}s ok")

    concat_txt = segs / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{p.resolve()}'" for p in seg_paths) + "\n", encoding="utf-8")
    raw_v = segs / f"{video_id}_raw.mp4"
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(raw_v)], check=True)

    final_v = out_dir / f"{num}_video.mp4"
    ass_esc = str(ass_path).replace("\\", "/").replace(":", "\\:")
    encode_video(
        ["-i", str(raw_v), "-i", str(master_audio)],
        f"ass='{ass_esc}'",
        final_v,
        use_vaapi,
        extra_out=["-map", "0:v:0", "-map", "1:a:0", "-c:a", "copy", "-shortest"],
    )
    print(f"[{video_id.upper()}] VIDEO FINAL: {final_v} ({probe_dur(final_v):.2f}s)")

    for src_v, ts, png, l1, l2, acc, bdg in thumbs:
        make_thumb(src_v, ts, png, l1, l2, acc, bdg, font_path, segs)

    if srt_path.exists():
        srt_blocks = srt_path.read_text(encoding="utf-8").strip().split("\n\n")
        for fname, ss, dur, headline in shorts:
            out_s = tiktoks / fname
            tmp_s = segs / f"slice_{fname}"
            encode_video(["-ss", f"{ss:.2f}", "-t", f"{dur:.2f}", "-i", str(final_v)],
                         "scale=1920:1080", tmp_s, use_vaapi, extra_out=["-c:a", "aac", "-b:a", "192k"])
            s_ass = segs / f"{out_s.stem}.ass"
            lines = [
                "[Script Info]", "ScriptType: v4.00+", "PlayResX: 1080", "PlayResY: 1920", "WrapStyle: 0", "",
                "[V4+ Styles]",
                "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
                f"Style: Title,{font_family},56,&H004AB5E5,&H00FFFFFF,&H000B0D12,&HE00B0D12,-1,0,0,0,100,100,1,0,3,18,0,8,50,50,150,1",
                f"Style: Cap,{font_family},52,&H00FFFFFF,&H00F8BD38,&H000B0D12,&HD00B0D12,-1,0,0,0,100,100,0,0,3,14,0,2,64,64,340,1",
                "", "[Events]",
                "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
                f"Dialogue: 2,0:00:00.00,{fmt_ass(dur)},Title,,0,0,0,,{headline}",
            ]
            for blk in srt_blocks:
                ls = blk.strip().splitlines()
                if len(ls) >= 3 and "-->" in ls[1]:
                    a_s, b_s = ls[1].split("-->")
                    a, b = parse_srt_ts(a_s), parse_srt_ts(b_s)
                    if b > ss and a < ss + dur:
                        lines.append(f"Dialogue: 3,{fmt_ass(max(0.0, a - ss))},{fmt_ass(min(dur, b - ss))},Cap,,0,0,0,,{' '.join(ls[2:]).strip()}")
            s_ass.write_text("\n".join(lines) + "\n", encoding="utf-8")
            sass_esc = str(s_ass).replace("\\", "/").replace(":", "\\:")
            fc = (
                "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
                "gblur=sigma=24,eq=brightness=-0.22:saturation=0.85[bg];"
                "[0:v]scale=1080:-2:flags=lanczos[fg];"
                f"[bg][fg]overlay=(W-w)/2:(H-h)/2-90,ass='{sass_esc}'"
                + (",format=nv12,hwupload[vout]" if use_vaapi else ",format=yuv420p[vout]")
            )
            cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
            if use_vaapi:
                cmd += ["-vaapi_device", "/dev/dri/renderD128"]
            cmd += ["-i", str(tmp_s), "-filter_complex", fc, "-map", "[vout]", "-map", "0:a:0"]
            cmd += (["-c:v", "h264_vaapi", "-qp", "19"] if use_vaapi else ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18"])
            cmd += ["-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out_s)]
            subprocess.run(cmd, check=True)
            print(f"  [SHORT] {out_s} ({probe_dur(out_s):.2f}s)")


def main():
    ap = argparse.ArgumentParser(description="Render Pro Linux (Walter Romero Studio)")
    ap.add_argument("--video", choices=["v10", "v11"], required=True)
    ap.add_argument("--dir", required=True, help="Carpeta del video (contiene grabaciones/, edicion/, *_subtitulos.srt)")
    args = ap.parse_args()
    render_project(args.video, Path(args.dir).resolve())


if __name__ == "__main__":
    main()

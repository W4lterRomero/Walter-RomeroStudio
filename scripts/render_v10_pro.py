import json, re, subprocess
from pathlib import Path

ffmpeg = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe"
ffprobe = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffprobe.exe"

edit_dir = Path(r"C:\Users\Usuario\.gemini\antigravity\brain\42d9ea8c-14d7-4978-81f2-0a0b5300a719\scratch\v10_edit")
segs_dir = edit_dir / "segs"
segs_dir.mkdir(parents=True, exist_ok=True)
out_dir = Path(r"C:\Users\Usuario\Desktop\YT-VIPER-IO\10_Armas_Que_No_Deberian_Existir")
out_dir.mkdir(parents=True, exist_ok=True)

plan = json.loads((edit_dir / "broll_plan.json").read_text(encoding="utf-8"))
srcs = {k: v["path"] for k, v in plan["sources_probed"].items()}

master_audio = edit_dir / "v10_master_audio.m4a"
audio_dur = float(subprocess.check_output([
    ffprobe, "-v", "error", "-show_entries", "format=duration",
    "-of", "default=nw=1:nk=1", str(master_audio)
], text=True).strip())

# Delta from trimming the stutters out of the hook [0..27.8s] of the 319.10s previous voice
old_dur = 319.10
delta = old_dur - audio_dur
print(f"Audio duration: {audio_dur:.2f}s (trimmed {delta:.2f}s of dead hook restarts)")

def t_shift(old_t):
    """Map timestamp from the 319.10s pre-hook-trim transcript onto the final audio."""
    return max(0.0, old_t - delta)

# ---------- 1. CLEAN CORRECTED SRT ----------
trans = json.loads((edit_dir / "v10_voice_pro.transcripcion.json").read_text(encoding="utf-8"))
FIXES = [
    (r"\bsin motos\b", "sin mods"),
    (r"\bsin dejar ir a un parche\b", "sin descargar un parche"),
    (r"\bsola, P90\b", "pistola, P90"),
    (r"\bhíbil\b", "híbrido"),
    (r"\babris\b", "abres"),
    (r"\bclavás\b", "clavas"),
    (r"\bdesastre divertidos\b", "desastres divertidos"),
    (r"\buna área\b", "un área"),
    (r"\bTrille\b", "Three.Quarks"),
    (r"\bweb gpu bfx\b", "WebGPU VFX"),
    (r"\bRaphagas Burts\b", "ráfagas burst"),
    (r"\by se activas la mira\b", "Y si activas la mira"),
    (r"\b¿Qué va de uno hasta 16\b", "que va de 1 hasta 16"),
    (r"\bama su mapa\b", "arma su mapa"),
    (r"\bde un derumo\b", "de humo"),
    (r"\bquerés\b", "quieres"),
    (r"\bla simulada es\b", "las simulas"),
    (r"\bMinimal Secure\b", "minimal secure"),
    (r"\btoques jugar\b", "toque jugar"),
    (r"\bpodés\b", "puedes"),
    (r"\bY menos sola cosa\b", "Dime una sola cosa"),
    (r"\bRocket Jump\b", "rocket-jump"),
    (r"\brayos X\b", "Rayos X"),
    (r"\bchrome\b", "Chrome"),
]
def clean_text(t):
    for pat, rep in FIXES:
        t = re.sub(pat, rep, t, flags=re.IGNORECASE)
    return t

def fmt_srt(t):
    t = max(0.0, t)
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02}:{int(m):02}:{int(s):02},{int((s % 1) * 1000):03}"

# Clean opening hook segments (replacing old 0..27.80s segments accurately)
# Actual new hook ≈ hook_a + hook_b + hook_c after silenceremove ≈ audio_dur - (319.10 - 27.80)
hook_end = t_shift(27.80)
srt_entries = [
    (0.05, min(hook_end * 0.38, 5.8), "Esto que acaba de pasar salió de una pistola normal,"),
    (min(hook_end * 0.38, 5.8), min(hook_end * 0.57, 9.2), "sin mods, sin descargar un parche y en una pestaña normal del navegador."),
    (min(hook_end * 0.57, 9.2), hook_end, "Le metí 100 rebotes, un área de explosión ridícula y física para mandarme volando al techo."),
]
for seg in trans["segmentos"]:
    if seg["end"] <= 28.0:
        continue
    a = max(hook_end, t_shift(seg["start"]))
    b = t_shift(seg["end"])
    if b - a < 0.25:
        continue
    txt = clean_text(seg["text"])
    # Clean leftover split word at start of segment 27.80
    if txt.startswith("el techo. "):
        txt = txt[len("el techo. "):]
    srt_entries.append((a, b, txt))

srt_lines = [f"{i}\n{fmt_srt(a)} --> {fmt_srt(b)}\n{t}\n" for i, (a, b, t) in enumerate(srt_entries, 1)]
srt_path = out_dir / "10_subtitulos.srt"
srt_path.write_text("\n".join(srt_lines), encoding="utf-8")
print(f"SRT saved: {srt_path} ({len(srt_entries)} entries)")

# ---------- 2. CLEAN FLAT ASS GRAPHICS (Veritasium/Fireship style) ----------
def fmt_ass(t):
    t = max(0.0, t)
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    cs = int(round((s % 1) * 100))
    if cs == 100:
        s += 1; cs = 0
    return f"{int(h)}:{int(m):02}:{int(s):02}.{cs:02}"

ass_header = """[Script Info]
Title: Armas que no deberian existir
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: HookSub,Segoe UI,54,&H00FFFFFF,&H0000E5FF,&H000B0D12,&H960B0D12,-1,0,0,0,100,100,0,0,3,10,0,2,80,80,75,1
Style: Card,Segoe UI,34,&H00FFFFFF,&H0038BDF8,&H000B0D12,&HCC0B0D12,-1,0,0,0,100,100,1.2,0,3,14,0,7,56,56,48,1
Style: Stat,Segoe UI,46,&H0049CAFF,&H0038BDF8,&H000B0D12,&HDD0B0D12,-1,0,0,0,100,100,1.0,0,3,16,0,9,56,56,48,1
Style: Note,Segoe UI,28,&H00E2E8F0,&H0038BDF8,&H000B0D12,&HCC0B0D12,-1,0,0,0,100,100,0.8,0,3,12,0,3,56,56,44,1
Style: Vote,Segoe UI,42,&H00FFFFFF,&H0038BDF8,&H000B0D12,&HDD0B0D12,-1,0,0,0,100,100,1.0,0,3,16,0,2,80,80,80,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = []
# Burned hook subtitles ONLY 0:00 -> ~10.8s
hook_lines = [
    (0.05, 3.00, "Esto salió de una {\\c&H0049CAFF&}pistola normal.{\\c&H00FFFFFF&}"),
    (3.00, 5.80, "Sin mods. Sin descargar un parche."),
    (5.80, 8.60, "Y en una pestaña normal de Chrome."),
    (8.60, min(11.6, hook_end * 0.72), "{\\c&H0049CAFF&}100 rebotes{\\c&H00FFFFFF&}  ·  explosión ridícula"),
]
for a, b, txt in hook_lines:
    ev.append(f"Dialogue: 2,{fmt_ass(a)},{fmt_ass(b)},HookSub,,0,0,0,,{txt}")

# Clean matte flat cards synced to Walter's voice (using t_shift for post-hook precision)
cards = [
    (0.10, 4.50, "Card", "{\\c&H0049CAFF&}ORIGIN/MAIN  ·  VIPER.IO EN CHROME"),
    (t_shift(29.0),  t_shift(36.0),  "Card", "PUENTE VIDEO 09  ·  {\\c&H00F8BD38&}MIRA x16 + RAYOS X"),
    (t_shift(48.0),  t_shift(56.0),  "Stat", "{\\c&H00F8BD38&}5 ARMAS BASE{\\c&H00FFFFFF&}\\N{\\fs26}Sin clonar 50 iguales"),
    (t_shift(71.0),  t_shift(78.5),  "Card", "RESORTE FÍSICO EN Z  ·  manual / auto / híbrido"),
    (t_shift(88.5),  t_shift(95.5),  "Stat", "{\\c&H0055FF55&}150 m/s{\\c&H00FFFFFF&}\\N{\\fs26}Francotirador · caída 0.1"),
    (t_shift(103.0), t_shift(109.5), "Card", "BOCA DE CAÑÓN  ·  {\\c&H0049CAFF&}PRECISIÓN 0.001"),
    (t_shift(124.5), t_shift(131.5), "Stat", "{\\c&H00F8BD38&}0 → 100 REBOTES{\\c&H00FFFFFF&}\\N{\\fs26}maxBounces por bala"),
    (t_shift(138.0), t_shift(150.5), "Note", "{\\c&H0049CAFF&}DATO REAL EN CÓDIGO:{\\c&H00FFFFFF&} impacts = 1 a 20 golpes  ·  radio 0.1–100 m  ·  máx 500 HP"),
    (t_shift(159.5), t_shift(169.5), "Stat", "{\\c&H0049CAFF&}ROCKET-JUMP{\\c&H00FFFFFF&}\\N{\\fs26}playerImpulseUp = 15  ·  Back = 5"),
    (t_shift(187.5), t_shift(199.5), "Card", "8 PERFILES VFX  ·  {\\c&H00F8BD38&}Three.Quarks + WebGPU VFX (MIT)"),
    (t_shift(212.5), t_shift(223.5), "Stat", "{\\c&H0055FF55&}MIRA 1x → 16x{\\c&H00FFFFFF&}\\N{\\fs26}Respiración · balanceo · 1.ª persona"),
    (t_shift(239.0), t_shift(248.0), "Card", "{\\c&H004444EF&}LO QUE FALTA HOY{\\c&H00FFFFFF&}\\N{\\fs26}0 melee nativas  ·  0 granadas nativas"),
    (t_shift(255.0), t_shift(261.5), "Stat", "{\\c&H004444EF&}33.31 MB{\\c&H00FFFFFF&}\\N{\\fs26}torreta.glb (434× la moto)"),
    (t_shift(264.5), t_shift(275.0), "Card", "{\\c&H0049CAFF&}MINIMAL SECURE{\\c&H00FFFFFF&}\\N{\\fs26}server/game/CombatTracker.ts"),
    (t_shift(311.5), audio_dur - 0.5, "Vote", "¿Qué pruebas primero con amigos?\\N{\\c&H0049CAFF&}Escopeta rocket-jump{\\c&H00FFFFFF&}   |   {\\c&H00F8BD38&}Pistola 100 rebotes{\\c&H00FFFFFF&}"),
]
for a, b, st, txt in cards:
    ev.append(f"Dialogue: 1,{fmt_ass(a)},{fmt_ass(b)},{st},,0,0,0,,{txt}")

ass_path = edit_dir / "10_graficos.ass"
ass_path.write_text(ass_header + "\n".join(ev) + "\n", encoding="utf-8")
print(f"ASS saved: {ass_path} ({len(ev)} events)")

# ---------- 3. BUILD EXACTLY TIMED SEGMENTS ALIGNED TO FINAL VOICE ----------
# Format: (alias_or_key, ss, target_end_in_final_audio, emote_tuple_or_None)
# emote_tuple = (emote_key, offset_inside_shot_s, dur_s)
raw_timeline = [
    ("c4",                 47.5,  t_shift(20.0),   None),  # Hook: pistolazo muzzle flash
    ("v_121959",           24.5,  t_shift(27.9),   None),  # Hook: volando hacia el techo (respaldo)
    ("c4",                 22.0,  t_shift(36.0),   None),  # Puente V09: mira x16 Rayos X
    ("c4",                 33.0,  t_shift(48.0),   None),  # "solo es una línea"
    ("card_5_armas",        0.0,  t_shift(62.0),   None),  # 5 armas base (Card 1)
    ("c4",                 89.5,  t_shift(71.0),   None),  # "en vivo se nota al segundo"
    ("c4",                 12.0,  t_shift(80.0),   None),  # 1ra persona sniper + resorte
    ("card_muzzle",         0.0,  t_shift(109.5),  None),  # MuzzleEditor 0.001 + resorte (Card 2)
    ("v_120352",           56.5,  t_shift(121.0),  None),  # "bala que muere en la pared"
    ("card_blast_rocket",   0.0,  t_shift(139.0),  None),  # 0->100 rebotes + blast + rocket (Card 3)
    ("v_12635",            77.0,  t_shift(152.0),  None),  # Acción física/chispas (respaldo)
    ("moto_jump",          64.5,  t_shift(163.5),  None),  # Potencia/fuego en curva (respaldo)
    ("v_121959",           33.0,  t_shift(172.0),  None),  # Cohete improvisado (respaldo)
    ("c3",                288.0,  t_shift(184.0),  None),  # Legibilidad de color vs chispazo
    ("card_8_vfx",          0.0,  t_shift(203.5),  None),  # 8 perfiles VFX con atlas reales (Card 4)
    ("c3",                 10.5,  t_shift(212.0),  None),  # Cinta/contraste sobre fondo oscuro
    ("c4",                 60.0,  t_shift(221.5),  None),  # Mira x16 sobre loop
    ("c4",                 97.0,  t_shift(229.0),  None),  # Mira x16 Rayos X silueta roja
    ("moto_race",          74.0,  t_shift(238.5),  None),  # Fluido en Chrome sin compilación
    ("c1",                 47.0,  t_shift(246.0),  None),  # Pausa honesta: "lo que falta"
    ("c3",                110.0,  t_shift(254.0),  None),  # 0 melee / 0 granadas
    ("card_torreta_size",   0.0,  t_shift(264.0),  None),  # torreta.glb 33.31 MB (Card 5)
    ("card_combat_tracker", 0.0,  t_shift(280.0),  ("em_no_puede", 1.2, 2.433)),  # minimal secure + emote
    ("c4",                107.0,  t_shift(292.0),  ("em_reirse",   6.5, 1.633)),  # "hoy no se muere" + emote
    ("c2",                180.0,  t_shift(302.0),  None),  # Cierre amplio Van Gogh
    ("moto_race",         118.0,  t_shift(311.5),  None),  # Inventar partidas con amigos
    ("c4",                118.0,  audio_dur,       ("em_pro",      2.0, 2.633)),  # Pregunta final + emote pro
]

# Convert ends to exact durations
shots = []
cur = 0.0
for idx, (key, ss, end_t, em) in enumerate(raw_timeline):
    dur = max(1.0, end_t - cur)
    shots.append((key, ss, dur, em, idx == len(raw_timeline) - 1))
    cur += dur

print(f"Total shots: {len(shots)} | Total dur: {sum(s[2] for s in shots):.2f}s vs audio: {audio_dur:.2f}s")

vf_3k = "fps=30,crop=3024:1700:0:150,scale=1920:1080:flags=lanczos,setsar=1,eq=contrast=1.06:saturation=1.12,unsharp=5:5:0.35:5:5:0.0,format=yuv420p"
vf_card = "fps=30,scale=1920:1080:flags=lanczos,setsar=1,format=yuv420p"

seg_paths = []
for i, (key, ss, dur, em, is_last) in enumerate(shots):
    sp = segs_dir / f"seg_{i:02d}.mp4"
    seg_paths.append(sp)
    src = srcs[key]
    is_img = key.startswith("card_")
    fade_sfx = f",fade=t=out:st={max(0.5, dur - 1.5):.2f}:d=1.5" if is_last else ""

    if em is None:
        if is_img:
            cmd = [
                ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
                "-loop", "1", "-t", f"{dur:.3f}", "-i", src,
                "-an", "-vf", vf_card + fade_sfx,
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
                "-g", "60", "-bf", "2", "-movflags", "+faststart", str(sp)
            ]
        else:
            cmd = [
                ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
                "-ss", f"{ss:.2f}", "-t", f"{dur:.3f}", "-i", src,
                "-an", "-vf", vf_3k + fade_sfx,
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
                "-g", "60", "-bf", "2", "-movflags", "+faststart", str(sp)
            ]
    else:
        em_key, em_off, em_dur = em
        em_path = srcs[em_key]
        em_end = em_off + em_dur
        base_vf = vf_card if is_img else vf_3k
        fc = (
            f"[0:v]{base_vf}[bg];"
            f"[1:v]fps=30,scale=340:340:flags=lanczos,format=yuva420p,"
            f"setpts=PTS-STARTPTS+{em_off:.3f}/TB[em];"
            f"[bg][em]overlay=W-w-50:H-h-40:enable='between(t,{em_off:.3f},{em_end:.3f})':eof_action=pass"
            f"{fade_sfx}[outv]"
        )
        if is_img:
            cmd = [
                ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
                "-loop", "1", "-t", f"{dur:.3f}", "-i", src,
                "-c:v", "libvpx-vp9", "-i", em_path,
                "-an", "-filter_complex", fc, "-map", "[outv]",
                "-t", f"{dur:.3f}",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
                "-g", "60", "-bf", "2", "-movflags", "+faststart", str(sp)
            ]
        else:
            cmd = [
                ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
                "-ss", f"{ss:.2f}", "-t", f"{dur:.3f}", "-i", src,
                "-c:v", "libvpx-vp9", "-i", em_path,
                "-an", "-filter_complex", fc, "-map", "[outv]",
                "-t", f"{dur:.3f}",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
                "-g", "60", "-bf", "2", "-movflags", "+faststart", str(sp)
            ]
    subprocess.run(cmd, check=True)
    print(f"  seg {i:02d}/{len(shots)-1} ({key:20s} {dur:5.2f}s{' +EMOTE' if em else ''}) OK")

concat_list = edit_dir / "segs_list.txt"
concat_list.write_text("\n".join(f"file '{p.as_posix()}'" for p in seg_paths), encoding="utf-8")

# ---------- 4. CONCAT + BURN ASS + MUX MASTER AUDIO ----------
raw_vid = edit_dir / "v10_video_raw.mp4"
subprocess.run([
    ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
    "-f", "concat", "-safe", "0", "-i", str(concat_list),
    "-c", "copy", str(raw_vid)
], check=True)

final_mp4 = out_dir / "10_video.mp4"
ass_esc = ass_path.as_posix().replace(":", r"\:")
subprocess.run([
    ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
    "-i", str(raw_vid), "-i", str(master_audio),
    "-vf", f"ass='{ass_esc}'",
    "-map", "0:v:0", "-map", "1:a:0",
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
    "-c:a", "copy", "-shortest", "-movflags", "+faststart", str(final_mp4)
], check=True)

out_dur = float(subprocess.check_output([
    ffprobe, "-v", "error", "-show_entries", "format=duration",
    "-of", "default=nw=1:nk=1", str(final_mp4)
], text=True).strip())
size_mb = final_mp4.stat().st_size / (1024 * 1024)
print(f"\nDONE FINAL VIDEO: {final_mp4} | {out_dur:.2f}s ({out_dur/60:.2f} min) | {size_mb:.1f} MB")

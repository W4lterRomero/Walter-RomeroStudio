import json, subprocess
from pathlib import Path

ffmpeg = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe"
ffprobe = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffprobe.exe"
scratch = Path(r"C:\Users\Usuario\.gemini\antigravity\brain\42d9ea8c-14d7-4978-81f2-0a0b5300a719\scratch\v10_edit")
src = str(scratch / "v10_raw.m4a")
sils = json.loads((scratch / "sils_10_parsed.json").read_text(encoding="utf-8"))

def snap_sil(t, mode="mid", max_dist=1.2):
    best = None
    best_d = 999.0
    for a, b in sils:
        if a <= t <= b:
            return t
        d = min(abs(a - t), abs(b - t))
        if d < best_d and d <= max_dist:
            best_d = d
            best = (a, b)
    if best is None:
        return t
    a, b = best
    if mode == "start":
        return max(a, b - 0.14)
    if mode == "end":
        return min(b, a + 0.14)
    return (a + b) / 2.0

# Clean non-retake ranges verified against transcript + silence log
raw_ranges = [
    ("hook_a",          11.27,  18.98),
    ("hook_b",          25.80,  28.80),
    ("hook_c",          29.10,  37.25),
    ("v09_espina",      41.20,  51.90),
    ("v09_linea",       56.90,  66.10),
    ("armas_5",         79.80,  92.60),
    ("armas_tripas",    97.15, 101.00),
    ("muzzle_intro",   101.90, 128.45),
    ("muzzle_caida",   130.60, 146.15),
    ("muzzle_editor",  149.20, 162.20),
    ("puente_pared",   168.15, 177.65),
    ("soltamos_freno", 182.60, 216.30),
    ("rocket_1",       220.30, 224.95),
    ("rocket_2",       228.60, 245.15),
    ("caos_intro",     247.90, 255.25),
    ("caos_chispazo",  259.65, 265.15),
    ("vfx_quarks",     265.30, 273.35),
    ("vfx_webgpu",     285.00, 300.20),
    ("estela",         309.20, 312.60),
    ("mira_x16",       315.05, 338.75),
    ("verdad_intro",   346.30, 378.65),
    ("verdad_srv",     399.30, 424.95),
    ("cierre_blindar", 429.25, 446.35),
    ("cierre_tocar",   451.80, 464.15),
]

ranges = []
for lbl, s, e in raw_ranges:
    ss = snap_sil(s, "start", 1.0)
    ee = snap_sil(e, "end", 1.0)
    if ee <= ss:
        ss, ee = s, e
    ranges.append((lbl, round(ss, 3), round(ee, 3)))
    print(f"{lbl:16s}: {ss:7.3f} -> {ee:7.3f}  (dur {ee-ss:5.2f}s)")

studio_cwd = r"C:\Users\Usuario\Desktop\Proyectos\walter-romero-studio"
rnnn_rel = "brand/rnnoise_voz.rnnn"

# Step 1: Concat clean takes with 25ms afades
parts_fc = []
concat_in = []
for i, (lbl, ss, ee) in enumerate(ranges):
    d = ee - ss
    fade_out = max(0.01, d - 0.025)
    parts_fc.append(
        f"[0:a]atrim=start={ss}:end={ee},asetpts=PTS-STARTPTS,"
        f"afade=t=in:st=0:d=0.025,afade=t=out:st={fade_out:.3f}:d=0.025[a{i}]"
    )
    concat_in.append(f"[a{i}]")

fc = ";".join(parts_fc) + f";{''.join(concat_in)}concat=n={len(ranges)}:v=0:a=1[rawcat]"
raw_wav = scratch / "v10_raw_concat.wav"
subprocess.run([
    ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
    "-i", src, "-filter_complex", fc, "-map", "[rawcat]",
    "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(raw_wav)
], check=True)
raw_dur = float(subprocess.check_output([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(raw_wav)], text=True).strip())
print(f"\nRAW CONCAT (retakes removed): {raw_dur:.2f}s ({raw_dur/60:.2f} min)")

# Step 2a: Denoise (relative path to rnnoise_voz.rnnn to prevent Windows FFmpeg crash)
denoise_wav = scratch / "v10_denoised.wav"
af1 = f"aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=85,adeclick,arnndn=m='{rnnn_rel}':mix=0.68,afftdn=nf=-26:tn=1"
r1 = subprocess.run([
    ffmpeg, "-y", "-hide_banner", "-loglevel", "warning",
    "-i", str(raw_wav), "-af", af1,
    "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(denoise_wav)
], cwd=studio_cwd, capture_output=True, text=True)
if r1.returncode != 0:
    print("WARN arnndn fallback:", r1.stderr[-300:])
    subprocess.run([
        ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(raw_wav),
        "-af", "aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=85,adeclick,afftdn=nf=-26:tn=1",
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(denoise_wav)
    ], check=True)

# Step 2b: Real-waveform silenceremove + Broadcast Pro EQ/compression/loudnorm
af2 = (
    "silenceremove=stop_periods=-1:stop_duration=0.38:stop_threshold=-36dB:stop_silence=0.14,"
    "equalizer=f=150:t=q:w=1.1:g=2.4,"
    "equalizer=f=3400:t=q:w=1.3:g=2.6,"
    "equalizer=f=7500:t=q:w=1.6:g=-1.8,"
    "speechnorm=e=6:r=0.0001:l=1,"
    "acompressor=threshold=-16dB:ratio=3.0:attack=8:release=100:makeup=2,"
    "loudnorm=I=-15:TP=-1.2:LRA=9"
)
voice_wav = scratch / "v10_voice_pro.wav"
subprocess.run([
    ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
    "-i", str(denoise_wav), "-af", af2,
    "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(voice_wav)
], check=True)
pro_dur = float(subprocess.check_output([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(voice_wav)], text=True).strip())
print(f"PRO VOICE (silenceremove + Broadcast Pro): {pro_dur:.2f}s ({pro_dur/60:.2f} min)")

# Step 3: Mix with bgm_energetico.mp3 (-24 dB)
bgm = r"C:\Users\Usuario\Desktop\Proyectos\walter-romero-studio\brand\bgm_energetico.mp3"
final_m4a = scratch / "v10_master_audio.m4a"
fade_st = max(0.0, pro_dur - 2.5)
mix_fc = (
    f"[1:a]aloop=loop=-1:size=2e+09,atrim=0:{pro_dur:.3f},asetpts=PTS-STARTPTS,"
    f"volume=-24dB,afade=t=in:st=0:d=1.2,afade=t=out:st={fade_st:.3f}:d=2.5[bgm];"
    f"[0:a]asetpts=PTS-STARTPTS[vox];"
    f"[vox][bgm]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,alimiter=limit=0.92[out]"
)
subprocess.run([
    ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
    "-i", str(voice_wav), "-i", bgm, "-filter_complex", mix_fc, "-map", "[out]",
    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", str(final_m4a)
], check=True)
print(f"MASTER AUDIO READY: {final_m4a}")

(scratch / "ranges_used.json").write_text(json.dumps({"raw_dur": raw_dur, "pro_dur": pro_dur, "ranges": ranges}, indent=2), encoding="utf-8")

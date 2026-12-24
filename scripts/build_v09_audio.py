import json, subprocess
from pathlib import Path

ffmpeg = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffmpeg.exe"
ffprobe = r"C:\Users\Usuario\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.1-full_build\bin\ffprobe.exe"
src = r"C:\Users\Usuario\Desktop\Proyectos\walter-romero-studio\grabaciones\nuevas\recording_20.m4a"
rnnn = r"C:\Users\Usuario\Desktop\Proyectos\walter-romero-studio\brand\rnnoise_voz.rnnn"
scratch = Path(r"C:\Users\Usuario\.gemini\antigravity\brain\42d9ea8c-14d7-4978-81f2-0a0b5300a719\scratch\v09_edit")
scratch.mkdir(parents=True, exist_ok=True)
sils = json.loads(Path(r"C:\Users\Usuario\.gemini\antigravity\brain\42d9ea8c-14d7-4978-81f2-0a0b5300a719\scratch\sils_20_parsed.json").read_text(encoding="utf-8"))

def snap_sil(t, mode="mid", max_dist=1.2):
    """Snap boundary t inside nearest real silence interval."""
    best = None
    best_d = 999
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

# Clean non-retake ranges (label, rough_start, rough_end)
raw_ranges = [
    ("hook_de_esto",       0.55,   3.30),
    ("hook_mismo_proy",   11.60,  18.00),
    ("hook_no_poligonos", 26.50,  38.65),
    ("hook_como_pinta",   43.35,  48.65),
    ("luz_mayoria",       52.00,  57.50),
    ("luz_baja_modelos",  64.40,  71.50),
    ("luz_fondo_cielo",   81.80, 101.60),
    ("luz_no_complejo",  112.10, 115.05),
    ("luz_fogata",       117.80, 135.10),
    ("vg_intro",         136.75, 144.40),
    ("vg_estilo",        149.40, 152.90),
    ("vg_171_lineas",    164.00, 167.85),
    ("vg_75kb",          168.70, 171.75),
    ("vg_presets_clava", 177.90, 214.40),
    ("vg_se_mueve",      220.60, 224.30),
    ("vg_otros_estilos", 229.40, 237.10),
    ("xray_intro",       242.50, 293.35),
    ("xray_mira16",      299.10, 307.75),
    ("verdad_dia",       309.65, 346.80),
    ("verdad_niebla",    348.70, 372.85),
    ("costo_chrome",     378.50, 389.00),
    ("costo_problema",   395.20, 411.65),
    ("costo_180m",       418.20, 441.20),
    ("cierre_tesis",     447.20, 484.30),
    ("cierre_vota",      486.70, 495.75),
    ("cierre_sub",       500.30, 504.10),
]

ranges = []
for lbl, s, e in raw_ranges:
    ss = snap_sil(s, "start", 1.2)
    ee = snap_sil(e, "end", 1.2)
    ranges.append((lbl, round(ss, 3), round(ee, 3)))
    print(f"{lbl:20s}: {ss:7.3f} -> {ee:7.3f}  (dur {ee-ss:5.2f}s)")

# Escape rnnoise path: use relative path with studio cwd to avoid FFmpeg Windows arnndn crash
studio_cwd = r"C:\Users\Usuario\Desktop\Proyectos\walter-romero-studio"
rnnn_rel = "brand/rnnoise_voz.rnnn"

# Step 1: Slice and concat cleanly with 25ms afades into raw_concat.wav
parts_fc = []
concat_in = []
for i, (lbl, ss, ee) in enumerate(ranges):
    d = ee - ss
    fade_out = max(0.01, d - 0.025)
    parts_fc.append(f"[0:a]atrim=start={ss}:end={ee},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.025,afade=t=out:st={fade_out:.3f}:d=0.025[a{i}]")
    concat_in.append(f"[a{i}]")

fc = ";".join(parts_fc) + f";{''.join(concat_in)}concat=n={len(ranges)}:v=0:a=1[rawcat]"
raw_wav = scratch / "v09_raw_concat.wav"
subprocess.run([
    ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
    "-i", src, "-filter_complex", fc, "-map", "[rawcat]",
    "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(raw_wav)
], check=True)
raw_dur = float(subprocess.check_output([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(raw_wav)], text=True).strip())
print(f"\nRAW CONCAT (retakes removed): {raw_dur:.2f}s ({raw_dur/60:.2f} min)")

# Step 2: Apply exact Broadcast Pro chain with real-waveform silenceremove
# (Run in 2 clean FFmpeg sub-steps if needed, starting with relative arnndn path)
denoise_wav = scratch / "v09_denoised.wav"
pro_wav_af1 = (
    f"aformat=sample_rates=48000:channel_layouts=stereo,"
    f"highpass=f=85,adeclick,"
    f"arnndn=m='{rnnn_rel}':mix=0.68,"
    f"afftdn=nf=-26:tn=1"
)
r1 = subprocess.run([
    ffmpeg, "-y", "-hide_banner", "-loglevel", "warning",
    "-i", str(raw_wav), "-af", pro_wav_af1,
    "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(denoise_wav)
], cwd=studio_cwd, capture_output=True, text=True)
if r1.returncode != 0:
    print("WARN arnndn failed, falling back cleanly to afftdn+highpass+adeclick:", r1.stderr[-300:])
    subprocess.run([
        ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(raw_wav),
        "-af", "aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=85,adeclick,afftdn=nf=-26:tn=1",
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(denoise_wav)
    ], check=True)

pro_af2 = (
    f"silenceremove=stop_periods=-1:stop_duration=0.38:stop_threshold=-36dB:stop_silence=0.14,"
    f"equalizer=f=150:t=q:w=1.1:g=2.4,"
    f"equalizer=f=3400:t=q:w=1.3:g=2.6,"
    f"equalizer=f=7500:t=q:w=1.6:g=-1.8,"
    f"speechnorm=e=6:r=0.0001:l=1,"
    f"acompressor=threshold=-16dB:ratio=3.0:attack=8:release=100:makeup=2,"
    f"loudnorm=I=-15:TP=-1.2:LRA=9"
)
voice_wav = scratch / "v09_voice_pro.wav"
subprocess.run([
    ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
    "-i", str(denoise_wav), "-af", pro_af2,
    "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(voice_wav)
], check=True)
pro_dur = float(subprocess.check_output([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(voice_wav)], text=True).strip())
print(f"PRO VOICE (silenceremove + Broadcast Pro): {pro_dur:.2f}s ({pro_dur/60:.2f} min)")

# Mix with bgm_energetico.mp3 (-24 dB)
bgm = r"C:\Users\Usuario\Desktop\Proyectos\walter-romero-studio\brand\bgm_energetico.mp3"
final_m4a = scratch / "v09_master_audio.m4a"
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

# Save metadata
(scratch / "ranges_used.json").write_text(json.dumps({"raw_dur": raw_dur, "pro_dur": pro_dur, "ranges": ranges}, indent=2), encoding="utf-8")

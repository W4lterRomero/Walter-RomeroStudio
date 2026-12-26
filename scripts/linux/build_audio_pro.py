#!/usr/bin/env python3
"""
Walter Romero Studio — Procesador Broadcast Pro de Audio (Linux / Multiplataforma)

Aplica la cadena bloqueada del estudio a cualquier voz grabada (.m4a / .wav):
  1) Recorte opcional de tomas buenas (--keep "0.5-12.3,18.0-45.2,...")
  2) RNNoise neural (brand/rnnoise_voz.rnnn) + corte de silencios por onda real
     silenceremove=stop_periods=-1:stop_duration=0.38:stop_threshold=-36dB:stop_silence=0.14
  3) Cadena Broadcast Pro: highpass=80, lowpass=13500, adeclick, afftdn, EQ cálida/presencia,
     compresor suave, speechnorm y loudnorm (-15 LUFS / -1.5 dBTP)
  4) Mezcla con BGM (brand/bgm_energetico.mp3) a -24 dB con fade-out de 2.5s y alimiter=0.92.

Uso:
  python3 scripts/linux/build_audio_pro.py --input voz.m4a --out-dir ./salida
  python3 scripts/linux/build_audio_pro.py --input voz.m4a --out-dir ./salida --keep "1.2-45.0,52.0-120.5"
"""
import argparse
import subprocess
from pathlib import Path

STUDIO_DIR = Path(__file__).resolve().parents[2]
RNNN = STUDIO_DIR / "brand" / "rnnoise_voz.rnnn"
BGM = STUDIO_DIR / "brand" / "bgm_energetico.mp3"


def probe_dur(path: Path) -> float:
    return float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(path),
    ], text=True).strip())


def main():
    ap = argparse.ArgumentParser(description="Cadena Broadcast Pro de audio (Walter Romero Studio)")
    ap.add_argument("--input", required=True, help="Archivo original de voz (.m4a/.wav/.mp3)")
    ap.add_argument("--out-dir", required=True, help="Carpeta de salida (crea voice_pro.wav y master_audio.m4a)")
    ap.add_argument("--keep", default="", help="Segmentos a conservar en segundos: 'a-b,c-d,...' (opcional)")
    ap.add_argument("--bgm-db", type=float, default=-24.0, help="Volumen de BGM en dB (recomendado -23 a -25)")
    ap.add_argument("--prefix", default="master", help="Prefijo de salida (ej. v12 -> v12_master_audio.m4a)")
    args = ap.parse_args()

    inp = Path(args.input).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    if not inp.exists():
        raise FileNotFoundError(f"No existe el audio de entrada: {inp}")
    if not RNNN.exists() or not BGM.exists():
        raise FileNotFoundError(f"Faltan assets de marca en {STUDIO_DIR / 'brand'}")

    source = inp
    if args.keep.strip():
        parts = []
        for tok in args.keep.split(","):
            a, b = [float(x) for x in tok.strip().split("-")]
            parts.append((a, b))
        trimmed = out_dir / f"{args.prefix}_trimmed.wav"
        fc = []
        labels = []
        for i, (a, b) in enumerate(parts):
            fc.append(f"[0:a]atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS[a{i}]")
            labels.append(f"[a{i}]")
        fc.append("".join(labels) + f"concat=n={len(parts)}:v=0:a=1[outa]")
        subprocess.run([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-i", str(inp), "-filter_complex", ";".join(fc), "-map", "[outa]",
            "-ar", "48000", "-ac", "1", str(trimmed),
        ], check=True)
        source = trimmed
        print(f"[AUDIO] Tomas recortadas: {probe_dur(trimmed):.2f}s")

    voice_pro = out_dir / f"{args.prefix}_voice_pro.wav"
    rnnn_esc = str(RNNN).replace("\\", "/").replace(":", "\\:")
    af_voice = (
        f"highpass=f=80,lowpass=f=13500,adeclick,"
        f"arnndn=m='{rnnn_esc}':mix=0.82,"
        f"afftdn=nf=-26,"
        f"silenceremove=stop_periods=-1:stop_duration=0.38:stop_threshold=-36dB:stop_silence=0.14,"
        f"equalizer=f=190:t=q:w=1.2:g=2.2,"
        f"equalizer=f=450:t=q:w=1.4:g=-2.0,"
        f"equalizer=f=3200:t=q:w=1.3:g=2.8,"
        f"equalizer=f=9500:t=q:w=1.0:g=1.8,"
        f"acompressor=threshold=-20dB:ratio=3.2:attack=12:release=140:makeup=3,"
        f"speechnorm=e=6:r=0.0002:l=1,"
        f"loudnorm=I=-15:TP=-1.5:LRA=9"
    )
    subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(source), "-af", af_voice, "-ar", "48000", "-ac", "2", str(voice_pro),
    ], check=True)
    dur = probe_dur(voice_pro)
    print(f"[AUDIO] Voz Broadcast Pro lista: {voice_pro} ({dur:.2f}s)")

    master = out_dir / f"{args.prefix}_master_audio.m4a"
    fade_st = max(0.5, dur - 2.5)
    fc_mix = (
        f"[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[v];"
        f"[1:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
        f"atrim=0:{dur:.3f},volume={args.bgm_db:.1f}dB,afade=t=in:st=0:d=0.6,"
        f"afade=t=out:st={fade_st:.3f}:d=2.5[m];"
        f"[v][m]amix=inputs=2:duration=first:dropout_transition=2:normalize=0,"
        f"alimiter=limit=0.92[out]"
    )
    subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(voice_pro), "-stream_loop", "-1", "-i", str(BGM),
        "-filter_complex", fc_mix, "-map", "[out]",
        "-c:a", "aac", "-b:a", "192k", str(master),
    ], check=True)
    print(f"[AUDIO] Master final listo: {master} ({probe_dur(master):.2f}s)")


if __name__ == "__main__":
    main()

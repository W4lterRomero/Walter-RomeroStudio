"""Transcribe un video localmente con faster-whisper (CPU, int8).

Uso:
    python scripts/transcribir.py grabaciones/nuevas/mi_video.mp4 [--modelo small] [--idioma es]

Genera junto al video:
    <nombre>.transcripcion.json  -> segmentos + palabras con tiempos + silencios
    <nombre>.srt                 -> subtitulos simples
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import types
from pathlib import Path

import numpy as np

# Decodificamos audio directo con ffmpeg; evitamos cargar PyAV (no se usa)
if "av" not in sys.modules:
    sys.modules["av"] = types.ModuleType("av")

from faster_whisper import WhisperModel

SILENCIO_MIN = 0.7  # segundos entre palabras para contarlo como silencio


def encontrar_ffmpeg() -> str:
    encontrado = shutil.which("ffmpeg")
    if encontrado:
        return encontrado
    base = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    for p in base.rglob("ffmpeg.exe"):
        return str(p)
    raise FileNotFoundError("No se encontro ffmpeg.exe")


def cargar_audio_16k(video: Path) -> np.ndarray:
    cmd = [
        encontrar_ffmpeg(), "-hide_banner", "-loglevel", "error",
        "-i", str(video), "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "pipe:1",
    ]
    pcm = subprocess.check_output(cmd)
    return np.frombuffer(pcm, dtype=np.float32)


def fmt_srt(t: float) -> str:
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02}:{int(m):02}:{int(s):02},{int((s % 1) * 1000):03}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--modelo", default="small", help="tiny, base, small, medium")
    ap.add_argument("--idioma", default="es")
    args = ap.parse_args()

    video = Path(args.video)
    audio = cargar_audio_16k(video)
    model = WhisperModel(args.modelo, device="cpu", compute_type="int8")
    segments, info = model.transcribe(
        audio, language=args.idioma, word_timestamps=True, vad_filter=True
    )

    segs, palabras = [], []
    for s in segments:
        words = [
            {"w": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3), "p": round(w.probability, 3)}
            for w in (s.words or [])
        ]
        segs.append({"start": round(s.start, 3), "end": round(s.end, 3), "text": s.text.strip(), "words": words})
        palabras.extend(words)
        print(f"[{s.start:7.2f} -> {s.end:7.2f}] {s.text.strip()}")

    silencios = []
    prev_end = 0.0
    for w in palabras:
        if w["start"] - prev_end >= SILENCIO_MIN:
            silencios.append({"start": round(prev_end, 3), "end": w["start"]})
        prev_end = w["end"]
    if info.duration - prev_end >= SILENCIO_MIN:
        silencios.append({"start": round(prev_end, 3), "end": round(info.duration, 3)})

    out = {
        "video": str(video),
        "duracion": round(info.duration, 3),
        "idioma": info.language,
        "segmentos": segs,
        "silencios": silencios,
    }
    base = video.with_suffix("")
    Path(f"{base}.transcripcion.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(f"{base}.srt", "w", encoding="utf-8") as f:
        for i, s in enumerate(segs, 1):
            f.write(f"{i}\n{fmt_srt(s['start'])} --> {fmt_srt(s['end'])}\n{s['text']}\n\n")
    print(f"\nListo: {base}.transcripcion.json  ({len(segs)} segmentos, {len(silencios)} silencios)")


if __name__ == "__main__":
    main()

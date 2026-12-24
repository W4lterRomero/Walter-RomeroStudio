"""Sintetiza el jingle de introduccion oficial del canal Walter Romero (2.2s, estilo tech-gamer synthwave).

Genera:
    brand/intro_music.mp3  (48kHz stereo, listo para FFmpeg)
"""
import os
import shutil
import subprocess
import wave
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parent.parent
BRAND = RAIZ / "brand"
SR = 48000
DUR = 2.2  # coincide con INTRO_SEG (2.0s) + cola suave


def encontrar_ffmpeg() -> str:
    f = shutil.which("ffmpeg")
    if f:
        return f
    base = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    for p in base.rglob("ffmpeg.exe"):
        return str(p)
    raise FileNotFoundError("No se encontro ffmpeg.exe")


def saw_suave(freq: float, t: np.ndarray) -> np.ndarray:
    # Suma de 5 armonicos para un synth calido sin aliasing
    y = np.zeros_like(t)
    for k in range(1, 6):
        y += np.sin(2 * np.pi * freq * k * t) / k
    return y * 0.6


def main() -> None:
    n = int(SR * DUR)
    t = np.linspace(0, DUR, n, endpoint=False)
    L = np.zeros(n)
    R = np.zeros(n)

    # 1. Riser sutil (0.0 -> 0.45s): barrido de ruido filtrado
    rng = np.random.default_rng(42)
    noise = rng.normal(0, 1, n)
    # Filtro paso-bajo simple por media movil
    kernel = np.ones(18) / 18.0
    noise = np.convolve(noise, kernel, mode="same")
    riser_env = np.where(t < 0.45, (t / 0.45) ** 2, np.exp(-(t - 0.45) * 14.0)) * 0.22
    L += noise * riser_env * 0.9
    R += noise * riser_env * 1.1

    # 2. Sub-bass impact + kick punchy en t=0.40s (Am: A1 = 55Hz)
    tb = np.maximum(0.0, t - 0.40)
    mask_b = t >= 0.40
    kick_freq = 55.0 + 115.0 * np.exp(-tb * 28.0)
    kick_phase = 2 * np.pi * np.cumsum(kick_freq) / SR
    kick_env = np.exp(-tb * 4.2) * mask_b
    sub = np.sin(kick_phase) * kick_env * 0.65
    L += sub
    R += sub

    # 3. Arpegio cyber-gamer brillante (A4, C5, E5, G5, A5) con stereo widening
    notas = [
        (0.40, 440.00, 0.28, -0.35),  # A4
        (0.56, 523.25, 0.28,  0.35),  # C5
        (0.72, 659.25, 0.30, -0.25),  # E5
        (0.88, 783.99, 0.35,  0.25),  # G5
        (1.06, 880.00, 0.95,  0.00),  # A5 (resolucion epica)
    ]
    for start, freq, dur_n, pan in notas:
        tn = t - start
        m = (tn >= 0) & (tn <= dur_n + 0.5)
        env = np.where(m, np.minimum(1.0, tn / 0.012) * np.exp(-np.maximum(0.0, tn) * (3.2 if dur_n > 0.5 else 7.5)), 0.0)
        sig = (saw_suave(freq, np.maximum(0.0, tn)) * 0.55 + np.sin(2 * np.pi * freq * 2 * np.maximum(0.0, tn)) * 0.25) * env * 0.34
        gL = np.sqrt(0.5 * (1.0 - pan))
        gR = np.sqrt(0.5 * (1.0 + pan))
        L += sig * gL
        R += sig * gR

    # 4. Pad/acorde calido Am9 (A3, E4, B4, C5) que entra en t=1.06s
    tp = np.maximum(0.0, t - 1.04)
    mp = t >= 1.04
    pad_env = np.where(mp, np.minimum(1.0, tp / 0.12) * np.exp(-tp * 2.1), 0.0) * 0.14
    for f_pad, detune in [(220.0, 0.6), (329.63, -0.7), (493.88, 0.9), (523.25, -0.5)]:
        L += np.sin(2 * np.pi * (f_pad + detune) * t) * pad_env
        R += np.sin(2 * np.pi * (f_pad - detune) * t) * pad_env

    # 5. Fade-out limpio al final + soft limiter
    fade = np.where(t > DUR - 0.30, np.maximum(0.0, (DUR - t) / 0.30), 1.0)
    L = np.tanh(L * fade * 1.15) * 0.88
    R = np.tanh(R * fade * 1.15) * 0.88

    stereo = np.stack([L, R], axis=1)
    pcm = (stereo * 32767).astype(np.int16)

    wav_path = BRAND / "intro_music.wav"
    mp3_path = BRAND / "intro_music.mp3"
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    subprocess.run(
        [encontrar_ffmpeg(), "-hide_banner", "-loglevel", "error", "-y", "-i", str(wav_path), "-b:a", "192k", str(mp3_path)],
        check=True,
    )
    wav_path.unlink(missing_ok=True)
    print(f"Intro musical lista: {mp3_path}")


if __name__ == "__main__":
    main()

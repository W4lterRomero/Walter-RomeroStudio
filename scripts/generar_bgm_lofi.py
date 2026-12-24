"""Genera una pista Lo-Fi instrumental suave y relajada (60s en bucle perfecto, 100% libre de derechos)
para usar como musica de fondo a -26 dB debajo de la voz en Walter Romero Studio.

Genera:
    brand/bgm_lofi.mp3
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
BPM = 80
BEAT = 60.0 / BPM          # 0.75s por tiempo
BAR = BEAT * 4             # 3.0s por compas
BARS = 16                  # 48s bucle exacto
DUR = BAR * BARS


def encontrar_ffmpeg() -> str:
    f = shutil.which("ffmpeg")
    if f:
        return f
    base = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    for p in base.rglob("ffmpeg.exe"):
        return str(p)
    raise FileNotFoundError("No se encontro ffmpeg.exe")


def lp_filter(x: np.ndarray, alpha: float) -> np.ndarray:
    # Filtro paso-bajo calido 1 polo (vectorizado aproximado con media movil doble para rapidez en Python)
    k = max(2, int(round(1.0 / max(alpha, 0.005))))
    w = np.ones(k) / k
    y = np.convolve(x, w, mode="same")
    return np.convolve(y, w, mode="same")


def main() -> None:
    n = int(SR * DUR)
    t = np.linspace(0, DUR, n, endpoint=False)
    L = np.zeros(n)
    R = np.zeros(n)

    # Progresion Lo-Fi calida de 4 compases (Am9 -> Fmaj7 -> Dm9 -> Em7) repetida 4 veces
    acordes = [
        [220.00, 261.63, 329.63, 392.00, 493.88],  # Am9
        [174.61, 220.00, 261.63, 329.63, 392.00],  # Fmaj9
        [146.83, 220.00, 261.63, 329.63, 440.00],  # Dm9
        [164.81, 246.94, 293.66, 392.00, 493.88],  # Em7
    ]
    bajos = [110.00, 87.31, 73.42, 82.41]

    # 1. Rhodes / Electric Piano calido (pad suave con ligera modulacion)
    for bar_idx in range(BARS):
        t0 = bar_idx * BAR
        chord = acordes[bar_idx % 4]
        bass = bajos[bar_idx % 4]
        i0 = int(t0 * SR)
        i1 = int((t0 + BAR) * SR)
        tb = np.linspace(0, BAR, i1 - i0, endpoint=False)

        # Envolvente suave tipo Rhodes
        env = np.minimum(1.0, tb / 0.08) * np.exp(-tb * 0.65)
        env *= np.minimum(1.0, (BAR - tb) / 0.12)

        sig_l = np.zeros_like(tb)
        sig_r = np.zeros_like(tb)
        for j, f in enumerate(chord):
            det = 0.35 if j % 2 == 0 else -0.35
            tone = np.sin(2 * np.pi * f * tb) * 0.75 + np.sin(2 * np.pi * f * 2 * tb) * 0.15 * np.exp(-tb * 2.5)
            pan = -0.3 + 0.6 * (j / max(1, len(chord) - 1))
            sig_l += tone * np.sqrt(0.5 * (1 - pan)) * 0.12
            sig_r += tone * np.sqrt(0.5 * (1 + pan)) * 0.12

        # Bajo redondo suave
        sub_env = np.minimum(1.0, tb / 0.05) * np.exp(-tb * 0.5)
        sub = np.sin(2 * np.pi * bass * tb) * sub_env * 0.22
        L[i0:i1] += (sig_l * env) + sub
        R[i0:i1] += (sig_r * env) + sub

        # 2. Bateria Lo-Fi muy suave (kick en 1 y 3.5, snare/brush suave en 2 y 4, hi-hat sutil en corcheas)
        rng = np.random.default_rng(100 + bar_idx)
        for k_beat in [0.0, 2.5]:
            ki = i0 + int(k_beat * BEAT * SR)
            kl = min(int(0.18 * SR), n - ki)
            tk = np.linspace(0, kl / SR, kl, endpoint=False)
            kf = 52.0 + 70.0 * np.exp(-tk * 30.0)
            kick = np.sin(2 * np.pi * np.cumsum(kf) / SR) * np.exp(-tk * 14.0) * 0.22
            L[ki:ki + kl] += kick
            R[ki:ki + kl] += kick

        for s_beat in [1.0, 3.0]:
            si = i0 + int(s_beat * BEAT * SR)
            sl = min(int(0.14 * SR), n - si)
            ts = np.linspace(0, sl / SR, sl, endpoint=False)
            sn = lp_filter(rng.normal(0, 1, sl), 0.15) * np.exp(-ts * 22.0) * 0.09
            L[si:si + sl] += sn
            R[si:si + sl] += sn

        for h_step in range(8):
            hi = i0 + int((h_step * 0.5) * BEAT * SR)
            hl = min(int(0.04 * SR), n - hi)
            th = np.linspace(0, hl / SR, hl, endpoint=False)
            hat = rng.normal(0, 1, hl) * np.exp(-th * 75.0) * (0.025 if h_step % 2 == 0 else 0.015)
            L[hi:hi + hl] += hat * 0.85
            R[hi:hi + hl] += hat * 1.15

    # Calidez general (paso bajo suave para que nunca moleste a la voz humana)
    L = lp_filter(L, 0.28)
    R = lp_filter(R, 0.28)

    # Normalizar a nivel limpio (renderizar_ffmpeg la bajara a -26 dB)
    peak = max(np.max(np.abs(L)), np.max(np.abs(R)), 1e-6)
    L = (L / peak) * 0.75
    R = (R / peak) * 0.75

    stereo = np.stack([L, R], axis=1)
    pcm = (stereo * 32767).astype(np.int16)

    wav_path = BRAND / "bgm_lofi.wav"
    mp3_path = BRAND / "bgm_lofi.mp3"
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
    print(f"Musica Lo-Fi generada: {mp3_path} ({DUR:.0f}s bucle)")


if __name__ == "__main__":
    main()

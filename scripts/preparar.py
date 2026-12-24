"""Prepara una grabacion para edicion con minimo consumo de tokens.

Uso:
    python scripts/preparar.py grabaciones/nuevas/mi_video.mp4 [--modelo small] [--idioma es]

Genera junto al video:
    <nombre>.transcripcion.json  -> palabras con tiempos exactos (para renderizar.py)
    <nombre>.guion.txt           -> guion compacto por frases + metadatos (para Antigravity)
    <nombre>.storyboard.jpg      -> 1 sola cuadricula visual con timestamps (para zooms/callouts)
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def encontrar_bin(nombre: str) -> str:
    encontrado = shutil.which(nombre)
    if encontrado:
        return encontrado
    base = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    for p in base.rglob(f"{nombre}.exe"):
        return str(p)
    raise FileNotFoundError(f"No se encontro {nombre}.exe")


def probe_video(ffprobe: str, video: Path) -> dict:
    cmd = [
        ffprobe, "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate:format=duration",
        "-of", "json", str(video),
    ]
    data = json.loads(subprocess.check_output(cmd, text=True))
    st = data["streams"][0]
    num, den = (int(x) for x in st["r_frame_rate"].split("/"))
    fps = round(num / den) if den else 30
    dur = float(data["format"]["duration"])
    return {"ancho": int(st["width"]), "alto": int(st["height"]), "fps": fps, "duracion": round(dur, 3)}


def generar_storyboard(ffmpeg: str, video: Path, dur: float, salida: Path) -> None:
    import tempfile
    frames = min(16, max(4, int(dur // 20) + 1))
    cols = 4
    rows = (frames + cols - 1) // cols
    step = max(dur / frames, 1.0)
    with tempfile.TemporaryDirectory(prefix="wr_sb_") as td:
        tmp = Path(td)
        for i in range(frames):
            ts = min(dur - 0.5, i * step + 1.0)
            subprocess.run([
                ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
                "-ss", f"{max(0.0, ts):.2f}", "-i", str(video),
                "-frames:v", "1", "-vf", "scale=480:-1", str(tmp / f"f_{i}.jpg"),
            ], check=True)
        subprocess.run([
            ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
            "-i", str(tmp / "f_%d.jpg"), "-vf", f"tile={cols}x{rows}", "-frames:v", "1", str(salida),
        ], check=True)


def calcular_cortes_sin_silencios(dur: float, silencios: list[dict], margen: float = 0.15) -> list[dict]:
    cortes = []
    cur = 0.0
    for s in silencios:
        fin = max(cur, s["start"] + margen)
        if fin - cur >= 0.35:
            cortes.append({"inicio": round(cur, 3), "fin": round(fin, 3)})
        cur = max(cur, s["end"] - margen)
    if dur - cur >= 0.35:
        cortes.append({"inicio": round(cur, 3), "fin": round(dur, 3)})
    return cortes or [{"inicio": 0.0, "fin": round(dur, 3)}]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--modelo", default="small")
    ap.add_argument("--idioma", default="es")
    args = ap.parse_args()

    video = Path(args.video)
    if not video.is_absolute():
        video = (RAIZ / video).resolve()
    base = video.with_suffix("")

    ffmpeg = encontrar_bin("ffmpeg")
    ffprobe = encontrar_bin("ffprobe")
    meta = probe_video(ffprobe, video)

    trans_path = Path(f"{base}.transcripcion.json")
    if not trans_path.exists():
        subprocess.run(
            [sys.executable, str(RAIZ / "scripts" / "transcribir.py"), str(video), "--modelo", args.modelo, "--idioma", args.idioma],
            check=True,
        )

    trans = json.loads(trans_path.read_text(encoding="utf-8"))
    cortes_auto = calcular_cortes_sin_silencios(meta["duracion"], trans.get("silencios", []))

    # Guion compacto (muy pocos tokens)
    lineas = [
        f"VIDEO: {video.relative_to(RAIZ).as_posix() if video.is_relative_to(RAIZ) else video}",
        f"META: {meta['ancho']}x{meta['alto']} @ {meta['fps']}fps | duracion={meta['duracion']}s",
        f"CORTES_SIN_SILENCIOS: {json.dumps(cortes_auto)}",
        "--- FRASES ---",
    ]
    for i, seg in enumerate(trans.get("segmentos", []), 1):
        lineas.append(f"{i:02d} [{seg['start']:6.2f}-{seg['end']:6.2f}] {seg['text']}")
    guion_path = Path(f"{base}.guion.txt")
    guion_path.write_text("\n".join(lineas), encoding="utf-8")

    story_path = Path(f"{base}.storyboard.jpg")
    generar_storyboard(ffmpeg, video, meta["duracion"], story_path)

    print(f"Guion compacto : {guion_path}")
    print(f"Storyboard     : {story_path}")


if __name__ == "__main__":
    main()

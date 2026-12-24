"""Construye los props completos de Remotion (inyectando palabras automaticamente) y renderiza.

Uso:
    python scripts/renderizar.py grabaciones/nuevas/mi_video.plan.json [--formato youtube|short|ambos]
"""
import argparse
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
REMOTION = RAIZ / "remotion"
PUBLIC = REMOTION / "public"
VIDEOS_FINALES = RAIZ / "videos_finales"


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
        "-show_entries", "stream=width,height,r_frame_rate",
        "-of", "json", str(video),
    ]
    st = json.loads(subprocess.check_output(cmd, text=True))["streams"][0]
    num, den = (int(x) for x in st["r_frame_rate"].split("/"))
    return {"ancho": int(st["width"]), "alto": int(st["height"]), "fps": round(num / den) if den else 30}


def mapear_palabras(trans: dict, cortes: list[dict], correcciones: dict[str, str]) -> list[dict]:
    todas = [w for seg in trans.get("segmentos", []) for w in seg.get("words", [])]
    resultado = []
    acc = 0.0
    for c in cortes:
        ini, fin = float(c["inicio"]), float(c["fin"])
        for w in todas:
            ws, we = float(w["start"]), float(w["end"])
            mid = (ws + we) / 2
            if ini <= mid <= fin:
                texto = w["w"]
                for k, v in correcciones.items():
                    texto = re.sub(rf"\b{re.escape(k)}\b", v, texto, flags=re.IGNORECASE)
                t0 = round(acc + max(0.0, ws - ini), 3)
                t1 = round(acc + min(fin - ini, max(we - ini, ws - ini + 0.08)), 3)
                resultado.append({"w": texto, "t": t0, "fin": t1})
        acc += fin - ini
    return resultado


def preparar_video_public(ffmpeg: str, video: Path) -> str:
    dest_dir = PUBLIC / "grabaciones"
    dest_dir.mkdir(parents=True, exist_ok=True)
    nombre_mp4 = video.stem + ".mp4"
    dest = dest_dir / nombre_mp4
    if video.suffix.lower() == ".mp4":
        if not dest.exists() or dest.stat().st_size != video.stat().st_size:
            shutil.copy2(video, dest)
    else:
        subprocess.run(
            [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-i", str(video), "-c:v", "copy", "-c:a", "aac", str(dest)],
            check=True,
        )
    return f"grabaciones/{nombre_mp4}"


def copiar_memes(memes: list[dict]) -> None:
    for m in memes:
        rel = m["archivo"]
        origen = RAIZ / rel
        destino = PUBLIC / rel
        if origen.exists():
            destino.parent.mkdir(parents=True, exist_ok=True)
            if not destino.exists() or destino.stat().st_size != origen.stat().st_size:
                shutil.copy2(origen, destino)


def render(comp_id: str, props_path: Path, salida: Path) -> None:
    VIDEOS_FINALES.mkdir(parents=True, exist_ok=True)
    cmd = [
        "npx.cmd", "remotion", "render", comp_id, str(salida),
        f"--props={props_path}", "--hardware-acceleration=disable", "--log=error",
    ]
    subprocess.run(cmd, cwd=str(REMOTION), check=True)
    print(f"Render listo: {salida}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--formato", choices=["youtube", "short", "ambos"], default="youtube")
    args = ap.parse_args()

    plan_path = Path(args.plan)
    if not plan_path.is_absolute():
        plan_path = (RAIZ / plan_path).resolve()
    plan = json.loads(plan_path.read_text(encoding="utf-8"))

    video = Path(plan["video"])
    if not video.is_absolute():
        video = (RAIZ / video).resolve()
    trans_path = Path(f"{video.with_suffix('')}.transcripcion.json")
    trans = json.loads(trans_path.read_text(encoding="utf-8"))

    ffmpeg = encontrar_bin("ffmpeg")
    ffprobe = encontrar_bin("ffprobe")
    meta = probe_video(ffprobe, video)
    fuente_rel = preparar_video_public(ffmpeg, video)
    copiar_memes(plan.get("memes", []))

    palabras = mapear_palabras(trans, plan["cortes"], plan.get("correcciones", {}))
    edicion = {
        "fuente": fuente_rel,
        "anchoFuente": meta["ancho"],
        "altoFuente": meta["alto"],
        "fps": min(meta["fps"], 30),
        "cortes": plan["cortes"],
        "zooms": plan.get("zooms", []),
        "palabras": palabras,
        "capitulos": plan.get("capitulos", []),
        "memes": plan.get("memes", []),
        "callouts": plan.get("callouts", []),
        "intro": plan.get("intro", True),
        "outro": plan.get("outro", True),
        "encuadreShort": plan.get("encuadreShort", {"x": 0.5, "y": 0.5}),
    }

    ed_dir = REMOTION / "src" / "ediciones"
    ed_dir.mkdir(parents=True, exist_ok=True)
    stem = video.stem

    if args.formato in ("youtube", "ambos"):
        p_yt = ed_dir / f"{stem}_youtube.props.json"
        p_yt.write_text(json.dumps({"edicion": edicion, "vertical": False}, ensure_ascii=False), encoding="utf-8")
        render("Youtube", p_yt, VIDEOS_FINALES / f"{stem}_youtube.mp4")

    if args.formato in ("short", "ambos"):
        p_sh = ed_dir / f"{stem}_short.props.json"
        p_sh.write_text(json.dumps({"edicion": edicion, "vertical": True}, ensure_ascii=False), encoding="utf-8")
        render("Short", p_sh, VIDEOS_FINALES / f"{stem}_short.mp4")


if __name__ == "__main__":
    main()

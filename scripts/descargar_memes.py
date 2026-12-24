"""Descarga un set base de efectos de sonido meme desde Myinstants.

Uso: python scripts/descargar_memes.py
Busca cada termino en myinstants, baja el primer resultado a memes/sfx/<etiqueta>/
y actualiza memes/catalogo.json.
"""
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SFX = RAIZ / "memes" / "sfx"
CATALOGO = RAIZ / "memes" / "catalogo.json"
UA = {"User-Agent": "Mozilla/5.0"}

# etiqueta -> lista de busquedas
SET = {
    "error": ["windows xp error", "bruh", "fail sound effect", "sad trombone", "emotional damage", "oh no no no"],
    "exito": ["anime wow", "lets go", "victory fanfare", "mlg airhorn", "applause", "taco bell bong"],
    "incomodo": ["crickets", "awkward", "curb your enthusiasm", "metal gear alert", "boom"],
    "revelacion": ["vine boom", "dun dun dun", "suspense", "huh cat", "fbi open up"],
    "ironia": ["to be continued", "directed by robert b weide", "nope", "oh my god wow", "spongebob few moments later"],
    "transicion": ["whoosh", "swoosh", "pop", "click", "ding"],
    "hispano": ["se acabo", "que paso", "ah perro", "no manches", "ay no", "chale"],
}


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def buscar(termino: str) -> str | None:
    html = get("https://www.myinstants.com/es/search/?name=" + urllib.parse.quote(termino)).decode("utf-8", "ignore")
    m = re.search(r"play\('(/media/sounds/[^']+\.mp3)'", html)
    return "https://www.myinstants.com" + m.group(1) if m else None


def main() -> None:
    catalogo = json.loads(CATALOGO.read_text(encoding="utf-8")) if CATALOGO.exists() else []
    vistos = {c["archivo"] for c in catalogo}
    for etiqueta, terminos in SET.items():
        carpeta = SFX / etiqueta
        carpeta.mkdir(parents=True, exist_ok=True)
        for t in terminos:
            nombre = re.sub(r"[^a-z0-9]+", "_", t.lower()).strip("_") + ".mp3"
            destino = carpeta / nombre
            rel = destino.relative_to(RAIZ).as_posix()
            try:
                if not destino.exists():
                    url = buscar(t)
                    if not url:
                        print(f"  sin resultado: {t}")
                        continue
                    destino.write_bytes(get(url))
                    time.sleep(0.5)
                if rel not in vistos:
                    catalogo.append({"archivo": rel, "tipo": "sfx", "etiquetas": [etiqueta], "nombre": t})
                    vistos.add(rel)
                print(f"OK {etiqueta}: {t}")
            except Exception as e:  # noqa: BLE001
                print(f"  fallo {t}: {e}")
    CATALOGO.write_text(json.dumps(catalogo, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\nCatalogo: {len(catalogo)} memes")


if __name__ == "__main__":
    main()

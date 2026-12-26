import json
from pathlib import Path

d = json.loads(Path(r"C:\Users\Usuario\.gemini\antigravity\brain\42d9ea8c-14d7-4978-81f2-0a0b5300a719\scratch\v10_edit\v10_raw.transcripcion.json").read_text(encoding="utf-8"))
sils = json.loads(Path(r"C:\Users\Usuario\.gemini\antigravity\brain\42d9ea8c-14d7-4978-81f2-0a0b5300a719\scratch\v10_edit\sils_10_parsed.json").read_text(encoding="utf-8"))

def show(a, b):
    print(f"=== {a} -> {b} ===")
    for s in d["segmentos"]:
        for w in s["words"]:
            if a <= w["start"] <= b or a <= w["end"] <= b:
                print(f"  {w['start']:7.2f}-{w['end']:7.2f} {w['w']}")
    print("  SILS:", [x for x in sils if x[1] >= a and x[0] <= b])

for a, b in [(145, 170), (247, 261), (271, 286), (299, 316), (420, 429), (444, 456)]:
    show(a, b)

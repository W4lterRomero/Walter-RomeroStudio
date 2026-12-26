import json
from pathlib import Path
d = json.loads(Path(r"C:\Users\Usuario\.gemini\antigravity\brain\42d9ea8c-14d7-4978-81f2-0a0b5300a719\scratch\v10_edit\v10_raw.transcripcion.json").read_text(encoding="utf-8"))
sils = json.loads(Path(r"C:\Users\Usuario\.gemini\antigravity\brain\42d9ea8c-14d7-4978-81f2-0a0b5300a719\scratch\v10_edit\sils_10_parsed.json").read_text(encoding="utf-8"))
for s in d["segmentos"]:
    for w in s["words"]:
        if w["start"] <= 30.0:
            print(f"{w['start']:6.2f}-{w['end']:6.2f}  {w['w']}")
print("SILS:", [x for x in sils if x[0] <= 30.0])

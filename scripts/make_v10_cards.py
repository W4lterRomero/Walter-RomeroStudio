import json, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

scratch = Path(r"C:\Users\Usuario\.gemini\antigravity\brain\42d9ea8c-14d7-4978-81f2-0a0b5300a719\scratch\v10_edit")
cards_dir = scratch / "cards"
vfx_dir = scratch / "vfx_real"
cards_dir.mkdir(parents=True, exist_ok=True)

# 1. Parse silencedetect output
sil_txt = (scratch / "v10_silences.txt").read_text(encoding="utf-8", errors="ignore")
sils = []
cur_start = None
for line in sil_txt.splitlines():
    m1 = re.search(r"silence_start:\s*([0-9.]+)", line)
    m2 = re.search(r"silence_end:\s*([0-9.]+)", line)
    if m1:
        cur_start = float(m1.group(1))
    elif m2 and cur_start is not None:
        sils.append([round(cur_start, 3), round(float(m2.group(1)), 3)])
        cur_start = None
(scratch / "sils_10_parsed.json").write_text(json.dumps(sils, indent=1), encoding="utf-8")
print(f"Parsed {len(sils)} silence intervals -> sils_10_parsed.json")

# Fonts (Windows standard Segoe UI / Consolas)
def font(name, size):
    for p in [
        rf"C:\Windows\Fonts\{name}",
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\consola.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
    ]:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

F_H1 = font("segoeuib.ttf", 58)
F_H2 = font("segoeuib.ttf", 38)
F_BODY = font("segoeui.ttf", 32)
F_BOLD = font("segoeuib.ttf", 30)
F_SMALL = font("segoeui.ttf", 24)
F_MONO = font("consola.ttf", 27)
F_MONO_SM = font("consola.ttf", 23)
F_BIG = font("segoeuib.ttf", 86)

BG = (11, 13, 18)        # #0B0D12
PANEL = (19, 23, 32)     # #131720
BORDER = (42, 52, 70)
WHITE = (248, 250, 252)
MUTED = (148, 163, 184)
CYAN = (56, 189, 248)    # #38BDF8
GOLD = (229, 181, 74)    # #E5B54A
RED = (239, 68, 68)
GREEN = (34, 197, 94)

W, H = 1920, 1080

def new_canvas(kicker, title, accent=CYAN):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    # Subtle technical grid
    for x in range(0, W, 96):
        d.line([(x, 0), (x, H)], fill=(18, 22, 30), width=1)
    for y in range(0, H, 96):
        d.line([(0, y), (W, y)], fill=(18, 22, 30), width=1)
    # Top accent bar
    d.rectangle([0, 0, W, 6], fill=accent)
    d.text((96, 62), kicker.upper(), font=F_SMALL, fill=accent)
    d.text((96, 98), title, font=F_H1, fill=WHITE)
    return img, d

def rr(d, box, radius=20, fill=PANEL, outline=BORDER, width=2):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

# --- CARD 1: 5 base weapons ---
img, d = new_canvas("src/client/items/WeaponSettings.ts · origin/main", "Las 5 armas base (antes de romperlas)")
rows = [
    ("Pistola",       "15",  "0.20 s", "60 m/s",  "4.0",  "Semi", CYAN),
    ("P90",           "8",   "0.10 s", "80 m/s",  "2.0",  "Auto", CYAN),
    ("Rifle",         "20",  "0.15 s", "100 m/s", "5.0",  "Auto", CYAN),
    ("Escopeta",      "70",  "1.00 s", "40 m/s",  "10.0", "Semi · caída 2.0", GOLD),
    ("Francotirador", "100", "1.50 s", "150 m/s", "15.0", "Semi · caída 0.1", GREEN),
]
cols = [140, 480, 690, 920, 1180, 1410]
headers = ["ARMA", "DAÑO", "CADENCIA", "VELOCIDAD", "RETROCESO", "MODO / CAÍDA"]
rr(d, [96, 200, W - 96, 940], 22, fill=PANEL, outline=BORDER, width=2)
for cx, h in zip(cols, headers):
    d.text((cx, 240), h, font=F_SMALL, fill=MUTED)
d.line([(120, 290), (W - 120, 290)], fill=BORDER, width=2)
y = 335
for name, dmg, cd, spd, rec, mode, col in rows:
    rr(d, [120, y - 16, W - 120, y + 76], 14, fill=(24, 29, 41), outline=(45, 56, 76), width=1)
    d.rectangle([120, y - 16, 130, y + 76], fill=col)
    d.text((cols[0] + 10, y + 8), name, font=F_H2, fill=WHITE)
    d.text((cols[1], y + 12), dmg, font=F_BOLD, fill=col)
    d.text((cols[2], y + 12), cd, font=F_BODY, fill=WHITE)
    d.text((cols[3], y + 12), spd, font=F_BOLD, fill=WHITE)
    d.text((cols[4], y + 12), rec, font=F_BODY, fill=GOLD if float(rec) >= 10 else WHITE)
    d.text((cols[5], y + 12), mode, font=F_BODY, fill=MUTED)
    y += 112
d.text((120, 965), "Cero armas clonadas · parámetros reales modificables en vivo dentro de Chrome", font=F_SMALL, fill=MUTED)
img.save(cards_dir / "card_5_armas.png")

# --- CARD 2: MuzzleEditor precision ---
img, d = new_canvas("src/client/weapons/Muzzle.ts · MuzzleEditor.ts", "Boca de cañón al milímetro  (step = 0.001)", GOLD)
rr(d, [96, 200, 1180, 930], 22, fill=PANEL, outline=BORDER, width=2)
code_lines = [
    ("const sockets: Record<string, MuzzleOffset> = {", MUTED),
    ('  "Pistol.glb":      { x: 493.64, y: 241.77, z:   -0.78 },', WHITE),
    ('  "P90.glb":         { x:   0.34, y:  -5.09, z: -625.33 },', WHITE),
    ('  "Rifle.glb":       { x:  -0.05, y:  54.35, z: -474.93 },', WHITE),
    ('  "Shotgun.glb":     { x:   0.32, y:  38.26, z: -671.45 },', GOLD),
    ('  "SniperRifle.glb": { x:   3.11, y:  21.15, z: -470.44 },', CYAN),
    ("};", MUTED),
    ("", WHITE),
    ("// Espacio local del modelo GLB:", GREEN),
    ("// Si cambias mano, pose o escala → la boca sigue al cañón.", GREEN),
]
cy = 260
for ln, col in code_lines:
    d.text((138, cy), ln, font=F_MONO, fill=col)
    cy += 58
# Right callout cards
rr(d, [1220, 200, W - 96, 540], 22, fill=PANEL, outline=GOLD, width=2)
d.text((1268, 245), "PRECISIÓN X / Y / Z", font=F_SMALL, fill=GOLD)
d.text((1268, 300), "0.001", font=F_BIG, fill=WHITE)
d.text((1268, 420), "Ajuste directo en vivo", font=F_BODY, fill=MUTED)
d.text((1268, 466), "sin recompilar el mapa", font=F_BODY, fill=MUTED)

rr(d, [1220, 578, W - 96, 930], 22, fill=PANEL, outline=CYAN, width=2)
d.text((1268, 622), "RESORTE FÍSICO EN Z", font=F_SMALL, fill=CYAN)
d.text((1268, 678), "manual / recenter / hybrid", font=F_BOLD, fill=WHITE)
d.text((1268, 745), "SPRING_STIFFNESS = 0.10", font=F_MONO_SM, fill=CYAN)
d.text((1268, 795), "SPRING_DAMPING   = 0.85", font=F_MONO_SM, fill=CYAN)
d.text((1268, 855), "El cañón realmente patea", font=F_SMALL, fill=MUTED)
img.save(cards_dir / "card_muzzle.png")

# --- CARD 3: Bounces + Blast + Rocket Jump ---
img, d = new_canvas("server/shared/shotBlast.ts · GunItem.ts", "Cuando sueltas el freno físico", RED)
tiles = [
    (96, 210, 670, 880, "REBOTES", "0 → 100", "maxBounces por bala", ["0 = muere al chocar", "100 = rebota por suelos,", "rampas y paredes"], CYAN),
    (710, 210, 1284, 880, "DAÑO EN ÁREA", "100 m", "radio · hasta 500 HP", ["impacts: 1 → 20 golpes", "falloff lineal opcional", "selfDamage activable"], RED),
    (1324, 210, W - 96, 880, "ROCKET-JUMP", "+15 UP", "playerImpulseBack: 5", ["Empuje físico real", "conectado al disparo", "Escopeta → cohete"], GOLD),
]
for x1, y1, x2, y2, tag, big, sub, bullets, col in tiles:
    rr(d, [x1, y1, x2, y2], 24, fill=PANEL, outline=col, width=3)
    d.text((x1 + 44, y1 + 48), tag, font=F_SMALL, fill=col)
    d.text((x1 + 44, y1 + 120), big, font=F_BIG, fill=WHITE)
    d.text((x1 + 44, y1 + 245), sub, font=F_BOLD, fill=col)
    d.line([(x1 + 44, y1 + 315), (x2 - 44, y1 + 315)], fill=BORDER, width=2)
    by = y1 + 365
    for b in bullets:
        d.text((x1 + 44, by), "•  " + b, font=F_BODY, fill=WHITE)
        by += 66
d.text((96, 935), "Límites reales del servidor: maxDamagePerHit = 500 · maxProjectileSpeed = 2000 · shotTtlMs = 10 s", font=F_SMALL, fill=MUTED)
img.save(cards_dir / "card_blast_rocket.png")

# --- CARD 4: 8 VFX profiles using REAL extracted PNG sprites from origin/main ---
img, d = new_canvas("src/client/weapons/ShotVfx.ts · atlas reales MIT", "8 perfiles VFX para leer el caos en Chrome", CYAN)
profiles = [
    ("quarks", "#ff993c", "quarks-atlas.png",       "sparks: 7 · smoke: 3 · trail: 0.72"),
    ("burst",  "#ffdb74", "burst-flash.png",        "sparks: 9 · smoke: 1 · size: 0.68"),
    ("plasma", "#36ceff", "ember-streak-sharp.png", "sparks: 4 · length: 1.35 · trail: 1.6"),
    ("solar",  "#ff6123", "flame.png",              "sparks: 6 · smoke: 4 · trail: 0.85"),
    ("arcane", "#bc76ff", "magic-wisp.png",         "sparks: 3 · size: 0.72 · trail: 0.44"),
    ("comet",  "#adffdf", "ember-streak-sharp.png", "length: 1.6 · trail: 2.1"),
    ("pulse",  "#ff3870", "burst-flash.png",        "length: 0.34 · size: 0.44 · trail: 0.18"),
    ("none",   "#94a3b8", None,                     "sin sprite · solo física limpia"),
]
def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

gw, gh = 408, 320
gap_x, gap_y = 32, 32
start_x, start_y = 96, 210
for idx, (name, hx, fname, meta) in enumerate(profiles):
    row, col = divmod(idx, 4)
    x1 = start_x + col * (gw + gap_x)
    y1 = start_y + row * (gh + gap_y)
    rgb = hex_rgb(hx)
    rr(d, [x1, y1, x1 + gw, y1 + gh], 20, fill=PANEL, outline=rgb, width=2)
    # Real texture thumbnail tinted nicely on dark square
    box = (x1 + 24, y1 + 22, x1 + gw - 24, y1 + 205)
    d.rounded_rectangle(box, radius=12, fill=(6, 8, 12))
    if fname and (vfx_dir / fname).exists():
        sp = Image.open(vfx_dir / fname).convert("RGBA")
        # Crop upper-left active region for quarks-atlas (10x10 sheet)
        if fname == "quarks-atlas.png":
            cw, ch = sp.width // 10, sp.height // 10
            sp = sp.crop((cw * 1, ch * 8, cw * 2, ch * 9))
        sp = sp.resize((168, 168), Image.Resampling.LANCZOS)
        # Tint luminance softly toward preset color
        px = sp.load()
        for yy in range(sp.height):
            for xx in range(sp.width):
                r, g, b, a = px[xx, yy]
                lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
                if a > 10 and lum > 0.03:
                    nr = int(min(255, r * 0.45 + rgb[0] * lum * 0.85))
                    ng = int(min(255, g * 0.45 + rgb[1] * lum * 0.85))
                    nb = int(min(255, b * 0.45 + rgb[2] * lum * 0.85))
                    px[xx, yy] = (nr, ng, nb, a)
                else:
                    px[xx, yy] = (0, 0, 0, 0)
        img.paste(sp, (x1 + gw // 2 - 84, y1 + 29), sp)
    else:
        d.text((x1 + 135, y1 + 92), "OFF", font=F_H2, fill=MUTED)
    d.text((x1 + 24, y1 + 220), name.upper(), font=F_H2, fill=rgb)
    d.text((x1 + 24, y1 + 270), meta, font=F_SMALL, fill=MUTED)
d.text((96, 922), "Recursos reales de public/assets/VFX/ (Three.Quarks + WebGPU VFX, licencia MIT) + cinta BallisticRibbon + humo", font=F_SMALL, fill=MUTED)
img.save(cards_dir / "card_8_vfx.png")

# --- CARD 5: Asset size honest comparison ---
img, d = new_canvas("public/assets/ · tamaños reales en git ls-tree", "Lo que todavía pesa una locura en la web", RED)
rr(d, [96, 210, W - 96, 900], 24, fill=PANEL, outline=BORDER, width=2)
bars = [
    ("torreta.glb",   34928680, "33.31 MB  (34,928,680 bytes)", RED),
    ("lakitu.glb",      118616, "115.8 KB  (118,616 bytes)",    GOLD),
    ("Motorbike.glb",    80400, "78.5 KB   (80,400 bytes)",     GREEN),
]
by = 290
max_w = 1320
for label, sz, txt, col in bars:
    d.text((140, by), label, font=F_H2, fill=WHITE)
    d.text((140, by + 54), txt, font=F_MONO_SM, fill=col)
    bw = max(14, int(max_w * (sz / 34928680)))
    d.rounded_rectangle([140, by + 102, 140 + max_w, by + 148], radius=12, fill=(24, 30, 42))
    d.rounded_rectangle([140, by + 102, 140 + bw, by + 148], radius=12, fill=col)
    by += 195
d.text((140, 825), "torreta.glb pesa 434× más que Motorbike.glb · Además: 0 armas melee y 0 granadas nativas todavía", font=F_BOLD, fill=GOLD)
img.save(cards_dir / "card_torreta_size.png")

# --- CARD 6: CombatTracker.ts verbatim ("minimal secure") ---
img, d = new_canvas("server/game/CombatTracker.ts · origin/main (líneas 11–20)", 'Mi favorita: seguridad "minimal secure"', GOLD)
rr(d, [96, 205, W - 96, 860], 24, fill=(14, 17, 24), outline=GOLD, width=2)
# Fake window dots (clean dev aesthetic)
for i, c in enumerate([(239,68,68), (234,179,8), (34,197,94)]):
    d.ellipse([136 + i * 30, 232, 152 + i * 30, 248], fill=c)
d.text((240, 226), "server/game/CombatTracker.ts", font=F_MONO_SM, fill=MUTED)
d.line([(96, 272), (W - 96, 272)], fill=BORDER, width=1)

lines = [
    ("11  /**", MUTED, False),
    ("12   * CombatTracker — server-side memory of shots, hits and life state.", MUTED, False),
    ("13   *", MUTED, False),
    ('14   * Scope ("minimal secure"): victims still decide their own health locally,', GOLD, True),
    ("15   * but every fact that ends up on a death screen is checked here:", WHITE, False),
    ("16   *  - a kill can only be credited to a player who really fired that projectile", WHITE, False),
    ("17   *    (server-issued id, unexpired, not the victim's own shot);", WHITE, False),
    ("18   *  - per-hit damage is clamped, shots are rate limited;", WHITE, False),
    ("19   *  - alive/dead state is tracked by the server, not by client-reported flags.", WHITE, False),
    ("20   */", MUTED, False),
]
cy = 310
for txt, col, hi in lines:
    if hi:
        d.rounded_rectangle([118, cy - 10, W - 118, cy + 44], radius=10, fill=(68, 48, 12), outline=GOLD, width=2)
    d.text((138, cy), txt, font=F_MONO, fill=col)
    cy += 52
d.text((120, 898), 'Traducción honesta: un amigo tramposo podría mirar 500 de daño y decidir que hoy no se muere.', font=F_H2, fill=WHITE)
img.save(cards_dir / "card_combat_tracker.png")

print("ALL 6 REAL CODE/ASSET CARDS GENERATED in", cards_dir)

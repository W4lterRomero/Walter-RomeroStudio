#!/usr/bin/env python3
"""
Walter Romero Studio — Generador Portable de Tarjetas Técnicas 1920x1080 (Veritasium / Fireship)

Genera las 6 tarjetas PNG de V10 o V11 en <out_dir>/edicion/cards/ usando fuentes del sistema
(Linux / macOS / Windows) y sprites reales MIT de $VIPER_REPO/public/assets/VFX/ si existen.

Uso:
  python3 scripts/linux/make_cards.py --video v10 --dir "$HOME/VIDEOSVIPERIO/10_Armas_Que_No_Deberian_Existir"
  python3 scripts/linux/make_cards.py --video v11 --dir "$HOME/VIDEOSVIPERIO/11_Moto_432kmh_Gravedad_y_Tron"
"""
import argparse
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
BG = (11, 13, 18)
PANEL = (19, 23, 32)
BORDER = (42, 52, 70)
WHITE = (248, 250, 252)
MUTED = (148, 163, 184)
CYAN = (56, 189, 248)
GOLD = (229, 181, 74)
RED = (239, 68, 68)
GREEN = (34, 197, 94)
PURPLE = (168, 85, 247)


def find_font(kind: str, size: int):
    paths = {
        "bold": [
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/usr/share/fonts/liberation-sans/LiberationSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            r"C:\Windows\Fonts\segoeuib.ttf",
            r"C:\Windows\Fonts\arialbd.ttf",
        ],
        "regular": [
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/usr/share/fonts/liberation-sans/LiberationSans-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
            r"C:\Windows\Fonts\segoeui.ttf",
            r"C:\Windows\Fonts\arial.ttf",
        ],
        "mono": [
            "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
            "/usr/share/fonts/liberation-mono/LiberationMono-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
            "/usr/share/fonts/dejavu-sans-mono-fonts/DejaVuSansMono.ttf",
            "/System/Library/Fonts/Menlo.ttc",
            r"C:\Windows\Fonts\consola.ttf",
        ],
    }
    for p in paths.get(kind, []):
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                continue
    return ImageFont.load_default()


F_H1 = find_font("bold", 56)
F_H2 = find_font("bold", 36)
F_BODY = find_font("regular", 30)
F_BOLD = find_font("bold", 30)
F_SMALL = find_font("regular", 23)
F_MONO = find_font("mono", 25)
F_MONO_SM = find_font("mono", 22)
F_BIG = find_font("bold", 84)


def new_canvas(kicker: str, title: str, accent=CYAN):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 96):
        d.line([(x, 0), (x, H)], fill=(18, 22, 30), width=1)
    for y in range(0, H, 96):
        d.line([(0, y), (W, y)], fill=(18, 22, 30), width=1)
    d.rectangle([0, 0, W, 6], fill=accent)
    d.text((96, 58), kicker.upper(), font=F_SMALL, fill=accent)
    d.text((96, 94), title, font=F_H1, fill=WHITE)
    return img, d


def rr(d, box, radius=20, fill=PANEL, outline=BORDER, width=2):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def hex_rgb(h: str):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def generate_v10(cards_dir: Path, viper_repo: Path):
    vfx_dir = viper_repo / "public" / "assets" / "VFX"

    # 1. 5 armas base
    img, d = new_canvas("src/client/items/WeaponSettings.ts · origin/main", "Las 5 armas base (antes de romperlas)")
    rows = [
        ("Pistola", "15", "0.20 s", "60 m/s", "4.0", "Semi", CYAN),
        ("P90", "8", "0.10 s", "80 m/s", "2.0", "Auto", CYAN),
        ("Rifle", "20", "0.15 s", "100 m/s", "5.0", "Auto", CYAN),
        ("Escopeta", "70", "1.00 s", "40 m/s", "10.0", "Semi · caída 2.0", GOLD),
        ("Francotirador", "100", "1.50 s", "150 m/s", "15.0", "Semi · caída 0.1", GREEN),
    ]
    cols = [140, 480, 690, 920, 1180, 1410]
    headers = ["ARMA", "DAÑO", "CADENCIA", "VELOCIDAD", "RETROCESO", "MODO / CAÍDA"]
    rr(d, [96, 200, W - 96, 940], 22)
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

    # 2. MuzzleEditor
    img, d = new_canvas("src/client/weapons/Muzzle.ts · MuzzleEditor.ts", "Boca de cañón al milímetro (step = 0.001)", GOLD)
    rr(d, [96, 200, 1180, 930], 22)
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
        ("// Si cambias mano, pose o escala -> la boca sigue al cañón.", GREEN),
    ]
    cy = 260
    for ln, col in code_lines:
        d.text((134, cy), ln, font=F_MONO, fill=col)
        cy += 58
    rr(d, [1220, 200, W - 96, 540], 22, outline=GOLD)
    d.text((1268, 245), "PRECISIÓN X / Y / Z", font=F_SMALL, fill=GOLD)
    d.text((1268, 300), "0.001", font=F_BIG, fill=WHITE)
    d.text((1268, 420), "Ajuste directo en vivo", font=F_BODY, fill=MUTED)
    d.text((1268, 466), "sin recompilar el mapa", font=F_BODY, fill=MUTED)
    rr(d, [1220, 578, W - 96, 930], 22, outline=CYAN)
    d.text((1268, 622), "RESORTE FÍSICO EN Z", font=F_SMALL, fill=CYAN)
    d.text((1268, 678), "manual / recenter / hybrid", font=F_BOLD, fill=WHITE)
    d.text((1268, 745), "SPRING_STIFFNESS = 0.10", font=F_MONO_SM, fill=CYAN)
    d.text((1268, 795), "SPRING_DAMPING   = 0.85", font=F_MONO_SM, fill=CYAN)
    d.text((1268, 855), "El cañón realmente patea", font=F_SMALL, fill=MUTED)
    img.save(cards_dir / "card_muzzle.png")

    # 3. Blast & Rocket Jump
    img, d = new_canvas("server/shared/shotBlast.ts · GunItem.ts", "Cuando sueltas el freno físico", RED)
    tiles = [
        (96, 210, 670, 880, "REBOTES", "0 → 100", "maxBounces por bala", ["0 = muere al chocar", "100 = rebota por suelos,", "rampas y paredes"], CYAN),
        (710, 210, 1284, 880, "DAÑO EN ÁREA", "100 m", "radio · hasta 500 HP", ["impacts: 1 → 20 golpes", "falloff lineal opcional", "selfDamage activable"], RED),
        (1324, 210, W - 96, 880, "ROCKET-JUMP", "+15 UP", "playerImpulseBack: 5", ["Empuje físico real", "conectado al disparo", "Escopeta → cohete"], GOLD),
    ]
    for x1, y1, x2, y2, tag, big, sub, bullets, col in tiles:
        rr(d, [x1, y1, x2, y2], 24, outline=col, width=3)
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

    # 4. 8 VFX profiles
    img, d = new_canvas("src/client/weapons/ShotVfx.ts · atlas reales MIT", "8 perfiles VFX para leer el caos en Chrome", CYAN)
    profiles = [
        ("quarks", "#ff993c", "quarks-atlas.png", "sparks: 7 · smoke: 3 · trail: 0.72"),
        ("burst", "#ffdb74", "burst-flash.png", "sparks: 9 · smoke: 1 · size: 0.68"),
        ("plasma", "#36ceff", "ember-streak-sharp.png", "sparks: 4 · length: 1.35 · trail: 1.6"),
        ("solar", "#ff6123", "flame.png", "sparks: 6 · smoke: 4 · trail: 0.85"),
        ("arcane", "#bc76ff", "magic-wisp.png", "sparks: 3 · size: 0.72 · trail: 0.44"),
        ("comet", "#adffdf", "ember-streak-sharp.png", "length: 1.6 · trail: 2.1"),
        ("pulse", "#ff3870", "burst-flash.png", "length: 0.34 · size: 0.44 · trail: 0.18"),
        ("none", "#94a3b8", None, "sin sprite · solo física limpia"),
    ]
    gw, gh, gap_x, gap_y, start_x, start_y = 408, 320, 32, 32, 96, 210
    for idx, (name, hx, fname, meta) in enumerate(profiles):
        row, col = divmod(idx, 4)
        x1 = start_x + col * (gw + gap_x)
        y1 = start_y + row * (gh + gap_y)
        rgb = hex_rgb(hx)
        rr(d, [x1, y1, x1 + gw, y1 + gh], 20, outline=rgb, width=2)
        d.rounded_rectangle((x1 + 24, y1 + 22, x1 + gw - 24, y1 + 205), radius=12, fill=(6, 8, 12))
        if fname and (vfx_dir / fname).exists():
            sp = Image.open(vfx_dir / fname).convert("RGBA")
            if fname == "quarks-atlas.png":
                cw, ch = sp.width // 10, sp.height // 10
                sp = sp.crop((cw * 1, ch * 8, cw * 2, ch * 9))
            sp = sp.resize((164, 164), Image.Resampling.LANCZOS)
            px = sp.load()
            for yy in range(sp.height):
                for xx in range(sp.width):
                    r, g, b, a = px[xx, yy]
                    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
                    if a > 10 and lum > 0.03:
                        px[xx, yy] = (
                            int(min(255, r * 0.45 + rgb[0] * lum * 0.85)),
                            int(min(255, g * 0.45 + rgb[1] * lum * 0.85)),
                            int(min(255, b * 0.45 + rgb[2] * lum * 0.85)),
                            a,
                        )
                    else:
                        px[xx, yy] = (0, 0, 0, 0)
            img.paste(sp, (x1 + gw // 2 - 82, y1 + 31), sp)
        elif fname:
            cx, cy_c = x1 + gw // 2, y1 + 114
            for rad, alpha in [(54, 60), (36, 130), (18, 255)]:
                d.ellipse([cx - rad, cy_c - rad, cx + rad, cy_c + rad], outline=rgb, width=4 if rad < 40 else 2)
        else:
            d.text((x1 + 150, y1 + 92), "OFF", font=F_H2, fill=MUTED)
        d.text((x1 + 24, y1 + 220), name.upper(), font=F_H2, fill=rgb)
        d.text((x1 + 24, y1 + 270), meta, font=F_SMALL, fill=MUTED)
    d.text((96, 922), "Recursos reales de public/assets/VFX/ (Three.Quarks + WebGPU VFX, licencia MIT) + cinta BallisticRibbon", font=F_SMALL, fill=MUTED)
    img.save(cards_dir / "card_8_vfx.png")

    # 5. Asset size comparison
    img, d = new_canvas("public/assets/ · tamaños reales en git ls-tree", "Lo que todavía pesa una locura en la web", RED)
    rr(d, [96, 210, W - 96, 900], 24)
    bars = [
        ("torreta.glb", 34928680, "33.31 MB  (34,928,680 bytes)", RED),
        ("lakitu.glb", 118616, "115.8 KB  (118,616 bytes)", GOLD),
        ("Motorbike.glb", 80400, "78.5 KB   (80,400 bytes)", GREEN),
    ]
    by, max_w = 290, 1320
    for label, sz, txt, col in bars:
        d.text((140, by), label, font=F_H2, fill=WHITE)
        d.text((140, by + 54), txt, font=F_MONO_SM, fill=col)
        bw = max(14, int(max_w * (sz / 34928680)))
        d.rounded_rectangle([140, by + 102, 140 + max_w, by + 148], radius=12, fill=(24, 30, 42))
        d.rounded_rectangle([140, by + 102, 140 + bw, by + 148], radius=12, fill=col)
        by += 195
    d.text((140, 825), "torreta.glb pesa 434× más que Motorbike.glb · Además: 0 armas melee y 0 granadas nativas todavía", font=F_BOLD, fill=GOLD)
    img.save(cards_dir / "card_torreta_size.png")

    # 6. CombatTracker.ts
    img, d = new_canvas("server/game/CombatTracker.ts · origin/main (líneas 11–20)", 'Mi favorita: seguridad "minimal secure"', GOLD)
    rr(d, [96, 205, W - 96, 860], 24, fill=(14, 17, 24), outline=GOLD)
    for i, c in enumerate([(239, 68, 68), (234, 179, 8), (34, 197, 94)]):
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


def generate_v11(cards_dir: Path):
    # 1. Velocidad 79 -> 432 km/h
    img, d = new_canvas("src/client/vehicles/MotorbikeController.ts · origin/main", "De 79 km/h a 432 km/h dentro de Chrome", CYAN)
    rr(d, [96, 210, 920, 880], 24, outline=BORDER, width=2)
    d.text((144, 255), "VELOCIDAD BASE", font=F_SMALL, fill=MUTED)
    d.text((144, 325), "79 km/h", font=F_BIG, fill=WHITE)
    d.text((144, 450), "22 m/s · conducción cómoda", font=F_BOLD, fill=MUTED)
    d.line([(144, 520), (870, 520)], fill=BORDER, width=2)
    for i, ln in enumerate(["•  Giro suave en ciudad y rotondas", "•  Derrape controlable con freno", "•  Ideal para explorar sin salirte"]):
        d.text((144, 565 + i * 74), ln, font=F_BODY, fill=WHITE)

    rr(d, [1000, 210, W - 96, 880], 24, outline=CYAN, width=3)
    d.text((1048, 255), "VELOCIDAD MÁXIMA REAL", font=F_SMALL, fill=CYAN)
    d.text((1048, 325), "432 km/h", font=F_BIG, fill=CYAN)
    d.text((1048, 450), "120 m/s + impulso jetpack", font=F_BOLD, fill=GOLD)
    d.line([(1048, 520), (W - 144, 520)], fill=BORDER, width=2)
    for i, ln in enumerate(["•  FOV dinámico + speed lines reales", "•  Adherencia a bucles verticales", "•  100% en navegador sin descargas"]):
        d.text((1048, 565 + i * 74), ln, font=F_BODY, fill=WHITE)
    d.text((96, 932), "Multiplicador editable por vehículo: de paseo urbano a cohete sobre ruedas en el mismo mapa", font=F_SMALL, fill=MUTED)
    img.save(cards_dir / "card_1_velocidad.png")

    # 2. Loops y peraltes 90°
    img, d = new_canvas("src/client/roads/RoadSystem.ts · GravitySystem.ts", "Loops verticales de 40 m y peraltes hasta 90°", GOLD)
    cards_data = [
        (96, 210, 670, 870, "LOOP VERTICAL", "40 m", "diámetro continuo", ["Pista girada 360°", "Sin costura física", "Fuerza centrífuga real"], CYAN),
        (710, 210, 1284, 870, "PERALTE LATERAL", "0 → 90°", "inclinación por nodo", ["Entrada y salida suave", "Curvas en pared vertical", "Alineación automática"], GOLD),
        (1324, 210, W - 96, 870, "GRAVEDAD", "6 EJES", "local por superficie", ["Suelo, muro y techo", "Rotación suave de cámara", "Sin cortes de gravedad"], GREEN),
    ]
    for x1, y1, x2, y2, tag, big, sub, bullets, col in cards_data:
        rr(d, [x1, y1, x2, y2], 24, outline=col, width=3)
        d.text((x1 + 42, y1 + 48), tag, font=F_SMALL, fill=col)
        d.text((x1 + 42, y1 + 120), big, font=F_BIG, fill=WHITE)
        d.text((x1 + 42, y1 + 245), sub, font=F_BOLD, fill=col)
        d.line([(x1 + 42, y1 + 315), (x2 - 42, y1 + 315)], fill=BORDER, width=2)
        for i, b in enumerate(bullets):
            d.text((x1 + 42, y1 + 365 + i * 68), "•  " + b, font=F_BODY, fill=WHITE)
    d.text((96, 926), "Incluye viaductos bent con doble pilar, túneles abovedados, rotondas e intersecciones reales", font=F_SMALL, fill=MUTED)
    img.save(cards_dir / "card_2_loops_peraltes.png")

    # 3. Sistema de trucos y combo x5
    img, d = new_canvas("src/client/vehicles/MotorbikeStunts.ts · HUD en vivo", "Trucos aéreos y multiplicador hasta ×5", PURPLE)
    rr(d, [96, 205, W - 96, 875], 24, outline=PURPLE, width=2)
    stunts = [
        ("FRONTFLIP / BACKFLIP", "+250 pts", "Rotación completa sobre eje X en el aire", CYAN),
        ("BARREL ROLL", "+200 pts", "Giro lateral 360° sincronizado con aterrizaje", GOLD),
        ("SPIN 360°", "+150 pts", "Rotación horizontal encadenable en saltos largos", GREEN),
        ("BONUS POR COMBO", "+150 pts", "Cada truco encadenado sube el multiplicador hasta ×5", PURPLE),
    ]
    y = 250
    for name, pts, desc, col in stunts:
        rr(d, [132, y, W - 132, y + 124], 16, fill=(24, 29, 41), outline=col, width=2)
        d.rectangle([132, y, 146, y + 124], fill=col)
        d.text((178, y + 20), name, font=F_H2, fill=WHITE)
        d.text((178, y + 72), desc, font=F_BODY, fill=MUTED)
        d.text((W - 430, y + 36), pts, font=F_H1, fill=col)
        y += 148
    d.text((96, 920), "Si caes de cabeza pierdes la cadena; si aterrizas recto, cobras el combo completo", font=F_SMALL, fill=MUTED)
    img.save(cards_dir / "card_3_trucos.png")

    # 4. Muro Tron + 2 asientos
    img, d = new_canvas("src/client/vehicles/TronTrail.ts · asientos sincronizados", "Muro de luz letal + piloto y pasajero en la misma moto", CYAN)
    rr(d, [96, 210, 930, 880], 24, outline=CYAN, width=3)
    d.text((140, 255), "MURO TRON LETAL", font=F_SMALL, fill=CYAN)
    d.text((140, 315), "instantKill: true", font=F_H1, fill=WHITE)
    d.line([(140, 415), (885, 415)], fill=BORDER, width=2)
    for i, (k, v) in enumerate([
        ("Altura de muro:", "0.3 m → 6.0 m"),
        ("Duración activa:", "1 s → 30 s"),
        ("Colisión:", "borra a quien cruce tu estela"),
        ("Sincronización:", "visible para toda la sala en tiempo real"),
    ]):
        d.text((140, 460 + i * 92), k, font=F_BOLD, fill=CYAN)
        d.text((430, 460 + i * 92), v, font=F_BODY, fill=WHITE)

    rr(d, [990, 210, W - 96, 880], 24, outline=GOLD, width=3)
    d.text((1034, 255), "MULTIJUGADOR EN VEHÍCULO", font=F_SMALL, fill=GOLD)
    d.text((1034, 315), "2 ASIENTOS REALES", font=F_H1, fill=WHITE)
    d.line([(1034, 415), (W - 140, 415)], fill=BORDER, width=2)
    for i, ln in enumerate([
        "•  Asiento 1: piloto controla aceleración,",
        "   derrape, jetpack y muro Tron.",
        "•  Asiento 2: pasajero con cámara libre",
        "   para vigilar perseguidores atrás.",
        "•  Se suben y bajan en vivo sin recargar.",
    ]):
        d.text((1034, 460 + i * 74), ln, font=F_BODY, fill=WHITE)
    img.save(cards_dir / "card_4_tron_asientos.png")

    # 5. Rescate aéreo Lakitu 118 KB
    img, d = new_canvas("public/assets/lakitu.glb · RoadRecoverySystem.ts", "Rescate aéreo estilo Mario Kart en 118 KB", GOLD)
    rr(d, [96, 210, W - 96, 880], 24, outline=GOLD, width=2)
    d.text((150, 265), "PESO REAL DEL MODELO", font=F_SMALL, fill=GOLD)
    d.text((150, 325), "118 KB", font=F_BIG, fill=WHITE)
    d.text((540, 355), "(118,616 bytes · lakitu.glb)", font=F_MONO, fill=MUTED)
    d.line([(150, 465), (W - 150, 465)], fill=BORDER, width=2)
    steps = [
        ("1. DETECCIÓN", "Si sales de la pista o caes al vacío,\nel sistema ubica el tramo válido más cercano.", CYAN),
        ("2. RESCATE VISUAL", "Entra la grúa/Lakitu, te levanta\ny te recoloca alineado con la carretera.", GOLD),
        ("3. REANUDACIÓN", "Cero pantallas de carga: sigues\ncorriendo en menos de 2 segundos.", GREEN),
    ]
    sx = 150
    for title_s, body_s, col in steps:
        rr(d, [sx, 515, sx + 510, 815], 18, fill=(24, 29, 41), outline=col, width=2)
        d.text((sx + 28, 548), title_s, font=F_H2, fill=col)
        d.text((sx + 28, 622), body_s, font=F_BODY, fill=WHITE)
        sx += 548
    img.save(cards_dir / "card_5_rescate_118kb.png")

    # 6. La deuda honesta: 1 solo vehículo
    img, d = new_canvas("Auditoría real de origin/main · sin maquillar", "La única deuda hoy: solo 1 vehículo jugable", RED)
    rr(d, [96, 210, W - 96, 870], 24, outline=RED, width=3)
    d.text((150, 265), "VEHÍCULOS ACTIVOS EN PRODUCCIÓN", font=F_SMALL, fill=RED)
    d.text((150, 330), "1 / 1", font=F_BIG, fill=WHITE)
    d.text((430, 355), "Motorbike.glb (78.5 KB)", font=F_H1, fill=GOLD)
    d.line([(150, 470), (W - 150, 470)], fill=BORDER, width=2)
    for i, (txt, col) in enumerate([
        ("✓  Física de moto, loop, peraltes 90°, trucos ×5, muro Tron y rescate Lakitu ya funcionan hoy.", GREEN),
        ("✗  Todavía no hay autos, karts, helicópteros ni barcos nativos en origin/main.", RED),
        ("→  Pero la arquitectura del vehículo y las carreteras ya deja la puerta abierta para añadirlos.", CYAN),
    ]):
        d.text((150, 520 + i * 95), txt, font=F_H2 if i == 1 else F_BODY, fill=col)
    img.save(cards_dir / "card_6_un_vehiculo.png")


def main():
    ap = argparse.ArgumentParser(description="Generador portable de tarjetas técnicas 1920x1080 (V10 / V11)")
    ap.add_argument("--video", choices=["v10", "v11"], required=True)
    ap.add_argument("--dir", required=True, help="Carpeta del proyecto de video")
    ap.add_argument("--viper-repo", default=os.environ.get("VIPER_REPO", str(Path.home() / "ViperIO" / "THREE-game")))
    args = ap.parse_args()

    cards_dir = Path(args.dir).resolve() / "edicion" / "cards"
    cards_dir.mkdir(parents=True, exist_ok=True)
    if args.video == "v10":
        generate_v10(cards_dir, Path(args.viper_repo))
    else:
        generate_v11(cards_dir)
    print(f"[{args.video.upper()}] 6 tarjetas técnicas 1920x1080 generadas en {cards_dir}")


if __name__ == "__main__":
    main()

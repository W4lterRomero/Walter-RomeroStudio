from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import numpy as np

RAW = Path(r"C:\Users\Usuario\.gemini\antigravity\brain\42d9ea8c-14d7-4978-81f2-0a0b5300a719\scratch\v10_edit\thumb_raw")
OUT = Path(r"C:\Users\Usuario\Desktop\YT-VIPER-IO\10_Armas_Que_No_Deberian_Existir")
PREVIEW_DIR = Path(r"C:\Users\Usuario\.gemini\antigravity\brain\42d9ea8c-14d7-4978-81f2-0a0b5300a719\scratch\v10_edit")

W, H = 1280, 720
DARK = (11, 13, 18)        # #0B0D12
WHITE = (248, 250, 252)    # #F8FAFC
CYAN = (56, 189, 248)      # #38BDF8
GOLD = (229, 181, 74)      # #E5B54A
RED = (239, 68, 68)        # #EF4444
BLACK = (0, 0, 0)

FONT_IMPACT = r"C:\Windows\Fonts\impact.ttf"
FONT_SEGOE_B = r"C:\Windows\Fonts\segoeuib.ttf"

def fnt(path, size):
    return ImageFont.truetype(path, size)

def draw_outlined_text(draw, pos, text, font, fill, stroke_fill=BLACK, stroke_w=10, shadow=(6, 8), shadow_alpha=215, anchor="la"):
    x, y = pos
    sx, sy = shadow
    if sx or sy:
        draw.text((x + sx, y + sy), text, font=font, fill=(11, 13, 18, shadow_alpha),
                  stroke_width=stroke_w + 2, stroke_fill=(11, 13, 18, shadow_alpha), anchor=anchor)
    draw.text((x, y), text, font=font, fill=fill,
              stroke_width=stroke_w, stroke_fill=stroke_fill, anchor=anchor)

def apply_edge_gradient(img_rgba, side="left", width_frac=0.58, max_alpha=215, color=DARK):
    w, h = img_rgba.size
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    arr[..., 0], arr[..., 1], arr[..., 2] = color
    if side == "left":
        xs = np.linspace(0, 1, w)
        a = np.clip((width_frac - xs) / width_frac, 0, 1) ** 1.55
        arr[..., 3] = (a * max_alpha).astype(np.uint8)[None, :]
    elif side == "vignette":
        xs = (np.linspace(-1, 1, w))[None, :]
        ys = (np.linspace(-1, 1, h))[:, None]
        d = np.sqrt((xs * 0.92) ** 2 + (ys * 1.05) ** 2)
        a = np.clip((d - 0.52) / 0.85, 0, 1) ** 1.4
        arr[..., 3] = (a * max_alpha).astype(np.uint8)
    return Image.alpha_composite(img_rgba, Image.fromarray(arr, mode="RGBA"))

def grade(img, contrast=1.18, color=1.25, brightness=1.02, sharpness=1.25):
    img = ImageEnhance.Contrast(img).enhance(contrast)
    img = ImageEnhance.Color(img).enhance(color)
    img = ImageEnhance.Brightness(img).enhance(brightness)
    img = ImageEnhance.Sharpness(img).enhance(sharpness)
    return img

# ==========================================================
# REGENERATE ONLY THUMBNAIL B: 10_miniatura_B_mira_x16.jpg
# Source: 9.41.09 @ 100.0s (CLEAN dark painterly sky, ZERO mosaic blocks,
#         HUGE glowing red enemy silhouette inside green x16 reticle, -80 hit!)
# ==========================================================
src_b = Image.open(RAW / "f_100p0.png").convert("RGB")
# Crop cleanly below macOS bar (y=160) and above hotbar / SHIFT+SCROLL (y=1700)
# Red player sits around x=1490..1620 (center ~1560). Place player around x=62% of output frame:
# crop width=2400, height=1350 (exact 16:9 zoom for massive silhouette impact!)
# player target in crop = 0.62 * 2400 = 1488 -> b_x0 = 1560 - 1488 = 72
b_w, b_h = 2400, 1350
b_x0, b_y0 = 72, 290  # covers y=290..1640 (100% clean, zero macOS bar, zero hotbar, zero zoom hint!)
b_img = src_b.crop((b_x0, b_y0, b_x0 + b_w, b_y0 + b_h)).resize((W, H), Image.Resampling.LANCZOS)

# Enhance glowing red silhouette subtly + crisp matte dark background contrast
arr = np.array(b_img, dtype=np.float32)
red_mask = np.clip((arr[..., 0] - np.maximum(arr[..., 1], arr[..., 2])) / 55.0, 0, 1)
arr[..., 0] = np.clip(arr[..., 0] + red_mask * 45, 0, 255)
arr[..., 1] = np.clip(arr[..., 1] - red_mask * 12, 0, 255)
arr[..., 2] = np.clip(arr[..., 2] - red_mask * 12, 0, 255)
b_img = Image.fromarray(arr.astype(np.uint8))
b_img = grade(b_img, contrast=1.24, color=1.28, brightness=1.06, sharpness=1.30)

b_rgba = b_img.convert("RGBA")
b_rgba = apply_edge_gradient(b_rgba, side="left", width_frac=0.52, max_alpha=185)
b_rgba = apply_edge_gradient(b_rgba, side="vignette", max_alpha=130)

txt_b = Image.new("RGBA", (W, H), (0, 0, 0, 0))
db = ImageDraw.Draw(txt_b)
f_mira = fnt(FONT_IMPACT, 148)
f_x16 = fnt(FONT_IMPACT, 224)
draw_outlined_text(db, (60, 108), "MIRA", f_mira, fill=WHITE, stroke_fill=BLACK, stroke_w=11, shadow=(7, 9))
draw_outlined_text(db, (58, 252), "x16", f_x16, fill=CYAN, stroke_fill=BLACK, stroke_w=12, shadow=(8, 10))

pill_box = [62, 514, 344, 594]
db.rounded_rectangle([pill_box[0]+4, pill_box[1]+6, pill_box[2]+4, pill_box[3]+6], radius=40, fill=(0, 0, 0, 215))
db.rounded_rectangle(pill_box, radius=40, fill=(*RED, 255), outline=(*BLACK, 255), width=5)
db.text(((pill_box[0]+pill_box[2])//2, (pill_box[1]+pill_box[3])//2 - 2), "DAÑO -80", font=fnt(FONT_IMPACT, 48), fill=WHITE, anchor="mm")

thumb_b = Image.alpha_composite(b_rgba, txt_b).convert("RGB")
path_b = OUT / "10_miniatura_B_mira_x16.jpg"
thumb_b.save(path_b, quality=94, optimize=True)
print("Regenerated", path_b, thumb_b.size, path_b.stat().st_size, "bytes")

# Rebuild preview sheet keeping existing A and C untouched
thumb_a = Image.open(OUT / "10_miniatura_A_100_rebotes.jpg").convert("RGB")
thumb_c = Image.open(OUT / "10_miniatura_C_split_vs.jpg").convert("RGB")

pw, ph = 2000, 960
sheet = Image.new("RGB", (pw, ph), DARK)
ds = ImageDraw.Draw(sheet)
ds.text((36, 20), "VIDEO 10 — MINIATURAS A / B / C (100% CAPTURAS REALES VIPER.IO 3K)", font=fnt(FONT_SEGOE_B, 34), fill=WHITE)
ds.text((36, 62), "Paleta #0B0D12 · #F8FAFC · #38BDF8 · #E5B54A · #EF4444  |  Sin arte IA · Recorte limpio sin artefactos ni hotbar", font=fnt(FONT_SEGOE_B, 20), fill=(148, 163, 184))

items = [
    ("A · 100 REBOTES  (9.41.09 @ 52.5s)", thumb_a),
    ("B · MIRA x16  (9.41.09 @ 100.0s · LIMPIA)", thumb_b),
    ("C · ¿NORMAL? / ROTA  (92.0s vs 114.0s)", thumb_c),
]

col_w = 620
gap = 34
start_x = 36
for i, (label, im) in enumerate(items):
    x = start_x + i * (col_w + gap)
    y = 118
    big = im.resize((col_w, int(col_w * 9 / 16)), Image.Resampling.LANCZOS)
    sheet.paste(big, (x, y))
    ds.rectangle([x, y, x + col_w, y + big.height], outline=(56, 189, 248), width=2)
    ds.text((x, y + big.height + 12), label, font=fnt(FONT_SEGOE_B, 22), fill=GOLD)

    my = y + big.height + 64
    mob = im.resize((280, 158), Image.Resampling.LANCZOS)
    sheet.paste(mob, (x, my))
    ds.rectangle([x, my, x + 280, my + 158], outline=(71, 85, 105), width=2)
    ds.text((x, my + 166), "Vista móvil (280×158)", font=fnt(FONT_SEGOE_B, 17), fill=(148, 163, 184))

    ty = my + 206
    tiny = im.resize((168, 94), Image.Resampling.LANCZOS)
    sheet.paste(tiny, (x, ty))
    ds.rectangle([x, ty, x + 168, ty + 94], outline=(71, 85, 105), width=1)
    ds.text((x + 180, ty + 28), "Feed YT\n(168×94)", font=fnt(FONT_SEGOE_B, 16), fill=(148, 163, 184))

preview_path = PREVIEW_DIR / "v10_thumbs_preview.jpg"
sheet.save(preview_path, quality=92, optimize=True)
print("Updated", preview_path, sheet.size, preview_path.stat().st_size, "bytes")

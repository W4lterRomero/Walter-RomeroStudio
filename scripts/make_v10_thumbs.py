from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import numpy as np

RAW = Path(r"C:\Users\Usuario\.gemini\antigravity\brain\42d9ea8c-14d7-4978-81f2-0a0b5300a719\scratch\v10_edit\thumb_raw")
OUT = Path(r"C:\Users\Usuario\Desktop\YT-VIPER-IO\10_Armas_Que_No_Deberian_Existir")
PREVIEW_DIR = Path(r"C:\Users\Usuario\.gemini\antigravity\brain\42d9ea8c-14d7-4978-81f2-0a0b5300a719\scratch\v10_edit")
OUT.mkdir(parents=True, exist_ok=True)
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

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
    elif side == "topleft":
        xs = np.linspace(0, 1, w)[None, :]
        ys = np.linspace(0, 1, h)[:, None]
        d = np.sqrt((xs / 0.62) ** 2 + (ys / 0.68) ** 2)
        a = np.clip(1.0 - d, 0, 1) ** 1.35
        arr[..., 3] = (a * max_alpha).astype(np.uint8)
    elif side == "vignette":
        xs = (np.linspace(-1, 1, w))[None, :]
        ys = (np.linspace(-1, 1, h))[:, None]
        d = np.sqrt((xs * 0.92) ** 2 + (ys * 1.05) ** 2)
        a = np.clip((d - 0.52) / 0.85, 0, 1) ** 1.4
        arr[..., 3] = (a * max_alpha).astype(np.uint8)
    return Image.alpha_composite(img_rgba, Image.fromarray(arr, mode="RGBA"))

def grade(img, contrast=1.16, color=1.22, brightness=1.02, sharpness=1.20):
    img = ImageEnhance.Contrast(img).enhance(contrast)
    img = ImageEnhance.Color(img).enhance(color)
    img = ImageEnhance.Brightness(img).enhance(brightness)
    img = ImageEnhance.Sharpness(img).enhance(sharpness)
    return img

def crop_fit(img, box):
    return img.crop(box).resize((W, H), Image.Resampling.LANCZOS)

# ==========================================================
# THUMBNAIL A: 10_miniatura_A_100_rebotes.jpg
# ==========================================================
src_a = Image.open(RAW / "f_52p5.png").convert("RGB")
a_img = crop_fit(src_a, (260, 200, 2980, 1730))
a_img = grade(a_img, contrast=1.18, color=1.28, brightness=1.01, sharpness=1.25)

a_rgba = a_img.convert("RGBA")
a_rgba = apply_edge_gradient(a_rgba, side="topleft", max_alpha=215)
a_rgba = apply_edge_gradient(a_rgba, side="vignette", max_alpha=120)

txt_a = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(txt_a)
f_100 = fnt(FONT_IMPACT, 222)
f_reb = fnt(FONT_IMPACT, 120)
draw_outlined_text(d, (62, 16), "100", f_100, fill=GOLD, stroke_fill=BLACK, stroke_w=12, shadow=(8, 10))
draw_outlined_text(d, (64, 232), "REBOTES", f_reb, fill=WHITE, stroke_fill=BLACK, stroke_w=11, shadow=(7, 9))
# Clean cyan bar spaced properly below stroke
d.rounded_rectangle([66, 388, 476, 404], radius=8, fill=(*CYAN, 255), outline=(*BLACK, 255), width=3)

thumb_a = Image.alpha_composite(a_rgba, txt_a).convert("RGB")
path_a = OUT / "10_miniatura_A_100_rebotes.jpg"
thumb_a.save(path_a, quality=94, optimize=True)
print("Saved", path_a, path_a.stat().st_size, "bytes")

# ==========================================================
# THUMBNAIL B: 10_miniatura_B_mira_x16.jpg
# ==========================================================
src_b = Image.open(RAW / "f_89p5.png").convert("RGB")
b_w, b_h = 2640, 1485
b_x0, b_y0 = 15, 215
b_img = crop_fit(src_b, (b_x0, b_y0, b_x0 + b_w, b_y0 + b_h))
b_img = grade(b_img, contrast=1.22, color=1.22, brightness=0.98, sharpness=1.30)

b_rgba = b_img.convert("RGBA")
b_rgba = apply_edge_gradient(b_rgba, side="left", width_frac=0.56, max_alpha=220)
b_rgba = apply_edge_gradient(b_rgba, side="vignette", max_alpha=145)

txt_b = Image.new("RGBA", (W, H), (0, 0, 0, 0))
db = ImageDraw.Draw(txt_b)
f_mira = fnt(FONT_IMPACT, 148)
f_x16 = fnt(FONT_IMPACT, 224)
draw_outlined_text(db, (60, 108), "MIRA", f_mira, fill=WHITE, stroke_fill=BLACK, stroke_w=11, shadow=(7, 9))
draw_outlined_text(db, (58, 252), "x16", f_x16, fill=CYAN, stroke_fill=BLACK, stroke_w=12, shadow=(8, 10))

# Bigger, punchier mobile-readable badge
pill_box = [62, 514, 344, 594]
db.rounded_rectangle([pill_box[0]+4, pill_box[1]+6, pill_box[2]+4, pill_box[3]+6], radius=40, fill=(0, 0, 0, 210))
db.rounded_rectangle(pill_box, radius=40, fill=(*RED, 255), outline=(*BLACK, 255), width=5)
db.text(((pill_box[0]+pill_box[2])//2, (pill_box[1]+pill_box[3])//2 - 2), "DAÑO -80", font=fnt(FONT_IMPACT, 48), fill=WHITE, anchor="mm")

thumb_b = Image.alpha_composite(b_rgba, txt_b).convert("RGB")
path_b = OUT / "10_miniatura_B_mira_x16.jpg"
thumb_b.save(path_b, quality=94, optimize=True)
print("Saved", path_b, path_b.stat().st_size, "bytes")

# ==========================================================
# THUMBNAIL C: 10_miniatura_C_split_vs.jpg
# ==========================================================
src_c_left = Image.open(RAW / "f_92p0.png").convert("RGB")
src_c_right = Image.open(RAW / "f_114p0.png").convert("RGB")

ch = 1500
cy0 = 210
top_x, bot_x = 664, 616

# Left half extended to x=680 so diagonal covers cleanly; shifted right (lx0=620) so character+rifle+full loop sit cleanly inside left half!
left_ext_w = 680
l_cw_ext = int(ch * (left_ext_w / 720))
lx0 = 605
left_wide = src_c_left.crop((lx0, cy0, lx0 + l_cw_ext, cy0 + ch)).resize((left_ext_w, H), Image.Resampling.LANCZOS)
left_wide = ImageEnhance.Color(left_wide).enhance(0.66)
left_wide = ImageEnhance.Contrast(left_wide).enhance(1.06)
left_wide = ImageEnhance.Brightness(left_wide).enhance(0.95)
left_wide = ImageEnhance.Sharpness(left_wide).enhance(1.15)
full_left = Image.new("RGB", (W, H), DARK)
full_left.paste(left_wide, (0, 0))

# Right half extended from x=600..1280 (680px), keeping glowing RED silhouette centered cleanly at x=960
right_ext_w = 680
r_cw_ext = int(ch * (right_ext_w / 720))
r_x0_ext = 1522 - int(ch * (360 / 720))
right_wide = src_c_right.crop((r_x0_ext, cy0, r_x0_ext + r_cw_ext, cy0 + ch)).resize((right_ext_w, H), Image.Resampling.LANCZOS)
rw_arr = np.array(right_wide, dtype=np.float32)
rm = np.clip((rw_arr[..., 0] - np.maximum(rw_arr[..., 1], rw_arr[..., 2])) / 55.0, 0, 1)
rw_arr[..., 0] = np.clip(rw_arr[..., 0] + rm * 85, 0, 255)
rw_arr[..., 1] = np.clip(rw_arr[..., 1] - rm * 18, 0, 255)
rw_arr[..., 2] = np.clip(rw_arr[..., 2] - rm * 18, 0, 255)
right_wide = Image.fromarray(rw_arr.astype(np.uint8))
right_wide = grade(right_wide, contrast=1.32, color=1.45, brightness=1.06, sharpness=1.32)
full_right = Image.new("RGB", (W, H), DARK)
full_right.paste(right_wide, (600, 0))

mask = Image.new("L", (W, H), 0)
ImageDraw.Draw(mask).polygon([(top_x, 0), (W, 0), (W, H), (bot_x, H)], fill=255)

comp = Image.composite(full_right, full_left, mask).convert("RGBA")

# Subtle top dark fade for pills
top_grad = np.zeros((H, W, 4), dtype=np.uint8)
top_grad[..., :3] = DARK
ys = np.linspace(0, 1, H)[:, None]
top_grad[..., 3] = (np.clip((0.35 - ys) / 0.35, 0, 1) ** 1.5 * 145).astype(np.uint8)
comp = Image.alpha_composite(comp, Image.fromarray(top_grad, "RGBA"))

dc_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
dc = ImageDraw.Draw(dc_layer)
dc.line([(top_x, 0), (bot_x, H)], fill=(*BLACK, 255), width=16)
dc.line([(top_x, 0), (bot_x, H)], fill=(*GOLD, 255), width=6)

f_pill_big = fnt(FONT_IMPACT, 66)

# Roomier, balanced pills
lp = [36, 38, 392, 136]
dc.rounded_rectangle([lp[0]+5, lp[1]+7, lp[2]+5, lp[3]+7], radius=24, fill=(0, 0, 0, 210))
dc.rounded_rectangle(lp, radius=24, fill=(*DARK, 242), outline=(*WHITE, 235), width=5)
dc.text(((lp[0]+lp[2])//2, (lp[1]+lp[3])//2 - 2), "¿NORMAL?", font=f_pill_big, fill=WHITE, anchor="mm")

rp = [974, 38, 1244, 136]
dc.rounded_rectangle([rp[0]+5, rp[1]+7, rp[2]+5, rp[3]+7], radius=24, fill=(0, 0, 0, 220))
dc.rounded_rectangle(rp, radius=24, fill=(*RED, 252), outline=(*BLACK, 255), width=5)
dc.text(((rp[0]+rp[2])//2, (rp[1]+rp[3])//2 - 2), "ROTA", font=f_pill_big, fill=WHITE, anchor="mm")

# Mathematically exact center on diagonal line at y=608
vs_cy = 608
vs_cx = int(round(top_x + (bot_x - top_x) * (vs_cy / H)))  # 623
vs_r = 46
dc.ellipse([vs_cx-vs_r+4, vs_cy-vs_r+6, vs_cx+vs_r+4, vs_cy+vs_r+6], fill=(0, 0, 0, 215))
dc.ellipse([vs_cx-vs_r, vs_cy-vs_r, vs_cx+vs_r, vs_cy+vs_r], fill=(*DARK, 255), outline=(*GOLD, 255), width=6)
dc.text((vs_cx, vs_cy - 1), "VS", font=fnt(FONT_IMPACT, 44), fill=GOLD, anchor="mm")

thumb_c = Image.alpha_composite(comp, dc_layer).convert("RGB")
path_c = OUT / "10_miniatura_C_split_vs.jpg"
thumb_c.save(path_c, quality=94, optimize=True)
print("Saved", path_c, path_c.stat().st_size, "bytes")

# ==========================================================
# PREVIEW SHEET: v10_thumbs_preview.jpg
# ==========================================================
pw, ph = 2000, 960
sheet = Image.new("RGB", (pw, ph), DARK)
ds = ImageDraw.Draw(sheet)
ds.text((36, 20), "VIDEO 10 — MINIATURAS A / B / C (100% CAPTURAS REALES VIPER.IO 3K)", font=fnt(FONT_SEGOE_B, 34), fill=WHITE)
ds.text((36, 62), "Paleta #0B0D12 · #F8FAFC · #38BDF8 · #E5B54A · #EF4444  |  Sin arte IA · Recorte limpio sin hotbar ni barra macOS", font=fnt(FONT_SEGOE_B, 20), fill=(148, 163, 184))

items = [
    ("A · 100 REBOTES  (9.41.09 @ 52.5s)", thumb_a),
    ("B · MIRA x16  (9.41.09 @ 89.5s)", thumb_b),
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
print("Saved", preview_path, preview_path.stat().st_size, "bytes")

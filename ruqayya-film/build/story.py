"""Instagram Story — announcement of tonight's video. Native 2160x3840 PNG.

Royal navy, warm light from above, restrained gold, Almarai.
All content sits inside the Story safe area (y 560–3160).
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FD = ROOT / "assets" / "fonts"
OUT = ROOT / "output" / "story"
OUT.mkdir(parents=True, exist_ok=True)
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

W, H = 2160, 3840
NAVY_C = np.array([20, 44, 92], np.float32)
NAVY_E = np.array([5, 12, 30], np.float32)
GOLD = (222, 190, 124)
GOLD_SOFT = (200, 170, 112)
IVORY = (247, 242, 232)
MUTED = (190, 198, 216)
rng = np.random.default_rng(21)


def font(name, size):
    return ImageFont.truetype(str(FD / name), size, layout_engine=ImageFont.Layout.RAQM)


def text_layer(s, f, fill, shadow=0.45, blur=14):
    d = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    l, t, r, b = d.textbbox((0, 0), s, font=f, direction="rtl", language="ar")
    pad = 40
    img = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((pad - l, pad - t + 6), s, font=f, fill=(0, 6, 20, int(255 * shadow)),
                                direction="rtl", language="ar")
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(img).text((pad - l, pad - t), s, font=f, fill=fill + (255,), direction="rtl", language="ar")
    return img, pad


def put_center(cv, img, cy):
    cv.alpha_composite(img, (int((W - img.width) / 2), int(cy - img.height / 2)))


# ---------------------------------------------------------------- background
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
d = np.sqrt(((x - W / 2) / (W * 0.95)) ** 2 + ((y - H * 0.30) / (H * 0.75)) ** 2)
k = np.clip(d, 0, 1)[..., None] ** 1.15
bg = NAVY_C * (1 - k) + NAVY_E * k
# warm light from above, behind the headline
g = np.exp(-(((x - W / 2) / (W * 0.42)) ** 2 + ((y - 1050) / 950) ** 2))[..., None]
bg = bg + g * np.array([62, 50, 26], np.float32) * 0.9
bg += rng.normal(0, 1.6, (H, W, 1))
cv = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert("RGBA")

# delicate light rays from the top
rays = Image.new("L", (W, H), 0)
rd = ImageDraw.Draw(rays)
for cx, w0, w1, a in ((760, 40, 260, 34), (1080, 60, 360, 44), (1400, 40, 240, 30), (920, 20, 150, 22), (1250, 25, 170, 24)):
    rd.polygon([(cx - w0, -10), (cx + w0, -10), (cx + w1, 2300), (cx - w1, 2300)], fill=a)
rays = rays.filter(ImageFilter.GaussianBlur(60))
fall = Image.fromarray((np.clip(1 - (y[:, :1] / 2300), 0, 1) * 255).astype(np.uint8).repeat(W, 1))
rays = Image.fromarray((np.asarray(rays, np.float32) * np.asarray(fall, np.float32) / 255).astype(np.uint8))
ray_l = Image.new("RGBA", (W, H), (255, 226, 170, 0))
ray_l.putalpha(rays)
cv.alpha_composite(ray_l)

# sparse golden particles (soft, small, few)
pl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
pd = ImageDraw.Draw(pl)
for _ in range(70):
    px, py = rng.uniform(120, W - 120), rng.uniform(250, 2700)
    if 300 < px < 1860 and 780 < py < 2700 and rng.random() < 0.75:
        continue                       # keep particles away from the text column
    r = rng.uniform(3, 11)
    a = int(rng.uniform(40, 150))
    pd.ellipse((px - r, py - r, px + r, py + r), fill=GOLD + (a,))
cv.alpha_composite(pl.filter(ImageFilter.GaussianBlur(2.2)))
big = Image.new("RGBA", (W, H), (0, 0, 0, 0))
bd = ImageDraw.Draw(big)
for _ in range(10):
    px, py = rng.uniform(0, W), rng.uniform(200, 3000)
    r = rng.uniform(40, 110)
    bd.ellipse((px - r, py - r, px + r, py + r), fill=GOLD + (int(rng.uniform(10, 22)),))
cv.alpha_composite(big.filter(ImageFilter.GaussianBlur(26)))

# ---------------------------------------------------------------- headline
# «اليوم الساعة 10 مساءً» — set on two lines, the time as the hero
l1, _ = text_layer("اليوم الساعة", font("Almarai-Bold.ttf", 170), IVORY)
put_center(cv, l1, 900)

f10 = font("Almarai-ExtraBold.ttf", 640)
fpm = font("Almarai-ExtraBold.ttf", 230)
n10, _ = text_layer("10", f10, GOLD, 0.55, 22)
pm, _ = text_layer("مساءً", fpm, IVORY, 0.5, 16)
gap = 30
total = n10.width + gap + pm.width
x0 = (W - total) / 2
# RTL reading: «10» first (right), then «مساءً» (left); share the baseline area
cy = 1390
cv.alpha_composite(n10, (int(x0 + pm.width + gap), int(cy - n10.height / 2)))
cv.alpha_composite(pm, (int(x0), int(cy + 70 - pm.height / 2)))

# ornament: two gold hairlines with a small diamond
od = ImageDraw.Draw(cv)
yo = 1760
od.line((W / 2 - 300, yo, W / 2 - 40, yo), fill=GOLD_SOFT + (200,), width=4)
od.line((W / 2 + 40, yo, W / 2 + 300, yo), fill=GOLD_SOFT + (200,), width=4)
od.polygon([(W / 2, yo - 18), (W / 2 + 18, yo), (W / 2, yo + 18), (W / 2 - 18, yo)], fill=GOLD + (255,))

# ---------------------------------------------------------------- announcement
# «راح ننشر فيديو جديد عن حالة رقية»
a1, _ = text_layer("راح ننشر فيديو جديد", font("Almarai-ExtraBold.ttf", 132), IVORY)
a2, _ = text_layer("عن حالة رقية", font("Almarai-ExtraBold.ttf", 132), GOLD)
put_center(cv, a1, 1930)
put_center(cv, a2, 2110)

# ---------------------------------------------------------------- call to action panel
px0, py0, px1, py1 = 250, 2300, W - 250, 2720
panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(panel).rounded_rectangle((px0, py0, px1, py1), 56, fill=(255, 255, 255, 16),
                                        outline=GOLD + (70,), width=3)
cv.alpha_composite(panel)
fc = font("Almarai-Bold.ttf", 84)
c1, _ = text_layer("نرجو منكم إعادة نشر القصة", fc, IVORY, 0.35, 10)
c2, _ = text_layer("والتفاعل وياها باستخدام", fc, IVORY, 0.35, 10)
c3, pad3 = text_layer("الإيموجيات الموجودة", fc, IVORY, 0.35, 10)
put_center(cv, c1, 2405)
put_center(cv, c2, 2515)
# third line + emojis «❤️🙏🏻» at its end (left side in RTL)
ef = ImageFont.truetype(EMOJI, 109, layout_engine=ImageFont.Layout.RAQM)
em = Image.new("RGBA", (300, 150), (0, 0, 0, 0))
ImageDraw.Draw(em).text((8, 8), "🙏🏻❤️", font=ef, embedded_color=True)   # LTR draw so ❤️ sits next to the text in RTL
em = em.crop(em.getbbox())
eh = 92
em = em.resize((int(em.width * eh / em.height), eh), Image.LANCZOS)
gap = 26
tw = c3.width - 2 * pad3 + gap + em.width
xr = (W + tw) / 2                        # right edge of the line
cv.alpha_composite(c3, (int(xr - c3.width + pad3), int(2625 - c3.height / 2)))
cv.alpha_composite(em, (int(xr - (c3.width - 2 * pad3) - gap - em.width), int(2625 - eh / 2 + 4)))

# ---------------------------------------------------------------- link sticker placeholder (empty)
bx0, by0, bx1, by1 = W / 2 - 470, 2830, W / 2 + 470, 3030
box = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(box).rounded_rectangle((bx0, by0, bx1, by1), 40, outline=GOLD + (175,), width=4)
cv.alpha_composite(box)
u, _ = text_layer("الي يحب يتطلع عن الحالة بالكامل", font("Almarai-Bold.ttf", 76), MUTED, 0.3, 8)
put_center(cv, u, 3110)

# ---------------------------------------------------------------- finish
arr = np.asarray(cv.convert("RGB")).astype(np.float32)
vy = np.sqrt(((x - W / 2) / (W * 0.75)) ** 2 + ((y - H * 0.45) / (H * 0.65)) ** 2)
arr *= np.clip(1 - 0.30 * np.clip(vy - 0.45, 0, 1) ** 1.5, 0, 1)[..., None]
img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
img.save(OUT / "Ruqayya_Story_10PM_2160x3840.png", optimize=True)
img.resize((540, 960), Image.LANCZOS).save(OUT / "preview.jpg", quality=90)
print("->", OUT / "Ruqayya_Story_10PM_2160x3840.png", img.size)

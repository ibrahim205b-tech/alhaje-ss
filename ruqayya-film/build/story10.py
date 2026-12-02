"""Story — share the reel. NEW identity: warm sand, deep teal, soft coral,
Alexandria. Strict single-column grid: every element gets its own row, rows
are stacked from measured sizes, and the script asserts nothing overlaps and
everything sits inside the Story safe area (y 560–3160). 2160x3840."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FD = ROOT / "assets" / "fonts"
PH = ROOT / "assets" / "photos"
OUT = ROOT / "output" / "v5"
W, H = 2160, 3840
SAND = np.array([244, 239, 229], np.float32)
SAND_E = np.array([234, 226, 211], np.float32)
TEAL = (16, 72, 70)
TEAL_SOFT = (70, 112, 108)
CORAL = (226, 110, 84)
SAFE_TOP, SAFE_BOT = 560, 3160


def font(n, s):
    return ImageFont.truetype(str(FD / n), s, layout_engine=ImageFont.Layout.RAQM)


def text(s, fname, size, col):
    f = font(fname, size)
    d = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    l, t, r, b = d.textbbox((0, 0), s, font=f, direction="rtl", language="ar")
    img = Image.new("RGBA", (r - l, b - t), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((-l, -t), s, font=f, fill=col + (255,), direction="rtl", language="ar")
    return img


# ---------------------------------------------------------------- background
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
d_ = np.sqrt(((x - W / 2) / (W * 0.9)) ** 2 + ((y - H * 0.45) / (H * 0.7)) ** 2)
k = np.clip(d_, 0, 1)[..., None] ** 1.5
bg = SAND * (1 - k) + SAND_E * k + np.random.default_rng(6).normal(0, 1.4, (H, W, 1))
cv = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert("RGBA")
# two soft colour fields for warmth (behind everything, no edges)
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse((-500, -400, 1300, 1300), fill=CORAL + (34,))
gd.ellipse((1100, 2700, 2700, 4300), fill=TEAL + (26,))
cv.alpha_composite(glow.filter(ImageFilter.GaussianBlur(220)))


# ---------------------------------------------------------------- elements
def photo_card():
    src = Image.open(PH / "selfie.png").convert("RGB")
    a = np.asarray(src).astype(np.float32) / 255           # gentle warm grade, natural colour
    lum = (a * [0.2126, 0.7152, 0.0722]).sum(2, keepdims=True)
    a = lum + (a - lum) * 0.85
    a += (a ** 2) * [0.02, 0.01, -0.015]
    src = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    dh = 1180
    dw = int(src.width * dh / src.height)
    ph = src.resize((dw, dh), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 40, 2)).convert("RGBA")
    m = Image.new("L", ph.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, dw - 1, dh - 1), 56, fill=255)
    ph.putalpha(m)
    pad = 26                                                 # white paper border
    card = Image.new("RGBA", (dw + 2 * pad, dh + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(card).rounded_rectangle((0, 0, card.width - 1, card.height - 1), 70, fill=(255, 255, 255, 255))
    card.alpha_composite(ph, (pad, pad))
    # play badge INSIDE the photo, bottom-left corner, clear of her
    R = 70
    bx, by = pad + 50, pad + dh - 50 - 2 * R
    bd = ImageDraw.Draw(card)
    bd.ellipse((bx, by, bx + 2 * R, by + 2 * R), fill=CORAL + (255,))
    c = (bx + R, by + R)
    bd.polygon([(c[0] - 20, c[1] - 32), (c[0] - 20, c[1] + 32), (c[0] + 36, c[1])], fill=(255, 255, 255, 255))
    return card


def pill(s):
    t = text(s, "Alexandria-Bold.ttf", 60, TEAL)
    w, h = t.width + 190, t.height + 60
    p = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(p).rounded_rectangle((0, 0, w - 1, h - 1), h // 2, outline=TEAL + (255,), width=5)
    dot = 18
    ImageDraw.Draw(p).ellipse((w - 48 - dot, h / 2 - dot / 2, w - 48, h / 2 + dot / 2), fill=CORAL)
    p.alpha_composite(t, (60, (h - t.height) // 2))     # text left, dot right with clear space
    return p


def rule():
    r = Image.new("RGBA", (220, 8), (0, 0, 0, 0))
    ImageDraw.Draw(r).rounded_rectangle((0, 0, 219, 7), 4, fill=CORAL)
    return r


# rows: (element, gap BEFORE it)
rows = [
    (pill("الفيديو نزل"), 0),
    (photo_card(), 70),
    (text("شارك فيديو رقية", "Alexandria-ExtraBold.ttf", 150, TEAL), 90),
    (text("خلّي قصتها توصل لأبعد مكان", "Alexandria-Bold.ttf", 92, CORAL), 50),
    (rule(), 70),
    (text("كل مشاركة توصل الفيديو لناس جديدة،", "Alexandria-Medium.ttf", 66, TEAL_SOFT), 70),
    (text("ويمكن يوصل لشخص يگدر يساعدها", "Alexandria-Medium.ttf", 66, TEAL_SOFT), 34),
    (text("يمكن إنتَ تصير السبب…", "Alexandria-ExtraBold.ttf", 96, TEAL), 90),
]
total = sum(el.height + gap for el, gap in rows)
top = SAFE_TOP + (SAFE_BOT - SAFE_TOP - total) / 2
boxes = []
yy = top
for el, gap in rows:
    yy += gap
    x0 = (W - el.width) / 2
    cv.alpha_composite(el, (int(x0), int(yy)))
    boxes.append((int(yy), int(yy + el.height)))
    yy += el.height

# checks: inside safe area, no overlaps, every row inside the side margins
assert boxes[0][0] >= SAFE_TOP and boxes[-1][1] <= SAFE_BOT, boxes
for a, b in zip(boxes, boxes[1:]):
    assert a[1] < b[0], (a, b)
assert all(el.width <= W - 2 * 200 for el, _ in rows), [el.width for el, _ in rows]
print("rows:", boxes)

img = cv.convert("RGB")
img.save(OUT / "Ruqayya_Story_Share_v2_2160x3840.png", optimize=True)
img.resize((540, 960), Image.LANCZOS).save(OUT / "story_share_v2_preview.jpg", quality=90)
print("->", img.size)

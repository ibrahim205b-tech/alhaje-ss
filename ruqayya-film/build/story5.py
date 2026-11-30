"""Story — share the video (complete redesign, no link box).
Cinematic dark identity (same as the 4K documentary): charcoal, ivory, clay.
Native 2160x3840 PNG."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
FD = ROOT / "assets" / "fonts"
PH = ROOT / "assets" / "photos"
OUT = ROOT / "output" / "story"
W, H = 2160, 3840
IVORY = (240, 234, 223)
CLAY = (196, 112, 80)
MUTED = (170, 162, 150)


def font(n, s):
    return ImageFont.truetype(str(FD / n), s, layout_engine=ImageFont.Layout.RAQM)


def tl(s, f, fill, shadow=0.5):
    d = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    l, t, r, b = d.textbbox((0, 0), s, font=f, direction="rtl", language="ar")
    pad = 30
    img = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((pad - l, pad - t + 5), s, font=f, fill=(0, 0, 0, int(255 * shadow)), direction="rtl", language="ar")
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    ImageDraw.Draw(img).text((pad - l, pad - t), s, font=f, fill=fill + (255,), direction="rtl", language="ar")
    return img, pad


def rput(cv, s, f, fill, rx, top):
    img, pad = tl(s, f, fill)
    cv.alpha_composite(img, (int(rx - img.width + pad), int(top - pad)))
    return img.height - 2 * pad


src = Image.open(PH / "selfie.png").convert("RGB")

# background: her photo, enlarged soft and dark (atmosphere only), charcoal grade
bgp = ImageOps.fit(src, (W // 6, H // 6), Image.LANCZOS).filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BICUBIC)
a = np.asarray(bgp).astype(np.float32) / 255
lum = (a * [0.2126, 0.7152, 0.0722]).sum(2, keepdims=True)
a = lum + (a - lum) * 0.35
a = a * 0.30 + np.array([0.035, 0.03, 0.028])
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
v = np.sqrt(((x - W * 0.5) / (W * 0.8)) ** 2 + ((y - H * 0.45) / (H * 0.6)) ** 2)
a *= np.clip(1 - 0.55 * np.clip(v - 0.3, 0, 1), 0.25, 1)[..., None]
a += np.random.default_rng(3).normal(0, 0.006, (H, W, 1))
cv = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
dr = ImageDraw.Draw(cv)

RX = W - 230   # right text edge (RTL)

# label
lab_top = 600
dr.line((RX - 120, lab_top - 30, RX, lab_top - 30), fill=CLAY + (255,), width=6)
rput(cv, "استغاثة إنسانية — كربلاء", font("Almarai-Bold.ttf", 60), CLAY, RX, lab_top)

# headline: three big lines
yh = 760
for s, col in (("شارك", IVORY), ("فيديو", IVORY), ("رقية", CLAY)):
    h = rput(cv, s, font("Almarai-ExtraBold.ttf", 300), col, RX, yh)
    yh += 330

# photo, sharp, in a thin ivory frame — offset to the left, overlapping the headline column
bw, bh = 900, 1150
s = min(bw / src.width, bh / src.height)
ph = src.resize((int(src.width * s), int(src.height * s)), Image.LANCZOS).convert("RGBA")
fr = Image.new("RGBA", (ph.width + 36, ph.height + 36), IVORY + (255,))
fr.alpha_composite(ph, (18, 18))
sh = Image.new("RGBA", (fr.width + 160, fr.height + 160), (0, 0, 0, 0))
m = Image.new("L", sh.size, 0)
ImageDraw.Draw(m).rectangle((80, 110, 80 + fr.width, 110 + fr.height), fill=255)
sh.putalpha(m.filter(ImageFilter.GaussianBlur(40)).point(lambda v_: int(v_ * 0.7)))
fr_l = fr.rotate(-3.0, Image.BICUBIC, expand=True)
px, py = 230, 1250
cv.alpha_composite(sh, (px - 80, py - 60))
cv.alpha_composite(fr_l, (px - 20, py - 30))
# small play mark on the photo corner
R = 70
pm = Image.new("RGBA", (2 * R + 4, 2 * R + 4), (0, 0, 0, 0))
pmd = ImageDraw.Draw(pm)
pmd.ellipse((2, 2, 2 * R + 2, 2 * R + 2), fill=CLAY + (240,))
c0 = R + 2
pmd.polygon([(c0 - 22, c0 - 34), (c0 - 22, c0 + 34), (c0 + 36, c0)], fill=(255, 255, 255, 255))
cv.alpha_composite(pm, (px + 40, py + fr_l.height - 2 * R - 110))

# message
ym = 2480
for s in ("مشاركتك ممكن توصل الفيديو", "لشخص يقدر يساعد رقية"):
    rput(cv, s, font("Almarai-Bold.ttf", 88), IVORY, RX, ym)
    ym += 125
ym += 40
for s in ("أعد نشره بستوريك،", "وأرسله لأصدقائك وأهلك"):
    rput(cv, s, font("Almarai-Regular.ttf", 72), MUTED, RX, ym)
    ym += 105

# verse, bottom-right, quiet
ym += 50
dr.line((RX - 120, ym, RX, ym), fill=CLAY + (200,), width=4)
rput(cv, "﴿ وَتَعَاوَنُوا عَلَى الْبِرِّ وَالتَّقْوَى ﴾", font("Amiri-Regular.ttf", 72), IVORY, RX, ym + 40)
print("verse top", ym + 40)

img = cv.convert("RGB")
img.save(OUT / "Ruqayya_Story_Share_2160x3840.png", optimize=True)
img.resize((540, 960), Image.LANCZOS).save(OUT / "preview_share.jpg", quality=90)
print("->", OUT / "Ruqayya_Story_Share_2160x3840.png", img.size)

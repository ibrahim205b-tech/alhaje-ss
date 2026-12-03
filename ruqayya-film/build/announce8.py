"""Story announcement v2 (premiere-poster style): video 4 of Ruqayya's story at 8:00, ask to share.
2160x3840, v7 identity. Only the user's selfie is used (unaltered); the two break out of a clock medallion
whose gold arc stops at 8."""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.argv = [sys.argv[0]]
SRC_C2 = (Path(__file__).parent / "carousel2.py").read_text()
exec(SRC_C2[:SRC_C2.index("# ======================================================================= panorama")])

W, H = 2160, 3840
OUT = ROOT / "output" / "v7"
SAFE = (440, 3420)
CX, CY, R = W // 2, 1440, 590           # medallion
RR = 690                                 # clock ring

sel = Image.open(PH / "selfie.png").convert("RGB")
fga = np.asarray(Image.open(A7 / "selfie_fg.png")).copy()
ey = np.arange(sel.height, dtype=np.float32)
edge = np.interp(ey, [0, 560, 575, 610, 700, 800, 875, 975, 1150], [645, 645, 652, 717, 747, 772, 789, 794, 772])
fga[..., 3] = (fga[..., 3] * np.clip((edge[:, None] + 3 - np.arange(sel.width)[None, :]) / 3, 0, 1)).astype(np.uint8)

# ---------------------------------------------------------------- background: the same photo, as atmosphere
bgp, _, _, _ = cover(Image.fromarray(grade(sel, expo=0.8, sat=0.5)), W, H, fy=0.3)
bgp = bgp.filter(ImageFilter.GaussianBlur(45))
cv = Image.blend(bgp, Image.new("RGB", (W, H), NAVY), 0.86).convert("RGBA")
yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4
u = (xx - CX) + (yy - CY) * 0.15
beam = np.exp(-(u / 650) ** 2) * np.clip(1.15 - yy / 2600, 0, 1) ** 1.6
halo = np.exp(-(((xx - CX) ** 2 + (yy - CY) ** 2) / (900 ** 2)))
lightf = (beam * 0.22 + halo * 0.16)[..., None] * np.array([255, 205, 140], np.float32)
L = np.asarray(Image.fromarray(np.clip(lightf, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32)
a = np.asarray(cv.convert("RGB")).astype(np.float32)
cv = Image.fromarray((255 - (255 - a) * (1 - L / 255)).astype(np.uint8)).convert("RGBA")

# ---------------------------------------------------------------- photo placement inside the medallion
s = 1.70
pw, ph = int(sel.width * s), int(sel.height * s)
px, py = CX - int(400 * s), CY - R - int(400 * s)      # heads rise above the medallion's top edge
photo = Image.fromarray(grade(sel, expo=0.95)).resize((pw, ph), Image.LANCZOS)
fg = Image.fromarray(grade(Image.fromarray(fga[..., :3]), expo=1.0)).resize((pw, ph), Image.LANCZOS).convert("RGBA")
fga_s = Image.fromarray(fga[..., 3]).resize((pw, ph), Image.LANCZOS)

full = Image.new("RGBA", (W, H), (0, 0, 0, 0))
pa = np.asarray(photo).astype(np.float32)
fm = (np.asarray(fga_s).astype(np.float32) / 255)[..., None]
pa = pa * (fm + (1 - fm) * 0.42) + np.array(NAVY, np.float32) * (1 - fm) * 0.25
full.paste(Image.fromarray(np.clip(pa, 0, 255).astype(np.uint8)), (px, py))
circ = Image.new("L", (W, H), 0)
ImageDraw.Draw(circ).ellipse((CX - R, CY - R, CX + R, CY + R), fill=255)
circ = circ.filter(ImageFilter.GaussianBlur(1.2))
# inner darkening toward the bottom of the disc so the photo sits in the navy
disc = Image.new("RGBA", (W, H), (0, 0, 0, 0))
disc.paste(full, (0, 0))
dk = np.interp(np.arange(H, dtype=np.float32), [CY - R, CY + 150, CY + R], [0.0, 0.10, 0.75])
lay = Image.new("RGBA", (W, H), NAVY_D + (0,))
lay.putalpha(Image.fromarray((np.repeat(dk[:, None], W, 1) * 255).astype(np.uint8)))
disc.alpha_composite(lay)
disc.putalpha(circ)
drop_shadow(cv, circ.crop((CX - R, CY - R, CX + R, CY + R)), CX - R, CY - R, blur=60, off=(0, 50), strength=0.8)
cv.alpha_composite(disc)

# ---------------------------------------------------------------- clock ring: 60 ticks, gold arc 12 -> 8
ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(ring)
for i in range(60):
    ang = math.radians(i * 6 - 90)
    major = i % 5 == 0
    r0, r1 = RR - (34 if major else 16), RR
    lit = i <= 40                       # 0..40 minutes-of-dial == 12 o'clock .. 8 o'clock
    col = (GOLD_L if major else GOLD) + ((255 if lit else 70),) if lit else SOFT + (70 if major else 45,)
    d.line((CX + r0 * math.cos(ang), CY + r0 * math.sin(ang), CX + r1 * math.cos(ang), CY + r1 * math.sin(ang)),
           fill=col, width=8 if major else 4)
d.ellipse((CX - R - 14, CY - R - 14, CX + R + 14, CY + R + 14), outline=GOLD + (150,), width=3)
arc = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(arc).arc((CX - RR - 40, CY - RR - 40, CX + RR + 40, CY + RR + 40), -90, 150, fill=GOLD + (255,), width=10)
cv.alpha_composite(arc.filter(ImageFilter.GaussianBlur(16)))
cv.alpha_composite(arc)
cv.alpha_composite(ring)
ang = math.radians(150)                 # 8 o'clock
dx, dy = CX + (RR + 40) * math.cos(ang), CY + (RR + 40) * math.sin(ang)
g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(g).ellipse((dx - 60, dy - 60, dx + 60, dy + 60), fill=GOLD_L + (200,))
cv.alpha_composite(g.filter(ImageFilter.GaussianBlur(30)))
ImageDraw.Draw(cv).ellipse((dx - 22, dy - 22, dx + 22, dy + 22), fill=GOLD_L)

# ---------------------------------------------------------------- the two of them break out of the top of the disc
fgl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
fgl.paste(fg, (px, py))
fa = Image.new("L", (W, H), 0)
fa.paste(fga_s, (px, py))
fa = np.asarray(fa).astype(np.float32)
inside = np.asarray(circ).astype(np.float32) / 255
above = np.clip((CY - 60 - np.arange(H, dtype=np.float32)) / 120, 0, 1)[:, None]   # only the upper half may break out
fa = fa * np.maximum(inside, above)
fgl.putalpha(Image.fromarray(fa.astype(np.uint8)))
rim = Image.new("RGBA", (W, H), GOLD_L + (0,))
rim.putalpha(Image.fromarray(fa.astype(np.uint8)).filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * 0.30)))
cv.alpha_composite(rim, (0, -5))
cv.alpha_composite(fgl)

# ---------------------------------------------------------------- copy
def eyebrow(txt, y, size=58, col=GOLD_L, gap=40, ln=170):
    yb, l, r = put(cv, txt, "m", size, col, y, CX, align="c", shadow=0.5)
    mid = (y + yb) / 2 + 4
    dd = ImageDraw.Draw(cv)
    dd.line((r + gap, mid, r + gap + ln, mid), fill=GOLD, width=3)
    dd.line((l - gap - ln, mid, l - gap, mid), fill=GOLD, width=3)
    dd.ellipse((r + gap + ln - 6, mid - 6, r + gap + ln + 6, mid + 6), fill=GOLD)
    dd.ellipse((l - gap - ln - 6, mid - 6, l - gap - ln + 6, mid + 6), fill=GOLD)
    return yb

eyebrow("حملة إنسانية  •  كربلاء", 480, 52)
y = CY + RR + 140
y = eyebrow("الفيديو الرابع", y, 66)
y, _, _ = put(cv, "من قصة رقية", "t", 200, "gold", y + 40, CX, align="c")
y, _, _ = put(cv, "انتظرونا الساعة 8:00", "x", 120, WHITE, y + 70, CX, align="c", shadow=0.6)
dd = ImageDraw.Draw(cv)
dd.line((CX - 520, y + 85, CX + 520, y + 85), fill=GOLD + (255,), width=2)
y, _, _ = put(cv, "إذا ما تكدرون تساعدون مادياً…", "m", 70, SOFT, y + 165, CX, align="c", shadow=0.4)

# CTA pill with a share glyph
tx, tp = text_img("ساعدونا بمشاركة الفيديو", "x", 78, NAVY_D)
iw = 96
pwid = tx.width - 2 * tp + iw + 60 + 2 * 80
phgt = 170
x0, y0 = CX - pwid // 2, y + 55
sh = Image.new("L", (pwid, phgt), 0)
ImageDraw.Draw(sh).rounded_rectangle((0, 0, pwid - 1, phgt - 1), phgt // 2, fill=255)
glow = Image.new("RGBA", (pwid + 200, phgt + 200), GOLD + (0,))
gm = Image.new("L", glow.size, 0)
gm.paste(sh, (100, 100))
glow.putalpha(gm.filter(ImageFilter.GaussianBlur(45)).point(lambda v: int(v * 0.55)))
cv.alpha_composite(glow, (x0 - 100, y0 - 100))
grad = np.linspace(0, 1, phgt, dtype=np.float32)[:, None, None]
pill = Image.fromarray((np.array(GOLD_L, np.float32) * (1 - grad) + np.array(GOLD, np.float32) * grad)
                       .repeat(pwid, 1).astype(np.uint8)).convert("RGBA")
pill.putalpha(sh)
cv.alpha_composite(pill, (x0, y0))
txx = x0 + pwid - 80 - (tx.width - 2 * tp)
cv.alpha_composite(tx, (txx - tp, y0 + (phgt - (tx.height - 2 * tp)) // 2 - tp))
BOX.append((0, txx, y0, x0 + pwid - 80, y0 + phgt, "CTA"))
# share icon (three linked nodes) on the left of the label
ix, iy = x0 + 80 + iw // 2, y0 + phgt // 2
dd = ImageDraw.Draw(cv)
nodes = [(ix + 30, iy - 34), (ix - 32, iy), (ix + 30, iy + 34)]
dd.line([nodes[0], nodes[1], nodes[2]], fill=NAVY_D, width=9)
for nx_, ny_ in nodes:
    dd.ellipse((nx_ - 17, ny_ - 17, nx_ + 17, ny_ + 17), fill=NAVY_D)
BOTTOM = y0 + phgt

for b in BOX:
    assert 0 < b[1] and b[3] < W, b
    assert SAFE[0] <= b[2] and b[4] <= SAFE[1], ("outside safe area", b)
for i in range(len(BOX)):
    for j in range(i + 1, len(BOX)):
        A, B = BOX[i], BOX[j]
        assert A[4] <= B[2] or B[4] <= A[2] or A[3] <= B[1] or B[3] <= A[1], ("overlap", A[5], B[5])
print("bottom", BOTTOM, "ring top", CY - RR)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vig = 1 - 0.30 * np.clip(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.42) / (H * 0.62)) ** 2, 0, 1)
arr = np.asarray(cv.convert("RGB")).astype(np.float32) * vig[..., None]
arr += np.random.default_rng(11).normal(0, 2.0, arr.shape)
out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
out.save(OUT / "Ruqayya_announce_8pm_2160x3840.png", optimize=True)
out.resize((1080, 1920), Image.LANCZOS).save(OUT / "Ruqayya_announce_8pm_1080x1920.jpg", quality=95)

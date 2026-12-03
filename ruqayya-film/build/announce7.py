"""Story announcement: 'Ruqayya's video goes up at 8:00'. 2160x3840, v7 identity (navy, gold, light beam).
Uses only the v7 cover we made (from the user's own photo)."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.argv = [sys.argv[0]]
SRC_C2 = (Path(__file__).parent / "carousel2.py").read_text()
exec(SRC_C2[:SRC_C2.index("# ======================================================================= panorama")])

W, H = 2160, 3840
OUT = ROOT / "output" / "v7"
SAFE = (440, 3420)                     # keep clear of the story UI top and bottom

# background: navy with the v7 beam
yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4
r = np.sqrt(((xx - W * 0.5) / W) ** 2 + ((yy - H * 0.35) / (H * 0.8)) ** 2)
k = np.clip(r * 1.25, 0, 1)[..., None]
bg = np.array(NAVY, np.float32) * (1 - k) + np.array(NAVY_D, np.float32) * k
u = (xx - W * 0.5) + (yy - 1200) * 0.18
bg += np.array([70, 55, 32], np.float32) * (np.exp(-(u / 560) ** 2) * np.clip(1.1 - yy / 3200, 0, 1) ** 1.5)[..., None]
cv = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).convert("RGBA")

# the video, as a softly veiled card with a gold play button
cov = Image.open(OUT / "Ruqayya_v7_cover_2160x3840.png").convert("RGB")
cw = 920
ch = int(cw * 16 / 9)
card = cov.resize((cw, ch), Image.LANCZOS).filter(ImageFilter.GaussianBlur(10))
card = Image.blend(card, Image.new("RGB", card.size, NAVY_D), 0.38)
card = rounded(card, 60)
cx0, cy0 = (W - cw) // 2, 540
drop_shadow(cv, card.getchannel("A"), cx0, cy0, blur=70, off=(0, 70), strength=0.85)
glow = Image.new("RGBA", (cw + 240, ch + 240), GOLD + (0,))
ga = Image.new("L", glow.size, 0)
ImageDraw.Draw(ga).rounded_rectangle((120, 120, 120 + cw, 120 + ch), 60, outline=255, width=14)
glow.putalpha(ga.filter(ImageFilter.GaussianBlur(40)).point(lambda v: int(v * 0.55)))
cv.alpha_composite(glow, (cx0 - 120, cy0 - 120))
cv.alpha_composite(card, (cx0, cy0))
d = ImageDraw.Draw(cv)
d.rounded_rectangle((cx0, cy0, cx0 + cw, cy0 + ch), 60, outline=GOLD, width=5)
pcx, pcy, pr = W // 2, cy0 + ch // 2, 150
halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(halo).ellipse((pcx - pr - 30, pcy - pr - 30, pcx + pr + 30, pcy + pr + 30), fill=GOLD + (140,))
cv.alpha_composite(halo.filter(ImageFilter.GaussianBlur(40)))
d = ImageDraw.Draw(cv)
d.ellipse((pcx - pr, pcy - pr, pcx + pr, pcy + pr), fill=NAVY_D + (200,), outline=GOLD_L, width=8)
d.polygon([(pcx - 45, pcy - 75), (pcx - 45, pcy + 75), (pcx + 80, pcy)], fill=GOLD_L)
bt, bp = text_img("الفيديو 4", "x", 58, NAVY_D)
bw, bh = bt.width - 2 * bp + 90, bt.height - 2 * bp + 44
bx, by = cx0 + cw - bw - 40, cy0 + 40
ImageDraw.Draw(cv).rounded_rectangle((bx, by, bx + bw, by + bh), bh // 2, fill=GOLD)
cv.alpha_composite(bt, (bx + 45 - bp, by + 22 - bp))
CARD_BOTTOM = cy0 + ch

# copy
cx = W // 2
y, _, _ = put(cv, "انتظرونا", "t", 150, WHITE, CARD_BOTTOM + 110, cx, align="c")
y, _, _ = put(cv, "الساعة 8:00", "t", 300, "gold", y + 50, cx, align="c")
d = ImageDraw.Draw(cv)
d.line((cx - 130, y + 75, cx + 130, y + 75), fill=GOLD, width=7)
d.ellipse((cx - 13, y + 62, cx + 13, y + 88), fill=GOLD_L)
y, _, _ = put(cv, "الفيديو الرابع من قصة رقية", "b", 86, WHITE, y + 160, cx, align="c", shadow=0.5)
y, _, _ = put(cv, "إذا ما تكدرون تساعدون مادياً…", "m", 66, SOFT, y + 70, cx, align="c", shadow=0.4)
y, _, _ = put(cv, "ساعدونا بمشاركة الفيديو", "b", 80, GOLD_L, y + 34, cx, align="c", shadow=0.4)
put(cv, "حملة إنسانية  •  كربلاء", "m", 50, GOLD_L, 400, cx, align="c", shadow=0.6)

for b in BOX:
    assert 0 < b[1] and b[3] < W, b
    if "حملة" not in b[5]:
        assert SAFE[0] <= b[2] and b[4] <= SAFE[1], ("outside safe area", b)
for i in range(len(BOX)):
    for j in range(i + 1, len(BOX)):
        A, B = BOX[i], BOX[j]
        assert A[4] <= B[2] or B[4] <= A[2] or A[3] <= B[1] or B[3] <= A[1], ("overlap", A[5], B[5])
print("last text bottom", y)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vig = 1 - 0.25 * np.clip(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.45) / (H * 0.62)) ** 2, 0, 1)
arr = np.asarray(cv.convert("RGB")).astype(np.float32) * vig[..., None]
arr += np.random.default_rng(9).normal(0, 2.0, arr.shape)
out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
out.save(OUT / "Ruqayya_announce_8pm_2160x3840.png", optimize=True)
out.resize((1080, 1920), Image.LANCZOS).save(OUT / "Ruqayya_announce_8pm_1080x1920.jpg", quality=95)

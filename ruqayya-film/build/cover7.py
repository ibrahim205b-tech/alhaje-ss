"""Cover / thumbnail for film v7 (2160x3840, 9:16). Same identity as v7: navy, warm gold, light beam.
Key content sits inside the 3:4 profile-grid crop (y 480-3360). Only the user's selfie is used (unaltered)."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.argv = [sys.argv[0]]
SRC_C2 = (Path(__file__).parent / "carousel2.py").read_text()
exec(SRC_C2[:SRC_C2.index("# ======================================================================= panorama")])

W, H = 2160, 3840
OUT = ROOT / "output" / "v7"
GRID = (480, 3360)
cv = Image.new("RGBA", (W, H), NAVY_D + (255,))

sel = Image.open(PH / "selfie.png").convert("RGB")
fga = np.asarray(Image.open(A7 / "selfie_fg.png")).copy()
# the matte also caught a bystander on the right: keep only the two of them (cut along the jacket's edge)
ey = np.arange(sel.height, dtype=np.float32)
edge = np.interp(ey, [0, 560, 575, 610, 700, 800, 875, 975, 1150], [645, 645, 652, 717, 747, 772, 789, 794, 772])
xs = np.arange(sel.width, dtype=np.float32)[None, :]
keep = np.clip((edge[:, None] + 3 - xs) / 3, 0, 1)
fga[..., 3] = (fga[..., 3] * keep).astype(np.uint8)
s = W / sel.width
pw, ph = W, int(sel.height * s + 0.5)
PY = 120
plate = Image.fromarray(grade(sel, expo=0.90)).resize((pw, ph), Image.LANCZOS)
fg = Image.fromarray(grade(Image.fromarray(fga[..., :3]), expo=0.98)).resize((pw, ph), Image.LANCZOS).convert("RGBA")
fg.putalpha(Image.fromarray(fga[..., 3]).resize((pw, ph), Image.LANCZOS))

# background plate, darkened, with the v7 light beam falling across it
cv.paste(plate.filter(ImageFilter.GaussianBlur(7)), (0, PY))
H_ = H
shade_stops = [(0, 1.0), (PY + 40, 0.86), (900, 0.74), (1500, 0.74), (2000, 0.80), (2400, 0.92), (H, 1.0)]
a = np.interp(np.arange(H, dtype=np.float32), *zip(*shade_stops))
lay = Image.new("RGBA", (W, H), NAVY_D + (0,))
lay.putalpha(Image.fromarray((np.repeat(a[:, None], W, 1) * 255).astype(np.uint8)))
cv.alpha_composite(lay)

yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4
u = (xx - W * 0.52) + (yy - 900) * 0.22
beam = np.exp(-(u / 520) ** 2) * np.clip(1.2 - yy / 3000, 0, 1) ** 1.4
core = np.exp(-(u / 140) ** 2) * np.clip(1 - yy / 2200, 0, 1) ** 2
lightf = (beam * 0.55 + core * 0.35)[..., None] * np.array([255, 214, 150], np.float32)
L = Image.fromarray(np.clip(lightf, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
arr = np.asarray(cv.convert("RGB")).astype(np.float32)
arr = 255 - (255 - arr) * (1 - np.asarray(L).astype(np.float32) / 255 * 0.55)          # screen blend
cv = Image.fromarray(arr.astype(np.uint8)).convert("RGBA")

# "٢١ سنة" BEHIND the two of them (depth typography)
size = 1000
while True:
    num, pad = text_img("٢١ سنة", "t", size, "gold")
    if num.width - 2 * pad <= W - 2 * 150:
        break
    size -= 20
ny = 640 - pad
nx = (W - num.width) // 2
glow = Image.new("RGBA", num.size, GOLD + (0,))
glow.putalpha(num.getchannel("A").filter(ImageFilter.GaussianBlur(70)).point(lambda v: int(v * 0.45)))
cv.alpha_composite(glow, (nx, ny))
cv.alpha_composite(num, (nx, ny))
NUM_BOTTOM = ny + num.height - pad

# people on top, rim-lit from the beam, dissolving into the dark below
fa = np.asarray(fg.getchannel("A")).astype(np.float32)
fa *= np.clip((PY + 2200 - np.arange(ph, dtype=np.float32) - PY) / 520, 0, 1)[:, None]
fg.putalpha(Image.fromarray(fa.astype(np.uint8)))
rim = Image.new("RGBA", fg.size, GOLD_L + (0,))
edge = Image.fromarray(fa.astype(np.uint8)).filter(ImageFilter.GaussianBlur(18))
rim.putalpha(edge.point(lambda v: int(v * 0.35)))
cv.alpha_composite(rim, (0, PY - 6))
cv.alpha_composite(fg, (0, PY))

# bottom shade for the copy
a = np.interp(np.arange(H, dtype=np.float32), [0, 2000, 2420, H], [0, 0, 0.88, 0.97])
lay = Image.new("RGBA", (W, H), NAVY_D + (0,))
lay.putalpha(Image.fromarray((np.repeat(a[:, None], W, 1) * 255).astype(np.uint8)))
cv.alpha_composite(lay)

# copy, centred
cx = W // 2
put(cv, "حملة إنسانية  •  كربلاء", "m", 58, GOLD_L, 525, cx, align="c", shadow=0.8)
y, l, r = put(cv, "وكل أحلامها تنتظر فرصة", "t", 168, WHITE, 2400, cx, align="c")
d = ImageDraw.Draw(cv)
d.line((cx - 130, y + 80, cx + 130, y + 80), fill=GOLD, width=7)
d.ellipse((cx - 13, y + 67, cx + 13, y + 93), fill=GOLD_L)
y, _, _ = put(cv, "يا أهل كربلاء…", "b", 92, SOFT, y + 150, cx, align="c", shadow=0.5)
yb, _, _ = put(cv, "رقية تستنجد بيكم", "t", 220, "gold", y + 30, cx, align="c")

# gold heartbeat line under the headline (the film opens on a heartbeat)
hy = max(yb + 150, 3500)
pts = [(260, hy), (cx - 230, hy), (cx - 170, hy - 20), (cx - 120, hy + 40), (cx - 60, hy - 120),
       (cx, hy + 90), (cx + 50, hy - 30), (cx + 100, hy), (W - 260, hy)]
gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(gl).line(pts, fill=GOLD + (255,), width=16, joint="curve")
cv.alpha_composite(gl.filter(ImageFilter.GaussianBlur(14)))
ImageDraw.Draw(cv).line(pts, fill=GOLD_L, width=7, joint="curve")
put(cv, "roqayya.pages.dev", "m", 58, SOFT, hy + 170, cx, align="c", shadow=0)

# checks
for b in BOX:
    assert 0 < b[1] and b[3] < W, b
for b in BOX:
    if b[5] != "roqayya.pages.dev":
        assert GRID[0] <= b[2] and b[4] <= GRID[1], ("outside grid crop", b)
for i in range(len(BOX)):
    for j in range(i + 1, len(BOX)):
        A, B = BOX[i], BOX[j]
        assert A[4] <= B[2] or B[4] <= A[2] or A[3] <= B[1] or B[3] <= A[1], ("overlap", A[5], B[5])
print("hy", hy, "num bottom", NUM_BOTTOM)

# subtle vignette + grain
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vig = 1 - 0.28 * np.clip(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.45) / (H * 0.62)) ** 2, 0, 1)
arr = np.asarray(cv.convert("RGB")).astype(np.float32) * vig[..., None]
arr += np.random.default_rng(7).normal(0, 2.2, arr.shape)
out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
out.save(OUT / "Ruqayya_v7_cover_2160x3840.png", optimize=True)
out.resize((1080, 1920), Image.LANCZOS).save(OUT / "Ruqayya_v7_cover_1080x1920.jpg", quality=95)
out.crop((0, GRID[0], W, GRID[1])).resize((1080, 1440), Image.LANCZOS).save(OUT / "Ruqayya_v7_cover_grid_preview_3x4.jpg", quality=92)

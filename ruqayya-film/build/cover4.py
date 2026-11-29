"""RUQAYYA_COVER.png — 2160x3840, new identity. All key content inside the
3:4 profile-grid crop (y 480–3360)."""
import numpy as np
from PIL import Image, ImageDraw

import doc4 as D

D.load()
cv = D.BG.copy()
src = D.PL["selfie"]
# photograph: large plate, no rotation, ivory keyline, soft shadow
bw, bh = 1500, 1960
k = min(bw / src.width, bh / src.height)
dw, dh = int(src.width * k), int(src.height * k)
img = src.resize((dw, dh), Image.LANCZOS).convert("RGBA")
lay = Image.new("RGBA", (dw + 160, dh + 160), (0, 0, 0, 0))
from PIL import ImageFilter
sh = Image.new("L", lay.size, 0)
ImageDraw.Draw(sh).rectangle((80, 104, 80 + dw, 104 + dh), fill=255)
blk = Image.new("RGBA", lay.size, (0, 0, 0, 0))
blk.putalpha(sh.filter(ImageFilter.GaussianBlur(40)).point(lambda v: int(v * 0.65)))
lay.alpha_composite(blk)
lay.alpha_composite(img, (80, 80))
ImageDraw.Draw(lay).rectangle((80, 80, 80 + dw - 1, 80 + dh - 1), outline=D.IVORY + (80,), width=3)
D.paste(cv, lay, (D.W - lay.width) / 2, 560)

rx = D.W - 330
lab = D.text_img("استغاثة إنسانية", D.PLEX_M, 66, D.CLAY)
D.paste(cv, lab, rx - lab.width, 2620)
ImageDraw.Draw(cv).line((rx + 26, 2650, rx + 26, 3180), fill=D.CLAY + (255,), width=6)
y = 2740
for s in ("رقية تستحق", "فرصةً للحياة"):
    t = D.text_img(s, D.NASKH_B, 190, D.IVORY, True, 0.5)
    D.paste(cv, t, rx - t.width, y)
    y += 230
arr = np.asarray(cv.convert("RGB")).astype(np.float32) * D.VIG + D.GRAIN[0]
out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
out.save(D.OUT / "RUQAYYA_COVER.png", optimize=True)
out.crop((0, 480, D.W, 480 + 2880)).resize((540, 720), Image.LANCZOS).save(D.OUT / "stills" / "cover_grid_3x4.jpg", quality=90)
print("->", D.OUT / "RUQAYYA_COVER.png")

"""Cover for film v5 — same identity (monochrome, vermilion, Noto Kufi).
2160x3840; key content inside the 3:4 profile-grid crop (y 480–3360)."""
import numpy as np
from PIL import Image, ImageDraw

import film5 as F

F.load()
W, H = F.W, F.H
P = F.PL["selfie"]
cv = Image.new("RGBA", (W, H), F.BLACK + (255,))
cv.paste(Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), P["bgm"], 0.30))

# her photograph in monochrome, large, with a thin vermilion rule
src = P["m"]
dw = 1640
dh = int(src.height * dw / src.width)
if dh > 1900:
    dh = 1900
    dw = int(src.width * dh / src.height)
img = src.resize((dw, dh), F.Image.LANCZOS).convert("RGBA")
x0, y0 = (W - dw) // 2, 470
cv.alpha_composite(img, (x0, y0))
cv.alpha_composite(F.BAND)

d = ImageDraw.Draw(cv)
d.rectangle((W / 2 - 150, y0 + dh + 90, W / 2 + 150, y0 + dh + 108), fill=F.RED)

# headline: the hook and its answer
cy = y0 + dh + 300
for txt, f, sz, col in (("يمكن إنتَ تصير السبب…", F.K_BLACK, 170, F.WHITE),
                        ("بعلاج رقية", F.K_BLACK, 230, F.RED)):
    im, pad = F.word_img(txt, f, sz, col)
    cv.alpha_composite(im, (int((W - im.width) / 2), int(cy - im.height / 2)))
    cy += int(sz * 1.35)

arr = np.asarray(cv.convert("RGB")).astype(np.float32) * F.VIG + F.GRAIN[0]
out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
out.save(F.OUT / "Ruqayya_v5_cover_2160x3840.png", optimize=True)
out.resize((1080, 1920), Image.LANCZOS).save(F.OUT / "Ruqayya_v5_cover_1080x1920.jpg", quality=95)
out.crop((0, 480, W, 480 + 2880)).resize((540, 720), Image.LANCZOS).save(F.OUT / "cover_grid_preview.jpg", quality=90)
print("-> cover", out.size, "headline bottom", cy)

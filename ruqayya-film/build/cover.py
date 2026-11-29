"""Reel cover (9:16, 1440x2560). Everything important sits inside the central
3:4 area (y 320–2240) that the Instagram profile grid shows."""
import numpy as np
from PIL import Image, ImageDraw

import film2 as F
import video as V
from video import put_text, draw_print, mul_alpha

F.load()
W, H = F.W, F.H
cv = Image.new("RGBA", (W, H), (8, 12, 22, 255))
F.light_field(cv, 3.0, bloom=0.16, rays=0.10, bokeh=0.8)
V.bg_layer(cv, "selfie", 0.16, 0.55)

# small label
lab = "استغاثة إنسانية — كربلاء"
pill = V.text_img(lab, F.SANS_M, 40, F.GOLD, 0.0, 8)
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
pw = pill.width + 70
ImageDraw.Draw(lay).rounded_rectangle((W / 2 - pw / 2, 400, W / 2 + pw / 2, 478), 39,
                                      fill=F.GOLD + (28,), outline=F.GOLD + (150,), width=3)
cv.alpha_composite(lay)
V.comp(cv, pill, W / 2 - pill.width / 2, 439 - pill.height / 2)

draw_print(cv, "selfie", W / 2, 1060, 760, 900, rot=-1.5, alpha=1.0, zoom=1.0, shadow=0.75)
put_text(cv, ("رقية", F.NAME, 230, F.GOLD, 0.45), W / 2, 1700, 1, 1, 0, 0)
put_text(cv, ("ساهموا في علاج رقية", F.HEAD, 118, F.WHITE, 0.55), W / 2, 1900, 1, 1, 0, 0)
put_text(cv, ("٢١ عاماً — تواجه سرطان العظام", F.SANS_L, 48, F.MUTED, 0.3), W / 2, 2060, 1, 1, 0, 0)

arr = np.asarray(cv.convert("RGB")).astype(np.float32) * V.VIG + V.GRAIN[0] * 0.6
img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
out = F.OUT / "cover"
out.mkdir(exist_ok=True)
img.save(out / "Ruqayya_cover_1440x2560.png")
img.resize((1080, 1920), Image.LANCZOS).save(out / "Ruqayya_cover_1080x1920.jpg", quality=95, subsampling=0)
# preview of the 3:4 profile-grid crop
img.crop((0, 320, W, 320 + 1920)).resize((540, 720), Image.LANCZOS).save(out / "grid_preview_3x4.jpg", quality=90)
print("->", out)

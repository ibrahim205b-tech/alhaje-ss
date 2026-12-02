"""Story — «باقي دقائق» (minutes before the 8:00 PM reel). v5 identity,
same layout as the two-hours story so the sequence reads as one countdown."""
import numpy as np
from PIL import Image, ImageDraw

import film5 as F

F.load()
W, H = F.W, F.H
P = F.PL["selfie"]
cv = Image.new("RGBA", (W, H), F.BLACK + (255,))
cv.paste(Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), P["bgm"], 0.22))
d = ImageDraw.Draw(cv)


def center(txt, f, sz, col, cy, cx=W / 2):
    im, pad = F.word_img(txt, f, sz, col)
    cv.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


center("قرّبنا…", F.K_B, 76, F.RED, 700)
d.rectangle((W / 2 - 60, 790, W / 2 + 60, 802), fill=F.RED)

center("باقي", F.K_BLACK, 200, F.WHITE, 990)
center("دقائق", F.K_BLACK, 420, F.RED, 1420)

# timeline almost complete: the white "now" dot right next to 8:00
y = 1820
x_start, x_rel = W - 380, 380
x_now = x_rel + 150
d.rectangle((x_rel, y - 5, x_start, y + 5), fill=(255, 255, 255, 255))
d.rectangle((x_rel, y - 7, x_now, y + 7), fill=F.RED)
d.ellipse((x_now - 26, y - 26, x_now + 26, y + 26), fill=F.WHITE)
d.ellipse((x_rel - 40, y - 40, x_rel + 40, y + 40), fill=F.RED)
center("8:00 بالليل", F.K_BLACK, 84, F.RED, y + 125, x_rel + 110)

center("وينزل فيديو رقية", F.K_XB, 116, F.WHITE, 2330)
center("خلّكم قريبين… وشاركوه أول ما ينزل", F.K_XB, 104, F.RED, 2490)
center("أول ساعة بعد النشر تفرق هواية", F.K_M, 66, (190, 190, 190), 2680)

center("رقية تنتظر وقفتكم", F.K_BLACK, 100, F.WHITE, 2960)

arr = np.asarray(cv.convert("RGB")).astype(np.float32) * F.VIG + F.GRAIN[0]
out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
out.save(F.OUT / "Ruqayya_Story_minutes_2160x3840.png", optimize=True)
out.resize((540, 960), Image.LANCZOS).save(F.OUT / "story_min_preview.jpg", quality=90)
print("->", out.size)

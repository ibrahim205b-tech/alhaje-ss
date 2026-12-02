"""Story — the reel is out: ask people to share it. v5 identity. 2160x3840."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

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


center("نزل الفيديو", F.K_B, 76, F.RED, 620)
d.rectangle((W / 2 - 60, 710, W / 2 + 60, 722), fill=F.RED)

# her photo as the video frame (monochrome) with a play mark in the corner
src = P["m"]
dh = 1080
dw = int(src.width * dh / src.height)
ph = src.resize((dw, dh), Image.LANCZOS).convert("RGBA")
m = Image.new("L", ph.size, 0)
ImageDraw.Draw(m).rounded_rectangle((0, 0, dw - 1, dh - 1), 36, fill=255)
ph.putalpha(m)
sh = Image.new("RGBA", (dw + 160, dh + 160), (0, 0, 0, 0))
sm = Image.new("L", sh.size, 0)
ImageDraw.Draw(sm).rounded_rectangle((80, 110, 80 + dw, 110 + dh), 36, fill=255)
sh.putalpha(sm.filter(ImageFilter.GaussianBlur(40)).point(lambda v: int(v * 0.75)))
px, py = (W - dw) // 2, 800
cv.alpha_composite(sh, (px - 80, py - 60))
cv.alpha_composite(ph, (px, py))
R = 80
pm = Image.new("RGBA", (2 * R + 4, 2 * R + 4), (0, 0, 0, 0))
pd = ImageDraw.Draw(pm)
pd.ellipse((2, 2, 2 * R + 2, 2 * R + 2), fill=F.RED + (245,))
c0 = R + 2
pd.polygon([(c0 - 24, c0 - 38), (c0 - 24, c0 + 38), (c0 + 42, c0)], fill=(255, 255, 255, 255))
cv.alpha_composite(pm, (px + 40, py + dh - 2 * R - 44))

# message
center("شاركوا فيديو رقية", F.K_BLACK, 150, F.WHITE, 2090)
center("بستوريكم الآن", F.K_BLACK, 170, F.RED, 2280)
center("كل مشاركة توصل قصتها لناس جديدة…", F.K_XB, 84, F.WHITE, 2530)
center("ويمكن وحدة منهم تكون السبب بعلاجها", F.K_XB, 84, F.WHITE, 2650)
center("اضغط على زر المشاركة بالفيديو، واختار «أضف إلى قصتك»", F.K_M, 58, (185, 185, 185), 2830)

center("يمكن إنتَ تصير السبب…", F.K_BLACK, 100, F.RED, 3040)

arr = np.asarray(cv.convert("RGB")).astype(np.float32) * F.VIG + F.GRAIN[0]
out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
out.save(F.OUT / "Ruqayya_Story_ShareNow_2160x3840.png", optimize=True)
out.resize((540, 960), Image.LANCZOS).save(F.OUT / "story_share_preview.jpg", quality=90)
print("->", out.size)

"""Story — announce tonight's reel at 8:00 PM. Same identity as film v5.
Native 2160x3840 PNG; content inside the Story safe area (y 560–3160)."""
import numpy as np
from PIL import Image, ImageDraw

import film5 as F

F.load()
W, H = F.W, F.H
P = F.PL["selfie"]
cv = Image.new("RGBA", (W, H), F.BLACK + (255,))
cv.paste(Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), P["bgm"], 0.22))
d = ImageDraw.Draw(cv)


def center(txt, f, sz, col, cy):
    im, pad = F.word_img(txt, f, sz, col)
    cv.alpha_composite(im, (int((W - im.width) / 2), int(cy - im.height / 2)))
    return im.width - 2 * pad


# label
w = center("استغاثة إنسانية — كربلاء", F.K_B, 76, F.RED, 700)
d.rectangle((W / 2 - 60, 790, W / 2 + 60, 802), fill=F.RED)

# the time — hero
center("الليلة الساعة", F.K_BLACK, 150, F.WHITE, 1040)
t_img, tp = F.word_img("8:00", F.K_BLACK, 620, F.WHITE)
cv.alpha_composite(t_img, (int((W - t_img.width) / 2), int(1560 - t_img.height / 2)))
center("مساءً", F.K_BLACK, 190, F.RED, 2000)

# progress-style rule (like a video timeline), small and quiet
y = 2200
d.rectangle((360, y, W - 360, y + 10), fill=(255, 255, 255, 60))
d.rectangle((W - 360 - 520, y, W - 360, y + 10), fill=F.RED)          # RTL: fills from the right
d.ellipse((W - 360 - 520 - 22, y - 17, W - 360 - 520 + 22, y + 27), fill=F.RED)

# message
center("راح ننشر ريلز جديد", F.K_XB, 110, F.WHITE, 2420)
center("يحكي قصة رقية بالكامل", F.K_XB, 110, F.WHITE, 2570)
center("تابعونا… وشاركوه حتى يوصل لأكبر عدد من الناس", F.K_M, 64, (190, 190, 190), 2760)

# teaser from the reel's hook
center("يمكن إنتَ تصير السبب…", F.K_BLACK, 104, F.RED, 3020)

arr = np.asarray(cv.convert("RGB")).astype(np.float32) * F.VIG + F.GRAIN[0]
out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
out.save(F.OUT / "Ruqayya_Story_8PM_2160x3840.png", optimize=True)
out.resize((540, 960), Image.LANCZOS).save(F.OUT / "story_8pm_preview.jpg", quality=90)
print("->", out.size)

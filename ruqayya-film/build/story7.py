"""Story — «in two hours» (posted at 6:00 PM for the 8:00 PM reel). v5 identity.
Native 2160x3840 PNG; content inside the Story safe area."""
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


center("استغاثة إنسانية — كربلاء", F.K_B, 76, F.RED, 700)
d.rectangle((W / 2 - 60, 790, W / 2 + 60, 802), fill=F.RED)

# hero
center("بعد", F.K_BLACK, 200, F.WHITE, 1060)
center("ساعتين", F.K_BLACK, 400, F.WHITE, 1420)

# timeline: now (6:00, right) → release (8:00, left), RTL
y = 1820
x_now, x_rel = W - 380, 380
d.rectangle((x_rel, y - 5, x_now, y + 5), fill=(255, 255, 255, 255))
d.ellipse((x_now - 26, y - 26, x_now + 26, y + 26), fill=F.WHITE)
d.ellipse((x_rel - 40, y - 40, x_rel + 40, y + 40), fill=F.RED)
center("الآن 6:00", F.K_M, 66, (200, 200, 200), y + 120, x_now - 60)
center("8:00 مساءً", F.K_BLACK, 84, F.RED, y + 125, x_rel + 90)

# message
center("راح ننشر فيديو رقية", F.K_XB, 116, F.WHITE, 2330)
center("ونتمنى منكم تشاركون المنشور", F.K_XB, 116, F.RED, 2490)
center("مشاركتك ممكن توصله لشخص يگدر يساعد", F.K_M, 66, (190, 190, 190), 2680)

center("يمكن إنتَ تصير السبب…", F.K_BLACK, 100, F.WHITE, 2960)

arr = np.asarray(cv.convert("RGB")).astype(np.float32) * F.VIG + F.GRAIN[0]
out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
out.save(F.OUT / "Ruqayya_Story_2hours_2160x3840.png", optimize=True)
out.resize((540, 960), Image.LANCZOS).save(F.OUT / "story_2h_preview.jpg", quality=90)
print("->", out.size)

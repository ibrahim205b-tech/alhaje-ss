"""Story — how to react (same identity as the 9 PM story). Native 2160x3840 PNG.
The six reaction emojis are cut from the client's own iPhone screenshot."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FD = ROOT / "assets" / "fonts"
EM = ROOT / "assets" / "story_emoji"
OUT = ROOT / "output" / "story"
W, H = 2160, 3840
PAPER = np.array([245, 239, 229], np.float32)
PAPER_E = np.array([232, 223, 208], np.float32)
NAVY = (19, 37, 74)
NAVY_SOFT = (74, 88, 118)
TERRA = (196, 96, 58)
rng = np.random.default_rng(4)


def font(n, s):
    return ImageFont.truetype(str(FD / n), s, layout_engine=ImageFont.Layout.RAQM)


def tl(s, f, fill):
    d = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    l, t, r, b = d.textbbox((0, 0), s, font=f, direction="rtl", language="ar")
    img = Image.new("RGBA", (r - l + 20, b - t + 20), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((10 - l, 10 - t), s, font=f, fill=fill + (255,), direction="rtl", language="ar")
    return img


def cput(cv, img, cy, cx=W / 2):
    cv.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2)))


def rput(cv, img, cy, rx):
    cv.alpha_composite(img, (int(rx - img.width), int(cy - img.height / 2)))


# paper (same as the 9 PM story)
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
d = np.sqrt(((x - W / 2) / (W * 0.9)) ** 2 + ((y - H * 0.42) / (H * 0.7)) ** 2)
k = np.clip(d, 0, 1)[..., None] ** 1.4
bg = PAPER * (1 - k) + PAPER_E * k
fib = rng.normal(0, 1, (H // 3, W // 3)).astype(np.float32)
fib = np.asarray(Image.fromarray(np.clip(fib * 30 + 128, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
                 .filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32)
bg += ((fib - 128) / 30 * 2.4)[..., None]
cv = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert("RGBA")
dr = ImageDraw.Draw(cv)
dr.rectangle((120, 120, W - 120, H - 120), outline=NAVY + (60,), width=3)

# headline
cput(cv, tl("تفاعلك بالإيموجي", font("Almarai-ExtraBold.ttf", 150), NAVY), 720)
cput(cv, tl("يوصّل قصة رقية", font("Almarai-ExtraBold.ttf", 150), TERRA), 900)
cput(cv, tl("لعدد أكبر من الناس", font("Almarai-ExtraBold.ttf", 150), NAVY), 1080)
dr.line((W / 2 - 90, 1230, W / 2 + 90, 1230), fill=TERRA + (255,), width=6)
cput(cv, tl("كل تفاعل منك يساعد القصة توصل لناس أكثر،", font("Almarai-Regular.ttf", 66), NAVY_SOFT), 1340)
cput(cv, tl("وممكن توصل لشخص يقدر يساعد رقية", font("Almarai-Regular.ttf", 66), NAVY_SOFT), 1435)

# emoji panel (from the client's iPhone screenshot)
px0, py0, px1, py1 = 300, 1590, W - 300, 2290
panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(panel).rounded_rectangle((px0, py0, px1, py1), 70, fill=(255, 255, 255, 150), outline=NAVY + (40,), width=3)
cv.alpha_composite(panel)
names = [["love", "wow", "joy"], ["fire", "clap", "sad"]]      # RTL reading order matches the phone grid
cols = [px1 - 260, (px0 + px1) / 2, px0 + 260]
rows = [py0 + 190, py1 - 190]
for r, row in enumerate(names):
    for c, nm in enumerate(row):
        e = Image.open(EM / f"{nm}.png").convert("RGBA")
        s = 230 / max(e.size)
        e = e.resize((int(e.width * s), int(e.height * s)), Image.LANCZOS)
        cput(cv, e, rows[r], cols[c])

# steps
rx = W - 330
steps = [("1", "اضغط على «إرسال رسالة» أسفل القصة"),
         ("2", "اختر أي إيموجي من هذي الإيموجيات"),
         ("3", "وأعد نشر القصة عندك")]
fy = 2470
for num, s in steps:
    badge = Image.new("RGBA", (110, 110), (0, 0, 0, 0))
    ImageDraw.Draw(badge).ellipse((0, 0, 109, 109), fill=TERRA + (255,))
    n = tl(num, font("Almarai-ExtraBold.ttf", 62), (255, 255, 255))
    badge.alpha_composite(n, ((110 - n.width) // 2, (110 - n.height) // 2 + 2))
    cv.alpha_composite(badge, (rx - 110, int(fy - 55)))
    rput(cv, tl(s, font("Almarai-Bold.ttf", 70), NAVY), fy, rx - 150)
    fy += 160

# closing line
cput(cv, tl("تفاعل بسيط منك… ممكن يكون أمل كبير لرقية", font("Almarai-ExtraBold.ttf", 78), TERRA), 3020)

img = cv.convert("RGB")
img.save(OUT / "Ruqayya_Story_React_2160x3840.png", optimize=True)
img.resize((540, 960), Image.LANCZOS).save(OUT / "preview_react.jpg", quality=90)
print("->", OUT / "Ruqayya_Story_React_2160x3840.png", img.size)

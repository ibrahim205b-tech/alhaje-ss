"""Story — invite people to share the video. Same identity as the other stories.
Native 2160x3840 PNG (no upscaling of the canvas)."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FD = ROOT / "assets" / "fonts"
PH = ROOT / "assets" / "photos"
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


# paper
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

# verse
cput(cv, tl("﴿ وَمَنْ أَحْيَاهَا فَكَأَنَّمَا أَحْيَا النَّاسَ جَمِيعًا ﴾", font("Amiri-Regular.ttf", 84), NAVY), 590)
cput(cv, tl("سورة المائدة — الآية ٣٢", font("Almarai-Regular.ttf", 44), NAVY_SOFT), 705)

# headline
cput(cv, tl("شارك فيديو رقية", font("Almarai-ExtraBold.ttf", 176), NAVY), 900)
cput(cv, tl("وخلّي قصتها توصل لأكبر عدد من الناس", font("Almarai-ExtraBold.ttf", 92), TERRA), 1080)

# photo plate (her real photo, unaltered) with a play mark
src = Image.open(PH / "selfie.png").convert("RGB")
bw, bh = 860, 1100
s = min(bw / src.width, bh / src.height)
ph = src.resize((int(src.width * s), int(src.height * s)), Image.LANCZOS).convert("RGBA")
pcx, pcy = W / 2, 1800
lay = Image.new("RGBA", (ph.width + 160, ph.height + 160), (0, 0, 0, 0))
sh = Image.new("L", lay.size, 0)
ImageDraw.Draw(sh).rounded_rectangle((80, 104, 80 + ph.width, 104 + ph.height), 40, fill=255)
blk = Image.new("RGBA", lay.size, (0, 0, 0, 0))
blk.putalpha(sh.filter(ImageFilter.GaussianBlur(36)).point(lambda v: int(v * 0.45)))
lay.alpha_composite(blk)
m = Image.new("L", ph.size, 0)
ImageDraw.Draw(m).rounded_rectangle((0, 0, ph.width - 1, ph.height - 1), 40, fill=255)
ph.putalpha(m)
lay.alpha_composite(ph, (80, 80))
# play mark
R = 78
pm = Image.new("RGBA", (2 * R + 4, 2 * R + 4), (0, 0, 0, 0))
pmd = ImageDraw.Draw(pm)
pmd.ellipse((2, 2, 2 * R + 2, 2 * R + 2), fill=TERRA + (235,))
cx0 = R + 2
pmd.polygon([(cx0 - 24, cx0 - 37), (cx0 - 24, cx0 + 37), (cx0 + 40, cx0)], fill=(255, 255, 255, 255))
lay.alpha_composite(pm, (80 + 40, 80 + ph.height - 2 * R - 44))   # bottom corner, clear of her
cv.alpha_composite(lay, (int(pcx - lay.width / 2), int(pcy - lay.height / 2)))

# steps
rx = W - 360
steps = [("1", "افتح الفيديو من صفحتي"),
         ("2", "اضغط على أيقونة المشاركة"),
         ("3", "أضفه لستوريك أو أرسله لأصدقائك")]
fy = 2520
for num, st in steps:
    badge = Image.new("RGBA", (104, 104), (0, 0, 0, 0))
    ImageDraw.Draw(badge).ellipse((0, 0, 103, 103), fill=TERRA + (255,))
    n = tl(num, font("Almarai-ExtraBold.ttf", 58), (255, 255, 255))
    badge.alpha_composite(n, ((104 - n.width) // 2, (104 - n.height) // 2 + 2))
    cv.alpha_composite(badge, (rx - 104, int(fy - 52)))
    rput(cv, tl(st, font("Almarai-Bold.ttf", 68), NAVY), fy, rx - 140)
    fy += 140

# empty box for the post / link sticker
bx0, by0, bx1, by1 = int(W / 2 - 440), 2880, int(W / 2 + 440), 3040
dash, gp, wd = 34, 20, 5
for xx in range(bx0 + 30, bx1 - 30, dash + gp):
    dr.line((xx, by0, min(xx + dash, bx1 - 30), by0), fill=NAVY + (200,), width=wd)
    dr.line((xx, by1, min(xx + dash, bx1 - 30), by1), fill=NAVY + (200,), width=wd)
for yy in range(by0 + 30, by1 - 30, dash + gp):
    dr.line((bx0, yy, bx0, min(yy + dash, by1 - 30)), fill=NAVY + (200,), width=wd)
    dr.line((bx1, yy, bx1, min(yy + dash, by1 - 30)), fill=NAVY + (200,), width=wd)
for (ax, ay, st) in ((bx0, by0, 180), (bx1 - 60, by0, 270), (bx0, by1 - 60, 90), (bx1 - 60, by1 - 60, 0)):
    dr.arc((ax, ay, ax + 60, ay + 60), start=st, end=st + 90, fill=NAVY + (200,), width=wd)
cput(cv, tl("كل مشاركة… فرصة جديدة لرقية", font("Almarai-ExtraBold.ttf", 76), TERRA), 3125)

img = cv.convert("RGB")
img.save(OUT / "Ruqayya_Story_Share_2160x3840.png", optimize=True)
img.resize((540, 960), Image.LANCZOS).save(OUT / "preview_share.jpg", quality=90)
print("->", OUT / "Ruqayya_Story_Share_2160x3840.png", img.size)

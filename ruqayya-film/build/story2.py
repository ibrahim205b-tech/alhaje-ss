"""Instagram Story v2 — radically new direction: light editorial poster.
Ivory paper, deep navy type, one terracotta accent, a clock-face ring around
the hour. Quranic verse on solidarity at the top. Native 2160x3840 PNG.
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FD = ROOT / "assets" / "fonts"
OUT = ROOT / "output" / "story"
OUT.mkdir(parents=True, exist_ok=True)
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

W, H = 2160, 3840
PAPER = np.array([245, 239, 229], np.float32)
PAPER_E = np.array([232, 223, 208], np.float32)
NAVY = (19, 37, 74)
NAVY_SOFT = (74, 88, 118)
TERRA = (196, 96, 58)
rng = np.random.default_rng(4)


def font(name, size):
    return ImageFont.truetype(str(FD / name), size, layout_engine=ImageFont.Layout.RAQM)


def tl(s, f, fill):
    d = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    l, t, r, b = d.textbbox((0, 0), s, font=f, direction="rtl", language="ar")
    img = Image.new("RGBA", (r - l + 20, b - t + 20), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((10 - l, 10 - t), s, font=f, fill=fill + (255,), direction="rtl", language="ar")
    return img


def cput(cv, img, cy, cx=W / 2):
    cv.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2)))


# ---------------------------------------------------------------- paper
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

# thin inner frame — editorial poster
m = 120
dr.rectangle((m, m, W - m, H - m), outline=NAVY + (60,), width=3)

# ---------------------------------------------------------------- verse (top)
v = tl("﴿ وَتَعَاوَنُوا عَلَى الْبِرِّ وَالتَّقْوَى ﴾", font("Amiri-Regular.ttf", 96), NAVY)
cput(cv, v, 600)
ref = tl("سورة المائدة — الآية ٢", font("Almarai-Regular.ttf", 46), NAVY_SOFT)
cput(cv, ref, 720)

# ---------------------------------------------------------------- the hour: clock-face ring
cx, cy, R = W / 2, 1470, 430
ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
rd = ImageDraw.Draw(ring)
rd.ellipse((cx - R, cy - R, cx + R, cy + R), outline=NAVY + (255,), width=8)
for i in range(60):                                   # minute ticks, hour ticks heavier
    a = math.radians(i * 6)
    big = i % 5 == 0
    r0, r1 = R - (52 if big else 26), R - 12
    w = 8 if big else 3
    col = NAVY + (255 if big else 120,)
    rd.line((cx + r0 * math.sin(a), cy - r0 * math.cos(a), cx + r1 * math.sin(a), cy - r1 * math.cos(a)), fill=col, width=w)
# the 9 o'clock arc highlighted in terracotta (from 9 up to 12)
rd.arc((cx - R - 34, cy - R - 34, cx + R + 34, cy + R + 34), start=180, end=270, fill=TERRA + (255,), width=14)
dot_a = math.radians(-90)                             # 9 o'clock position
rd.ellipse((cx + (R + 34) * math.sin(dot_a) - 20, cy - (R + 34) * math.cos(dot_a) - 20,
            cx + (R + 34) * math.sin(dot_a) + 20, cy - (R + 34) * math.cos(dot_a) + 20), fill=TERRA + (255,))
cv.alpha_composite(ring)

# «اليوم الساعة 10 مساءً» — «اليوم الساعة» above the dial, «10» inside, «مساءً» under it
cput(cv, tl("اليوم الساعة", font("Almarai-ExtraBold.ttf", 140), NAVY), 900)
n10 = tl("9", font("Almarai-ExtraBold.ttf", 560), TERRA)
cput(cv, n10, cy - 50)
cput(cv, tl("مساءً", font("Almarai-ExtraBold.ttf", 130), NAVY), cy + 250)

# ---------------------------------------------------------------- announcement
cput(cv, tl("راح ننشر فيديو جديد", font("Almarai-ExtraBold.ttf", 128), NAVY), 2080)
rq = tl("عن حالة رقية", font("Almarai-ExtraBold.ttf", 128), TERRA)
cput(cv, rq, 2240)

# short terracotta rule
dr.line((W / 2 - 90, 2370, W / 2 + 90, 2370), fill=TERRA + (255,), width=6)

# ---------------------------------------------------------------- call to action
fc = font("Almarai-Bold.ttf", 80)
cput(cv, tl("نرجو منكم إعادة نشر القصة", fc, NAVY), 2470)
cput(cv, tl("والتفاعل وياها باستخدام", fc, NAVY), 2575)
c3 = tl("الإيموجيات الموجودة", fc, NAVY)
ef = ImageFont.truetype(EMOJI, 109, layout_engine=ImageFont.Layout.RAQM)
em = Image.new("RGBA", (300, 150), (0, 0, 0, 0))
ImageDraw.Draw(em).text((8, 8), "🙏🏻❤️", font=ef, embedded_color=True)   # LTR draw → ❤️ next to the text in RTL
em = em.crop(em.getbbox())
eh = 86
em = em.resize((int(em.width * eh / em.height), eh), Image.LANCZOS)
gap = 24
tw = c3.width + gap + em.width
xr = (W + tw) / 2
cput(cv, c3, 2680)                                # centred like the lines above
# emojis removed: space kept on the left of the line for the native iOS emoji (added in Instagram)

# ---------------------------------------------------------------- empty link-sticker box (dashed navy)
bx0, by0, bx1, by1 = int(W / 2 - 460), 2800, int(W / 2 + 460), 2980
dash, gapd, wd = 34, 20, 5
for xx in range(bx0 + 30, bx1 - 30, dash + gapd):
    dr.line((xx, by0, min(xx + dash, bx1 - 30), by0), fill=NAVY + (200,), width=wd)
    dr.line((xx, by1, min(xx + dash, bx1 - 30), by1), fill=NAVY + (200,), width=wd)
for yy in range(by0 + 30, by1 - 30, dash + gapd):
    dr.line((bx0, yy, bx0, min(yy + dash, by1 - 30)), fill=NAVY + (200,), width=wd)
    dr.line((bx1, yy, bx1, min(yy + dash, by1 - 30)), fill=NAVY + (200,), width=wd)
for (ax, ay, st) in ((bx0, by0, 180), (bx1 - 60, by0, 270), (bx0, by1 - 60, 90), (bx1 - 60, by1 - 60, 0)):
    dr.arc((ax, ay, ax + 60, ay + 60), start=st, end=st + 90, fill=NAVY + (200,), width=wd)
cput(cv, tl("الي يحب يتطلع عن الحالة بالكامل", font("Almarai-Bold.ttf", 72), NAVY_SOFT), 3060)

img = cv.convert("RGB")
img.save(OUT / "Ruqayya_Story_9PM_2160x3840.png", optimize=True)
img.resize((540, 960), Image.LANCZOS).save(OUT / "preview_v2.jpg", quality=90)
print("->", OUT / "Ruqayya_Story_9PM_2160x3840.png", img.size)

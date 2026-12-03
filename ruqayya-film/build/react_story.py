"""Story: ask followers to react with emojis or reply with a dot, to push Ruqayya's story to more people.
2160x3840, same identity as the 8:00 announcement (navy, gold, light beam, blurred selfie atmosphere)."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.argv = [sys.argv[0]]
SRC_C2 = (Path(__file__).parent / "carousel2.py").read_text()
exec(SRC_C2[:SRC_C2.index("# ======================================================================= panorama")])

W, H = 2160, 3840
OUT = ROOT / "output" / "v7"
SAFE = (440, 3420)
CX = W // 2
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109, layout_engine=ImageFont.Layout.BASIC)


def emoji(ch, size):
    im = Image.new("RGBA", (260, 260), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((130, 130), ch, font=EMO, embedded_color=True, anchor="mm")
    im = im.crop(im.getbbox())
    k = size / max(im.size)
    return im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)


# ---------------------------------------------------------------- background
sel = Image.open(PH / "selfie.png").convert("RGB")
bgp, _, _, _ = cover(Image.fromarray(grade(sel, expo=0.8, sat=0.5)), W, H, fy=0.3)
cv = Image.blend(bgp.filter(ImageFilter.GaussianBlur(50)), Image.new("RGB", (W, H), NAVY), 0.88).convert("RGBA")
yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4
u = (xx - CX) + (yy - 1400) * 0.15
lightf = (np.exp(-(u / 650) ** 2) * np.clip(1.15 - yy / 2600, 0, 1) ** 1.6 * 0.24)[..., None] * np.array([255, 205, 140], np.float32)
L = np.asarray(Image.fromarray(np.clip(lightf, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)).astype(np.float32)
a = np.asarray(cv.convert("RGB")).astype(np.float32)
cv = Image.fromarray((255 - (255 - a) * (1 - L / 255)).astype(np.uint8)).convert("RGBA")


def eyebrow(txt, y, size=58, col=GOLD_L, gap=40, ln=170):
    yb, l, r = put(cv, txt, "m", size, col, y, CX, align="c", shadow=0.5)
    mid = (y + yb) / 2 + 4
    dd = ImageDraw.Draw(cv)
    for x0, x1, dot in ((r + gap, r + gap + ln, r + gap + ln), (l - gap - ln, l - gap, l - gap - ln)):
        dd.line((x0, mid, x1, mid), fill=GOLD, width=3)
        dd.ellipse((dot - 6, mid - 6, dot + 6, mid + 6), fill=GOLD)
    return yb


def glass(x0, y0, x1, y1, r=70):
    m = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), r, fill=255)
    drop_shadow(cv, m, x0, y0, blur=50, off=(0, 40), strength=0.6)
    crop = cv.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(30))
    crop = Image.blend(crop.convert("RGB"), Image.new("RGB", crop.size, (40, 56, 96)), 0.35).convert("RGBA")
    crop.putalpha(m)
    cv.alpha_composite(crop, (x0, y0))
    ImageDraw.Draw(cv).rounded_rectangle((x0, y0, x1, y1), r, outline=GOLD + (170,), width=3)


def badge(n, x, y):
    ImageDraw.Draw(cv).ellipse((x - 62, y - 62, x + 62, y + 62), fill=GOLD)
    im, p = text_img(n, "x", 80, NAVY_D)
    cv.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2 + 6)))


# ---------------------------------------------------------------- headline
# (campaign label removed at the user's request)
y, _, _ = put(cv, "ساعدونا نوصّل قصة رقية", "t", 175, "gold", 620, CX, align="c")
y, _, _ = put(cv, "لأكبر عدد من الناس", "b", 92, WHITE, y + 50, CX, align="c", shadow=0.5)

# ---------------------------------------------------------------- option 1: emojis
M = 200
c1 = (M, y + 180, W - M, y + 180 + 700)
glass(*c1)
badge("1", c1[2] - 110, c1[1] + 120)
put(cv, "تفاعلوا ويا الستوري بالإيموجيات", "x", 84, WHITE, c1[1] + 78, c1[2] - 210, align="r", shadow=0.4)
row = ["hearteyes", "fire", "cry"]          # the user's own emoji images
es, gap = 270, 170
tot = len(row) * es + (len(row) - 1) * gap
ex = CX + tot // 2 - es
ey = c1[1] + 300
for ch in row:                                   # RTL order: first emoji on the right
    im = Image.open(ROOT / "assets" / "emoji" / f"{ch}.png").convert("RGBA")
    k = es / max(im.size)
    im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    gl = Image.new("RGBA", (im.width + 160, im.height + 160), GOLD + (0,))
    ga = Image.new("L", gl.size, 0)
    ga.paste(im.getchannel("A"), (80, 80))
    gl.putalpha(ga.filter(ImageFilter.GaussianBlur(34)).point(lambda v: int(v * 0.40)))
    cv.alpha_composite(gl, (ex + (es - im.width) // 2 - 80, ey + (es - im.height) // 2 - 80))
    cv.alpha_composite(im, (ex + (es - im.width) // 2, ey + (es - im.height) // 2))
    ex -= es + gap

# ---------------------------------------------------------------- "or"
oy = c1[3] + 90
yb, l, r = put(cv, "أو", "b", 80, GOLD_L, oy, CX, align="c", shadow=0)
mid = (oy + yb) / 2 + 6
d = ImageDraw.Draw(cv)
d.line((r + 50, mid, r + 450, mid), fill=GOLD + (200,), width=3)
d.line((l - 450, mid, l - 50, mid), fill=GOLD + (200,), width=3)

# ---------------------------------------------------------------- option 2: reply with a dot
c2 = (M, yb + 90, W - M, yb + 90 + 700)
glass(*c2)
badge("2", c2[2] - 110, c2[1] + 120)
put(cv, "ردّوا على الستوري بنقطة", "x", 84, WHITE, c2[1] + 78, c2[2] - 210, align="r", shadow=0.4)
# a generic reply field with a single typed dot and a send button
fx0, fy0, fx1, fy1 = c2[0] + 110, c2[1] + 340, c2[2] - 110, c2[1] + 340 + 210
d = ImageDraw.Draw(cv)
d.rounded_rectangle((fx0, fy0, fx1, fy1), 105, fill=(8, 16, 38, 230), outline=SOFT + (150,), width=4)
fm = (fy0 + fy1) // 2
# the dot (right side, where Arabic typing starts) with a caret
d.ellipse((fx1 - 170 - 30, fm - 30, fx1 - 170 + 30, fm + 30), fill=GOLD_L)
gdot = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(gdot).ellipse((fx1 - 230, fm - 60, fx1 - 110, fm + 60), fill=GOLD + (160,))
cv.alpha_composite(gdot.filter(ImageFilter.GaussianBlur(30)))
d = ImageDraw.Draw(cv)
d.ellipse((fx1 - 200, fm - 30, fx1 - 140, fm + 30), fill=GOLD_L)
d.line((fx1 - 245, fm - 60, fx1 - 245, fm + 60), fill=SOFT, width=6)
# send button on the left
sx = fx0 + 105
d.ellipse((sx - 78, fm - 78, sx + 78, fm + 78), fill=GOLD)
d.polygon([(sx - 44, fm), (sx + 38, fm - 42), (sx + 20, fm), (sx + 38, fm + 42)], fill=NAVY_D)   # send arrow (points left, RTL)
d.ellipse((sx - 78, fm - 78, sx + 78, fm + 78), outline=GOLD_L, width=4)
BOX.append((0, fx0, fy0, fx1, fy1, "field"))

# ---------------------------------------------------------------- footer
y, _, _ = put(cv, "كل تفاعل منكم يوصّل القصة لناس أكثر", "b", 76, WHITE, c2[3] + 160, CX, align="c", shadow=0.5)
y, _, _ = put(cv, "ويمكن يوصلها للشخص اللي يكدر يساعدها", "m", 64, GOLD_L, y + 40, CX, align="c", shadow=0.4)
BOTTOM = y

for b in BOX:
    assert 0 < b[1] and b[3] < W, b
    assert SAFE[0] <= b[2] and b[4] <= SAFE[1], ("outside safe area", b)
for i in range(len(BOX)):
    for j in range(i + 1, len(BOX)):
        A, B = BOX[i], BOX[j]
        assert A[4] <= B[2] or B[4] <= A[2] or A[3] <= B[1] or B[3] <= A[1], ("overlap", A[5], B[5])
print("bottom", BOTTOM)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vig = 1 - 0.28 * np.clip(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.42) / (H * 0.62)) ** 2, 0, 1)
arr = np.asarray(cv.convert("RGB")).astype(np.float32) * vig[..., None]
arr += np.random.default_rng(13).normal(0, 2.0, arr.shape)
out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
out.save(OUT / "Ruqayya_react_story_2160x3840.png", optimize=True)
out.save(OUT / "Ruqayya_react_story_4K_2160x3840.jpg", quality=100, subsampling=0)
out.resize((1080, 1920), Image.LANCZOS).save(OUT / "Ruqayya_react_story_1080x1920.jpg", quality=95)

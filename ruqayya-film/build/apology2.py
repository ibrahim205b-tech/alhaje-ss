"""Apology story v2 — cinematic: the two of them in the dark, a gold padlock opening in a burst of light
(the account is back), monumental 'نعتذر منكم', and a gold banner. 2160x3840."""
import math
from pathlib import Path

_S = (Path(__file__).parent / "react_story.py").read_text()
exec(_S[:_S.index("# ---------------------------------------------------------------- background")])

rng = np.random.default_rng(23)
LX, LY = CX, 1560                                  # lock centre

# ---------------------------------------------------------------- base: deep navy
yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4
r = np.sqrt(((xx - CX) / W) ** 2 + ((yy - LY) / (H * 0.7)) ** 2)
k = np.clip(r * 1.4, 0, 1)[..., None]
base = np.array([16, 32, 72], np.float32) * (1 - k) + np.array([3, 7, 18], np.float32) * k
cv = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).convert("RGBA")

# ---------------------------------------------------------------- the two of them, in the dark above the lock
sel = Image.open(PH / "selfie.png").convert("RGB")
fga = np.asarray(Image.open(A7 / "selfie_fg.png")).copy()
ey_ = np.arange(sel.height, dtype=np.float32)
edge = np.interp(ey_, [0, 560, 575, 610, 700, 800, 875, 975, 1150], [645, 645, 652, 717, 747, 772, 789, 794, 772])
fga[..., 3] = (fga[..., 3] * np.clip((edge[:, None] + 3 - np.arange(sel.width)[None, :]) / 3, 0, 1)).astype(np.uint8)
s = W * 1.0 / sel.width
pw, ph = int(sel.width * s), int(sel.height * s)
py = 150
fg = np.asarray(Image.fromarray(fga[..., :3]).resize((pw, ph), Image.LANCZOS)).astype(np.float32) / 255
lum = (fg * [0.2126, 0.7152, 0.0722]).sum(2, keepdims=True)
duo = (np.array([8, 18, 46], np.float32) * (1 - lum) + np.array([236, 206, 150], np.float32) * lum) * 0.9
fgim = Image.fromarray(np.clip(duo, 0, 255).astype(np.uint8)).convert("RGBA")
fa = np.asarray(Image.fromarray(fga[..., 3]).resize((pw, ph), Image.LANCZOS)).astype(np.float32)
fade = np.clip((py + 1500 - (np.arange(ph) + py)) / 700, 0, 1)[:, None] * np.clip((np.arange(ph) + py - 250) / 400, 0, 1)[:, None]
fgim.putalpha(Image.fromarray((fa * fade * 0.62).astype(np.uint8)))
# (photo layer dropped: the faint figures read as ghosts behind the lock)

# ---------------------------------------------------------------- light: shaft from above + radial burst from the lock
L = np.zeros((H // 4, W // 4), np.float32)
u = (xx - CX)
L += np.exp(-(u / 300) ** 2) * np.clip(1 - np.abs(yy - LY * 0.6) / 1700, 0, 1) * 0.35
ang = np.arctan2(yy - LY, xx - LX)
rad = np.sqrt((xx - LX) ** 2 + (yy - LY) ** 2)
rays = (0.5 + 0.5 * np.cos(ang * 18)) ** 6 * 0.75 + (0.5 + 0.5 * np.cos(ang * 7 + 1.3)) ** 10 * 0.5
L += rays * np.exp(-rad / 620) * 0.62
L += np.exp(-(rad / 380) ** 2) * 0.9
Lim = Image.fromarray(np.clip(L * 255, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(10))
Lf = np.asarray(Lim).astype(np.float32)[..., None] / 255 * np.array([255, 196, 120], np.float32) / 255
a = np.asarray(cv.convert("RGB")).astype(np.float32)
cv = Image.fromarray(np.clip(255 - (255 - a) * (1 - Lf * 0.9), 0, 255).astype(np.uint8)).convert("RGBA")

# ---------------------------------------------------------------- dust / bokeh particles
dust = Image.new("RGBA", (W, H), (0, 0, 0, 0))
dd = ImageDraw.Draw(dust)
for _ in range(260):
    x = rng.normal(CX, 520)
    y = rng.uniform(300, 2700)
    rr = rng.choice([3, 4, 5, 7, 10, 16], p=[.3, .25, .2, .12, .08, .05])
    al = int(rng.uniform(60, 220) * math.exp(-abs(x - CX) / 900))
    dd.ellipse((x - rr, y - rr, x + rr, y + rr), fill=GOLD_L + (al,))
cv.alpha_composite(dust.filter(ImageFilter.GaussianBlur(2)))
cv.alpha_composite(dust.filter(ImageFilter.GaussianBlur(9)))

# ---------------------------------------------------------------- the padlock (open), drawn at 2x for crisp bevels
S2 = 2
lw, lh = 520, 1000
lk = Image.new("RGBA", (lw * S2, lh * S2), (0, 0, 0, 0))
bw, bh = 460, 360
bx0, by0 = (lw - bw) // 2, lh - bh - 20


def gold_grad(w, h, top=GOLD_L, bot=GOLD_D, mid=GOLD):
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    c = np.where(t < 0.5, np.array(top, np.float32) * (1 - t * 2) + np.array(mid, np.float32) * t * 2,
                 np.array(mid, np.float32) * (2 - t * 2) + np.array(bot, np.float32) * (t * 2 - 1))
    return Image.fromarray(np.broadcast_to(c, (h, w, 3)).astype(np.uint8)).convert("RGBA")


# shackle: lifted 150 px and the right leg out of the body = open
sh_m = Image.new("L", lk.size, 0)
d2 = ImageDraw.Draw(sh_m)
lift = 150
sx0, sx1 = (bx0 + 70) * S2, (bx0 + bw - 70) * S2
stk = 62 * S2
top = (by0 - 330 - lift) * S2
d2.arc((sx0, top, sx1, top + (sx1 - sx0)), 180, 360, fill=255, width=stk)
mid_y = top + (sx1 - sx0) // 2
d2.rectangle((sx0, mid_y, sx0 + stk, (by0 + 60) * S2), fill=255)                    # left leg into the body
d2.rectangle((sx1 - stk, mid_y, sx1, (by0 - lift + 40) * S2), fill=255)               # right leg, free
d2.rounded_rectangle((sx1 - stk, (by0 - lift + 20) * S2, sx1, (by0 - lift + 60) * S2), stk // 2, fill=255)
shk = gold_grad(lk.width, lk.height, (255, 240, 200), (150, 104, 48), (226, 186, 112))
# cylindrical shading across the bar
lk.alpha_composite(Image.composite(shk, Image.new("RGBA", lk.size, (0, 0, 0, 0)), sh_m))
hi = Image.new("L", lk.size, 0)
ImageDraw.Draw(hi).arc((sx0 + stk * 0.3, top + stk * 0.3, sx1 - stk * 0.3, top + (sx1 - sx0) - stk * 0.3), 195, 300,
                       fill=180, width=int(stk * 0.22))
lk.alpha_composite(Image.composite(Image.new("RGBA", lk.size, (255, 250, 235, 255)),
                                   Image.new("RGBA", lk.size, (0, 0, 0, 0)), hi.filter(ImageFilter.GaussianBlur(6))))
# body
body_m = Image.new("L", lk.size, 0)
ImageDraw.Draw(body_m).rounded_rectangle((bx0 * S2, by0 * S2, (bx0 + bw) * S2, (by0 + bh) * S2), 70 * S2, fill=255)
body = gold_grad(lk.width, lk.height, (255, 236, 186), (140, 96, 42), (222, 180, 104))
lk.alpha_composite(Image.composite(body, Image.new("RGBA", lk.size, (0, 0, 0, 0)), body_m))
# bevel: inner highlight on top edge, darker rim on bottom
bev = Image.new("L", lk.size, 0)
ImageDraw.Draw(bev).rounded_rectangle(((bx0 + 14) * S2, (by0 + 12) * S2, (bx0 + bw - 14) * S2, (by0 + 90) * S2), 56 * S2, fill=110)
lk.alpha_composite(Image.composite(Image.new("RGBA", lk.size, (255, 238, 190, 255)), Image.new("RGBA", lk.size, (0, 0, 0, 0)),
                                   bev.filter(ImageFilter.GaussianBlur(18))))
ImageDraw.Draw(lk).rounded_rectangle((bx0 * S2, by0 * S2, (bx0 + bw) * S2, (by0 + bh) * S2), 70 * S2,
                                     outline=(120, 80, 34, 255), width=5 * S2)
# keyhole
kx, ky = (bx0 + bw // 2) * S2, (by0 + bh // 2 - 20) * S2
ImageDraw.Draw(lk).ellipse((kx - 38 * S2, ky - 38 * S2, kx + 38 * S2, ky + 38 * S2), fill=(24, 22, 30, 255))
ImageDraw.Draw(lk).polygon([(kx - 22 * S2, ky + 10 * S2), (kx + 22 * S2, ky + 10 * S2), (kx + 14 * S2, ky + 100 * S2),
                            (kx - 14 * S2, ky + 100 * S2)], fill=(24, 22, 30, 255))
lk = lk.resize((lw, lh), Image.LANCZOS)
la = lk.getchannel("A")
lx0, ly0 = LX - lw // 2, LY - lh // 2 - 60
drop_shadow(cv, la, lx0, ly0, blur=40, off=(0, 40), strength=0.7)
glw = Image.new("RGBA", (lw + 300, lh + 300), (255, 210, 140, 0))
gm = Image.new("L", glw.size, 0)
gm.paste(la, (150, 150))
glw.putalpha(gm.filter(ImageFilter.GaussianBlur(60)).point(lambda v: int(v * 0.55)))
cv.alpha_composite(glw, (lx0 - 150, ly0 - 150))
cv.alpha_composite(lk, (lx0, ly0))
LOCK_BOTTOM = ly0 + lh

# ---------------------------------------------------------------- copy
y, _, _ = put(cv, "نعتذر منكم", "t", 330, "gold", LOCK_BOTTOM + 80, CX, align="c", shadow=0.9)
y, _, _ = put(cv, "حسابنا انقفل وتعطّل بالغلط من قبل الشركة", "x", 86, WHITE, y + 90, CX, align="c", shadow=0.7)
y, _, _ = put(cv, "وهذا الشي كان خارج إرادتنا", "m", 72, SOFT, y + 40, CX, align="c", shadow=0.5)

# gold banner
tx, tp = text_img("رجعنا… وقصة رقية مستمرة", "x", 92, NAVY_D)
pwid, phgt = tx.width - 2 * tp + 220, 200
x0, y0 = CX - pwid // 2, y + 110
shm = Image.new("L", (pwid, phgt), 0)
ImageDraw.Draw(shm).rounded_rectangle((0, 0, pwid - 1, phgt - 1), phgt // 2, fill=255)
glow = Image.new("RGBA", (pwid + 240, phgt + 240), GOLD + (0,))
gm = Image.new("L", glow.size, 0)
gm.paste(shm, (120, 120))
glow.putalpha(gm.filter(ImageFilter.GaussianBlur(55)).point(lambda v: int(v * 0.65)))
cv.alpha_composite(glow, (x0 - 120, y0 - 120))
pill = gold_grad(pwid, phgt, (255, 240, 196), (196, 148, 74), (232, 196, 126))
pill.putalpha(shm)
cv.alpha_composite(pill, (x0, y0))
ImageDraw.Draw(cv).rounded_rectangle((x0, y0, x0 + pwid, y0 + phgt), phgt // 2, outline=(255, 246, 220, 200), width=3)
cv.alpha_composite(tx, (CX - tx.width // 2, y0 + (phgt - (tx.height - 2 * tp)) // 2 - tp))
BOX.append((0, x0, y0, x0 + pwid, y0 + phgt, "banner"))
y, _, _ = put(cv, "شكراً لصبركم ووقفتكم ويانا", "b", 72, GOLD_L, y0 + phgt + 80, CX, align="c", shadow=0.5)
BOTTOM = y

for b in BOX:
    assert 0 < b[1] and b[3] < W, b
    assert SAFE[0] <= b[2] and b[4] <= SAFE[1], ("outside safe area", b)
for i in range(len(BOX)):
    for j in range(i + 1, len(BOX)):
        A, B = BOX[i], BOX[j]
        assert A[4] <= B[2] or B[4] <= A[2] or A[3] <= B[1] or B[3] <= A[1], ("overlap", A[5], B[5])
print("bottom", BOTTOM)

vig = 1 - 0.40 * np.clip(((np.mgrid[0:H, 0:W][1].astype(np.float32) - W / 2) / (W * 0.6)) ** 2 +
                         ((np.mgrid[0:H, 0:W][0].astype(np.float32) - H * 0.45) / (H * 0.6)) ** 2, 0, 1)
arr = np.asarray(cv.convert("RGB")).astype(np.float32) * vig[..., None]
arr += rng.normal(0, 2.2, arr.shape)
out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
out.save(OUT / "Ruqayya_apology_story_2160x3840.png", optimize=True)
out.save(OUT / "Ruqayya_apology_story_4K_2160x3840.jpg", quality=100, subsampling=0)
out.resize((1080, 1920), Image.LANCZOS).save(OUT / "Ruqayya_apology_story_1080x1920.jpg", quality=95)

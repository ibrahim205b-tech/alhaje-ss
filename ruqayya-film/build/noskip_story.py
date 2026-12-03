"""Story: 'don't skip the story — all we need is your interaction'. Same identity as react_story.py
(navy, gold, beam), the user's three emoji images, no campaign label."""
from pathlib import Path

_S = (Path(__file__).parent / "react_story.py").read_text()
exec(_S[:_S.index("# ---------------------------------------------------------------- headline")])

# ---------------------------------------------------------------- headline
y, _, _ = put(cv, "لا تعبرون الستوري…", "t", 200, "gold", 740, CX, align="c")
y, _, _ = put(cv, "وقّفوا لحظة ويا رقية", "b", 96, WHITE, y + 50, CX, align="c", shadow=0.5)

# ---------------------------------------------------------------- pause medallion
PY, PR = y + 580, 340
g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(g).ellipse((CX - PR - 60, PY - PR - 60, CX + PR + 60, PY + PR + 60), fill=GOLD + (120,))
cv.alpha_composite(g.filter(ImageFilter.GaussianBlur(90)))
glass(CX - PR, PY - PR, CX + PR, PY + PR, r=PR)
d = ImageDraw.Draw(cv)
d.ellipse((CX - PR, PY - PR, CX + PR, PY + PR), outline=GOLD, width=6)
d.ellipse((CX - PR - 34, PY - PR - 34, CX + PR + 34, PY + PR + 34), outline=GOLD + (90,), width=3)
bw, bh, bg_ = 70, 280, 70
for x0 in (CX - bg_ // 2 - bw, CX + bg_ // 2):
    d.rounded_rectangle((x0, PY - bh // 2, x0 + bw, PY + bh // 2), 22, fill=GOLD_L)
BOX.append((0, CX - PR - 34, PY - PR - 34, CX + PR + 34, PY + PR + 34, "pause"))

# ---------------------------------------------------------------- the ask
y = eyebrow("كل اللي نحتاجه منكم", PY + PR + 190, 68)
y, _, _ = put(cv, "تفاعلوا ويا الستوري", "x", 140, WHITE, y + 50, CX, align="c", shadow=0.6)
es, gap = 230, 150
row = ["hearteyes", "fire", "cry"]
tot = len(row) * es + (len(row) - 1) * gap
ex, ey = CX + tot // 2 - es, y + 90
for ch in row:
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
BOX.append((0, CX - tot // 2, ey, CX + tot // 2, ey + es, "emoji"))
y, _, _ = put(cv, "بإيموجي… أو حتى بنقطة", "m", 76, SOFT, ey + es + 80, CX, align="c", shadow=0.4)
y, _, _ = put(cv, "ما ياخذ منكم غير ثانية… ويوصّل صوت رقية لناس أكثر", "b", 64, GOLD_L, y + 70, CX, align="c", shadow=0.4)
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
arr += np.random.default_rng(17).normal(0, 2.0, arr.shape)
out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
out.save(OUT / "Ruqayya_noskip_story_2160x3840.png", optimize=True)
out.save(OUT / "Ruqayya_noskip_story_4K_2160x3840.jpg", quality=100, subsampling=0)
out.resize((1080, 1920), Image.LANCZOS).save(OUT / "Ruqayya_noskip_story_1080x1920.jpg", quality=95)

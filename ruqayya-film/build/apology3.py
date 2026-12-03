"""Apology story v3 — editorial: monumental 'نعتذر', then a two-step status timeline
(locked by mistake -> back), gold accents on deep navy. 2160x3840."""
import math
from pathlib import Path

_S = (Path(__file__).parent / "react_story.py").read_text()
exec(_S[:_S.index("# ---------------------------------------------------------------- headline")])

d = ImageDraw.Draw(cv)
# darker field, fine gold frame inset
dark = Image.new("RGBA", (W, H), (4, 9, 22, 150))
cv.alpha_composite(dark)
d = ImageDraw.Draw(cv)
d.rectangle((90, 90, W - 90, H - 90), outline=GOLD + (110,), width=3)
for cx_, cy_ in ((90, 90), (W - 90, 90), (90, H - 90), (W - 90, H - 90)):
    d.rectangle((cx_ - 14, cy_ - 14, cx_ + 14, cy_ + 14), fill=GOLD)

# ---------------------------------------------------------------- monumental word
size = 760
while True:
    big, bp = text_img("نعتذر", "x", size, "gold")
    if big.width - 2 * bp <= W - 2 * 240:
        break
    size -= 20
by = 820 - bp
glow = Image.new("RGBA", big.size, GOLD + (0,))
glow.putalpha(big.getchannel("A").filter(ImageFilter.GaussianBlur(70)).point(lambda v: int(v * 0.45)))
cv.alpha_composite(glow, (CX - big.width // 2, by))
cv.alpha_composite(big, (CX - big.width // 2, by))
BIG_B = by + big.height - bp
BOX.append((0, CX - big.width // 2 + bp, by + bp, CX + big.width // 2 - bp, BIG_B, "big"))
y, _, _ = put(cv, "منكم جميعاً", "t", 150, WHITE, BIG_B + 20, CX, align="c", shadow=0.6)


# ---------------------------------------------------------------- timeline
def icon_lock(x, y, col, s=1.0):
    dd = ImageDraw.Draw(cv)
    dd.arc((x - 38 * s, y - 80 * s, x + 38 * s, y - 4 * s), 180, 360, fill=col, width=int(16 * s))
    dd.line((x - 30 * s, y - 42 * s, x - 30 * s, y), fill=col, width=int(16 * s))
    dd.line((x + 30 * s, y - 42 * s, x + 30 * s, y), fill=col, width=int(16 * s))
    dd.rounded_rectangle((x - 58 * s, y - 10 * s, x + 58 * s, y + 70 * s), int(16 * s), fill=col)


def icon_check(x, y, col):
    dd = ImageDraw.Draw(cv)
    dd.line([(x - 48, y + 4), (x - 14, y + 38), (x + 52, y - 34)], fill=col, width=22, joint="curve")


M = 230
# step 1 (muted)
c1 = (M, y + 190, W - M, y + 190 + 330)
glass(*c1, r=60)
ix = c1[2] - 150
iy = (c1[1] + c1[3]) // 2
ImageDraw.Draw(cv).ellipse((ix - 95, iy - 95, ix + 95, iy + 95), fill=(30, 40, 70, 255), outline=SOFT + (160,), width=4)
icon_lock(ix, iy - 8, SOFT + (255,), 0.95)
put(cv, "حسابنا انقفل وتعطّل بالغلط", "x", 80, WHITE, c1[1] + 85, ix - 150, align="r", shadow=0.4)
put(cv, "من قبل الشركة، وخارج إرادتنا", "m", 64, SOFT, c1[1] + 195, ix - 150, align="r", shadow=0.3)

# connector
ty0, ty1 = c1[3] + 20, c1[3] + 190
dd = ImageDraw.Draw(cv)
for yy_ in range(ty0, ty1 - 30, 34):
    dd.ellipse((ix - 7, yy_ - 7, ix + 7, yy_ + 7), fill=GOLD + (220,))
dd.polygon([(ix - 26, ty1 - 40), (ix + 26, ty1 - 40), (ix, ty1 - 6)], fill=GOLD)

# step 2 (bright gold)
c2 = (M, ty1 + 10, W - M, ty1 + 10 + 330)
m = Image.new("L", (c2[2] - c2[0], c2[3] - c2[1]), 0)
ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width - 1, m.height - 1), 60, fill=255)
gl = Image.new("RGBA", (m.width + 260, m.height + 260), GOLD + (0,))
gm = Image.new("L", gl.size, 0)
gm.paste(m, (130, 130))
gl.putalpha(gm.filter(ImageFilter.GaussianBlur(60)).point(lambda v: int(v * 0.6)))
cv.alpha_composite(gl, (c2[0] - 130, c2[1] - 130))
t = np.linspace(0, 1, m.height, dtype=np.float32)[:, None, None]
gg = np.array([255, 238, 192], np.float32) * (1 - t) + np.array([204, 156, 80], np.float32) * t
card = Image.fromarray(np.broadcast_to(gg, (m.height, m.width, 3)).astype(np.uint8)).convert("RGBA")
card.putalpha(m)
cv.alpha_composite(card, (c2[0], c2[1]))
iy2 = (c2[1] + c2[3]) // 2
ImageDraw.Draw(cv).ellipse((ix - 95, iy2 - 95, ix + 95, iy2 + 95), fill=NAVY_D)
icon_check(ix, iy2, GOLD_L)
put(cv, "رجعنا… وقصة رقية مستمرة", "x", 84, NAVY_D, c2[1] + 85, ix - 150, align="r", shadow=0)
put(cv, "وراح نكمل ويّاكم لحد ما يوصل صوتها", "b", 62, (60, 44, 20), c2[1] + 200, ix - 150, align="r", shadow=0)
for c in (c1, c2):
    BOX.append((0, c[0], c[1], c[2], c[3], "card"))

# ---------------------------------------------------------------- footer
y, _, _ = put(cv, "شكراً لصبركم ووقفتكم ويانا", "b", 84, GOLD_L, c2[3] + 200, CX, align="c", shadow=0.5)
BOTTOM = y

# (cards contain their own text: check text-vs-text only)
TXT = [b for b in BOX if b[5] not in ("card",)]
for b in BOX:
    assert 0 < b[1] and b[3] < W, b
    assert SAFE[0] <= b[2] and b[4] <= SAFE[1], ("outside safe area", b)
for i in range(len(TXT)):
    for j in range(i + 1, len(TXT)):
        A, B = TXT[i], TXT[j]
        assert A[4] <= B[2] or B[4] <= A[2] or A[3] <= B[1] or B[3] <= A[1], ("overlap", A[5], B[5])
print("bottom", BOTTOM)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vig = 1 - 0.30 * np.clip(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.45) / (H * 0.62)) ** 2, 0, 1)
arr = np.asarray(cv.convert("RGB")).astype(np.float32) * vig[..., None]
arr += np.random.default_rng(29).normal(0, 2.0, arr.shape)
out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
out.save(OUT / "Ruqayya_apology_story_2160x3840.png", optimize=True)
out.save(OUT / "Ruqayya_apology_story_4K_2160x3840.jpg", quality=100, subsampling=0)
out.resize((1080, 1920), Image.LANCZOS).save(OUT / "Ruqayya_apology_story_1080x1920.jpg", quality=95)

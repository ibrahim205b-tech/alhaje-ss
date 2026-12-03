"""Story: apology — the account was locked/disabled by mistake by the company. Same identity as the
other stories (navy, gold, beam), no campaign label."""
from pathlib import Path

_S = (Path(__file__).parent / "react_story.py").read_text()
exec(_S[:_S.index("# ---------------------------------------------------------------- headline")])

# ---------------------------------------------------------------- lock medallion
PY, PR = 1380, 330
g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(g).ellipse((CX - PR - 60, PY - PR - 60, CX + PR + 60, PY + PR + 60), fill=GOLD + (110,))
cv.alpha_composite(g.filter(ImageFilter.GaussianBlur(90)))
glass(CX - PR, PY - PR, CX + PR, PY + PR, r=PR)
d = ImageDraw.Draw(cv)
d.ellipse((CX - PR, PY - PR, CX + PR, PY + PR), outline=GOLD, width=6)
d.ellipse((CX - PR - 34, PY - PR - 34, CX + PR + 34, PY + PR + 34), outline=GOLD + (90,), width=3)
# padlock
bw, bh = 250, 190
bx0, by0 = CX - bw // 2, PY - 30
d.arc((CX - 85, by0 - 170, CX + 85, by0 + 0), 180, 360, fill=GOLD_L, width=34)
d.line((CX - 85 + 17, by0 - 85, CX - 85 + 17, by0 + 5), fill=GOLD_L, width=34)
d.line((CX + 85 - 17, by0 - 85, CX + 85 - 17, by0 + 5), fill=GOLD_L, width=34)
d.rounded_rectangle((bx0, by0, bx0 + bw, by0 + bh), 34, fill=GOLD_L)
d.ellipse((CX - 24, by0 + 55, CX + 24, by0 + 103), fill=NAVY_D)
d.rounded_rectangle((CX - 10, by0 + 90, CX + 10, by0 + 145), 8, fill=NAVY_D)
BOX.append((0, CX - PR - 34, PY - PR - 34, CX + PR + 34, PY + PR + 34, "lock"))

# ---------------------------------------------------------------- copy
y, _, _ = put(cv, "نعتذر منكم", "t", 210, "gold", PY + PR + 170, CX, align="c")
y, _, _ = put(cv, "حسابنا انقفل وتعطّل بالغلط", "x", 104, WHITE, y + 70, CX, align="c", shadow=0.6)
y, _, _ = put(cv, "من قبل الشركة، وهذا الشي كان خارج إرادتنا", "m", 72, SOFT, y + 45, CX, align="c", shadow=0.4)
d = ImageDraw.Draw(cv)
d.line((CX - 130, y + 95, CX + 130, y + 95), fill=GOLD, width=6)
d.ellipse((CX - 12, y + 83, CX + 12, y + 107), fill=GOLD_L)
y, _, _ = put(cv, "قصة رقية مستمرة… ووقفتكم هي اللي توصلها", "b", 78, WHITE, y + 200, CX, align="c", shadow=0.5)
y, _, _ = put(cv, "شكراً لصبركم ودعمكم", "m", 70, GOLD_L, y + 50, CX, align="c", shadow=0.4)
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
arr += np.random.default_rng(19).normal(0, 2.0, arr.shape)
out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
out.save(OUT / "Ruqayya_apology_story_2160x3840.png", optimize=True)
out.save(OUT / "Ruqayya_apology_story_4K_2160x3840.jpg", quality=100, subsampling=0)
out.resize((1080, 1920), Image.LANCZOS).save(OUT / "Ruqayya_apology_story_1080x1920.jpg", quality=95)

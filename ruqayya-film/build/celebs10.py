"""v10 opening frame: the public figures the appeal is addressed to, together on one board,
with the 40-second countdown. Each person stays in their own frame (their real photo, no
compositing into a shared scene, no retouching) - an appeal, not an endorsement."""
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import film9 as f  # noqa: E402

W, H = f.W, f.H
CEL = f.ROOT / "assets" / "v10" / "celebs"
OUT = f.ROOT / "output" / "v10"
GOLD = np.array((236, 192, 118), np.float32)

# crop boxes in source pixels (head-and-shoulders, aspect 4:5)
PEOPLE = [
    ("01_mustafa_sanad.png", (84, 0, 416, 415), "السيد مصطفى سند", "معالي وزير الاتصالات"),
    ("02_ali_alkhalidi.png", (120, 0, 520, 500), "علي الخالدي", "إعلامي"),
    ("03_alazzawi_source.png", (300, 40, 598, 412), "توفي العزاوي", None),
    ("04_group_source.webp", (5, 25, 245, 325), "أيمن حسين", "لاعب"),
    ("04_group_source.webp", (225, 15, 445, 290), "يوسف مازن", None),
    ("04_group_source.webp", (426, 90, 636, 352), "هدى يوسف", None),
    ("07_khalid_omran.png", (133, 0, 517, 480), "خالد عمران", None),
]


def tile(src, box, tw, th):
    im = np.asarray(Image.open(CEL / src).convert("RGB"))
    x0, y0, x1, y1 = box
    c = im[y0:y1, x0:x1]
    # cover-fit into the tile, centred horizontally, kept to the top (faces)
    s = max(tw / c.shape[1], th / c.shape[0])
    big = cv2.resize(c, (int(round(c.shape[1] * s)), int(round(c.shape[0] * s))), interpolation=cv2.INTER_LANCZOS4)
    bl = cv2.GaussianBlur(big, (0, 0), 1.6)
    big = cv2.addWeighted(big, 1.25, bl, -0.25, 0)
    ox = (big.shape[1] - tw) // 2
    out = big[0:th, ox:ox + tw].astype(np.float32) / 255
    # one shared, gentle grade so the different sources sit together (no retouching)
    lum = (out * np.array([0.2126, 0.7152, 0.0722], np.float32)).sum(2, keepdims=True)
    out = lum + (out - lum) * 0.82
    out = 0.03 + out * 0.95
    return np.clip(out * 255, 0, 255).astype(np.float32)


def place(cv, img, x0, y0, r=36, border=GOLD, ba=0.0):
    th, tw = img.shape[:2]
    m = f.rrect_mask(tw, th, 0, 0, tw, th, r)[..., None]
    reg = cv[y0:y0 + th, x0:x0 + tw]
    reg += (img - reg) * m
    # soft bottom shade for the name
    g = np.linspace(0, 1, th, dtype=np.float32)[:, None, None]
    reg *= 1 - 0.0 * g
    if ba > 0:
        f.rrect_stroke(cv, x0, y0, x0 + tw, y0 + th, r, border, ba, th=5)


def arc(cv, x, y, r, a0, a1, col, alpha, th):
    n = max(8, int(abs(a1 - a0) * r / 3))
    for s in np.linspace(a0, a1, n):
        f.disc(cv, x + r * math.cos(s), y + r * math.sin(s), th / 2, col, alpha, soft=1.2)


def opening_frame():
    f.load()
    cv = f.G["INKBG"].copy()
    R = W - 120
    # header
    f.hline(cv, R - 100, R, 262, GOLD, 1.0, th=6)
    f.static_text(cv, "رسالة من كربلاء", "M", 76, R - 140, 220, GOLD, 1.0, align="right", sh=0)
    f.static_text(cv, "إلى أصوات تگدر", "S", 100, R, 320, f.IVORY, 1.0, align="right", sh=0)
    f.static_text(cv, "توصل قصة رقية", "S", 100, R, 450, f.IVORY, 1.0, align="right", sh=0)

    # the minister: first and larger
    tw, th = 780, 975
    x0, y0 = (W - tw) // 2, 650
    place(cv, tile(*PEOPLE[0][:2], tw, th), x0, y0, ba=0.9)
    f.static_text(cv, PEOPLE[0][3], "M", 64, W / 2, y0 + th + 40, GOLD, 1.0, sh=0)
    f.static_text(cv, PEOPLE[0][2], "B", 104, W / 2, y0 + th + 130, f.IVORY, 1.0, sh=0)

    # the others: 3 x 2, right to left
    m, gp = 110, 40
    cw = (W - 2 * m - 2 * gp) // 3
    ch = int(cw * 1.12)
    top = y0 + th + 330
    for i, (src, box, name, role) in enumerate(PEOPLE[1:]):
        row, col = divmod(i, 3)
        x = W - m - (col + 1) * cw - col * gp
        y = top + row * (ch + 200)
        place(cv, tile(src, box, cw, ch), x, y, r=30, ba=0.28, border=f.IVORY)
        f.static_text(cv, name, "S", 70, x + cw / 2, y + ch + 30, f.IVORY, 1.0, sh=0)
        if role:
            f.static_text(cv, role, "M", 48, x + cw / 2, y + ch + 120, GOLD, 1.0, sh=0)

    # the countdown
    cx, cy, rr = 300, 300, 150
    f.ring(cv, cx, cy, rr, f.IVORY, 0.25, th=6)
    arc(cv, cx, cy, rr, -math.pi / 2, -math.pi / 2 + 2 * math.pi * 0.999, GOLD, 1.0, 14)
    f.ltr_text(cv, "0:40", "S", 104, cx, cy - 62, f.IVORY, 1.0)
    rng = np.random.default_rng(10)
    cv += cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7)[..., None] * 2.4
    return np.clip(cv, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    fr = opening_frame()
    Image.fromarray(fr).save(OUT / "v10_opening_frame_2160x3840.png", optimize=True)
    Image.fromarray(fr).resize((1080, 1920), Image.LANCZOS).save(OUT / "v10_opening_frame_1080x1920.jpg", quality=93)
    print("ok")

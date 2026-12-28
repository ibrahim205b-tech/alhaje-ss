"""v13 Instagram carousel (4 slides, 4:5, 2160x2700 each) inviting Hisham Al-Dhahabi and
Murtadha Hisham Al-Dhahabi to lead Ruqayya's campaign. Drawn as one panorama so the red
timeline and the rings run across the seams, then cut into slides.
Usage: python3 build/carousel13.py"""
import math

import numpy as np
from PIL import Image

import film12 as f
import film13 as v

INK = np.asarray(v.INK, np.float32)
CR = (0.957, 0.937, 0.898)
SOFT = (0.72, 0.76, 0.84)
RED = v.RED
N, SW, SH = 4, 1080, 1350


def setup(k=2.0):
    f.K = k
    f.W, f.H = int(N * SW * k), int(SH * k)


def portrait(cv, img, x, y, r, fy=0.42):
    d = int(2 * r * f.K)
    im = v.fit(img, d, d, fy)
    yy, xx = np.mgrid[0:d, 0:d].astype(np.float32)
    m = np.clip(d / 2 - 0.5 - np.sqrt((xx - d / 2 + .5) ** 2 + (yy - d / 2 + .5) ** 2), 0, 1)
    f.disc(cv, x, y, r + 14, CR)
    x0, y0 = int(x * f.K - d / 2), int(y * f.K - d / 2)
    reg = cv[y0:y0 + d, x0:x0 + d]
    reg += (im - reg) * m[..., None]


def arc_ring(cv, x, y, r, al=0.10, th=3):
    f.ring(cv, x, y, r, CR, al, th=th)


def build():
    cv = np.empty((f.H, f.W, 3), np.float32)
    cv[:] = INK
    # rings that cross the seams
    for x, r in ((1080, 520), (2160, 640), (3240, 520)):
        arc_ring(cv, x, 560, r, 0.08, 3)
        arc_ring(cv, x, 560, r + 60, 0.05, 2)
    # timeline across all slides
    f.hbar(cv, 90, N * SW - 90, 1250, 5, RED)
    for i in range(N):
        cx = i * SW + 540
        f.disc(cv, cx, 1250, 30, RED)
        f.text(cv, str(i + 1), "K", 34, cx, 1253, CR)
        f.text(cv, f"{i + 1}/{N}", "PB", 30, i * SW + 990, 90, SOFT, align="r")

    # 1: cover
    x = 540
    v.stamp(cv, "نداء", x, 200, -6, 1.0, 54)
    f.text(cv, "رسالة إلى", "KX", 66, x, 380, SOFT)
    f.text(cv, "هشام الذهبي", "K", 124, x, 560, CR)
    f.text(cv, "ومرتضى هشام الذهبي", "K", 80, x, 730, CR)
    f.hbar(cv, 380, 700, 850, 5, RED)
    f.text(cv, "من رقية لؤي · كربلاء", "PB", 44, x, 950, SOFT)
    f.text(cv, "اسحب", "KX", 42, 1000, 1120, CR, align="r")
    for s_ in np.linspace(0, 1, 30):
        f.disc(cv, 870 - 90 * s_, 1120, 3.5, CR)
    for side in (-1, 1):
        for s_ in np.linspace(0, 1, 12):
            f.disc(cv, 780 + 24 * s_, 1120 + side * 22 * s_, 3.5, CR)

    # 2: Hisham
    x = SW + 540
    portrait(cv, v.M["hisham"], x, 500, 300)
    f.text(cv, "أستاذ هشام الذهبي", "K", 84, x, 935, CR)
    f.text(cv, "@husham.althahabi", "PB", 50, x, 1050, RED)

    # 3: Murtadha
    x = 2 * SW + 540
    portrait(cv, v.M["murtadha"], x, 500, 300)
    f.text(cv, "مرتضى هشام الذهبي", "K", 84, x, 935, CR)
    f.text(cv, "@jr_husham", "PB", 50, x, 1050, RED)

    # 4: the ask
    x = 3 * SW + 540
    portrait(cv, v.M["selfie"], x, 330, 170, fy=0.6)
    f.text(cv, "رقية لؤي", "KX", 50, x, 560, SOFT)
    f.text(cv, "بادروا بحملة رقية", "K", 104, x, 720, CR)
    f.box(cv, x - 400, 820, x + 400, 980, 80, RED)
    f.text(cv, "ووصّلوا صوتها", "K", 88, x, 900, CR)
    f.text(cv, "رقية تنتظركم", "KX", 54, x, 1100, SOFT)
    return cv


def main():
    setup(2.0)
    v.load()
    pano = (np.clip(build(), 0, 1) * 255 + 0.5).astype(np.uint8)
    w = pano.shape[1] // N
    for i in range(N):
        p = v.OUT / f"Ruqayya_v13_carousel_{i + 1}.jpg"
        Image.fromarray(pano[:, i * w:(i + 1) * w]).save(p, quality=95)
        print("wrote", p)


if __name__ == "__main__":
    main()

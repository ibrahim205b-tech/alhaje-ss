"""v13 comment-tag story, bold version: near-black ground, huge type, two large ringed
portraits from the supplied photos, the handles on red pills, a typed comment bar.
Usage: python3 build/tag13b.py"""
import cv2
import numpy as np
from PIL import Image

import film12 as f
import film13 as v

BG = (0.045, 0.045, 0.06)
WHITE = (0.98, 0.97, 0.95)
GREY = (0.62, 0.62, 0.66)
RED = (0.86, 0.12, 0.13)


def sharpen(img, amt=0.8, sigma=2.0):
    b = cv2.GaussianBlur(img, (0, 0), sigma)
    return np.clip(img + (img - b) * amt, 0, 1)


def portrait(cv, img, x, y, r, fy=0.42, sharp=0.0):
    d = int(2 * r * f.K)
    im = v.fit(img, d, d, fy)
    if sharp:
        im = sharpen(im, sharp, 1.5 * f.K)
    yy, xx = np.mgrid[0:d, 0:d].astype(np.float32)
    m = np.clip(d / 2 - 0.5 - np.sqrt((xx - d / 2 + .5) ** 2 + (yy - d / 2 + .5) ** 2), 0, 1)
    f.ring(cv, x, y, r + 26, RED, 1.0, th=12)
    f.ring(cv, x, y, r + 58, RED, 0.35, th=3)
    f.disc(cv, x, y, r + 8, BG)
    x0, y0 = int(x * f.K - d / 2), int(y * f.K - d / 2)
    reg = cv[y0:y0 + d, x0:x0 + d]
    reg += (im - reg) * m[..., None]


def build():
    cv = np.empty((f.H, f.W, 3), np.float32)
    cv[:] = BG
    # header
    f.box(cv, 0, 0, 1080, 16, 0, RED)
    f.text(cv, "حملة رقية لؤي", "PB", 34, 540, 110, GREY)
    f.text(cv, "علّقوا", "K", 250, 540, 330, WHITE)
    f.text(cv, "بيوزراتهم", "K", 170, 540, 590, RED)
    # portraits
    portrait(cv, v.M["murtadha"], 290, 960, 200, fy=0.45)
    portrait(cv, v.M["hisham"], 790, 960, 200, fy=0.45, sharp=0.6)
    for x, name, handle in ((790, "أستاذ هشام الذهبي", "@husham.althahabi"),
                            (290, "مرتضى هشام الذهبي", "@jr_husham")):
        f.text(cv, name, "KX", 38, x, 1260, WHITE)
        w = f.twidth(handle, "PB", 40) + 60
        f.box(cv, x - w / 2, 1305, x + w / 2, 1381, 38, RED)
        f.text(cv, handle, "PB", 40, x, 1343, WHITE)
    # comment bar
    y = 1490
    f.box(cv, 60, y, 1020, y + 140, 70, WHITE)
    f.text(cv, "@husham.althahabi  @jr_husham", "PB", 40, 960, y + 70, (0.12, 0.12, 0.16), align="r")
    f.disc(cv, 132, y + 70, 48, RED)
    for s_ in np.linspace(0, 1, 16):
        f.disc(cv, 112 + 36 * s_, y + 70, 4.2, WHITE)
    for side in (-1, 1):
        for s_ in np.linspace(0, 1, 9):
            f.disc(cv, 148 - 17 * s_, y + 70 + side * 17 * s_, 4.2, WHITE)
    f.text(cv, "حتى يوصلهم صوت رقية", "K", 76, 540, 1745, WHITE)
    f.text(cv, "كل تعليق… إشعار يوصلهم", "KX", 44, 540, 1840, GREY)
    return cv


def main():
    f.setres(2160)
    v.load()
    img = (np.clip(build(), 0, 1) * 255 + 0.5).astype(np.uint8)
    p = v.OUT / "Ruqayya_v13_comment_tag_bold.jpg"
    Image.fromarray(img).save(p, quality=95)
    print("wrote", p)


if __name__ == "__main__":
    main()

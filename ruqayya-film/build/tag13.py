"""v13 story asking followers to comment Hisham Al-Dhahabi's and Murtadha Hisham's handles,
in the same ink look as invite13. Usage: python3 build/tag13.py"""
import numpy as np
from PIL import Image

import film12 as f
import film13 as v
from invite13 import CR, INK, RED, SOFT

PINK = (1.0, 0.55, 0.5)


def card(cv, img, y0, fx, fy, name, handle):
    K = f.K
    x0, x1, y1 = 70, 1010, y0 + 400
    f.box(cv, x0, y0, x1, y1, 40, (0.13, 0.19, 0.34))
    f.frame_line(cv, x0, y0, x1, y1, 40, CR, 0.18, th=2)
    pw, ph = 300, 360
    px1, py0 = x1 - 20, y0 + 20
    im = v.fit(img, int(pw * K), int(ph * K), fy, fx)
    m = f.rrect(int(pw * K), int(ph * K), int(28 * K))
    X0, Y0 = int((px1 - pw) * K), int(py0 * K)
    reg = cv[Y0:Y0 + im.shape[0], X0:X0 + im.shape[1]]
    reg += (im - reg) * m[..., None]
    tx = px1 - pw - 40
    f.text(cv, name, "KX", 46, tx, y0 + 120, CR, align="r")
    f.text(cv, handle, "PB", 48, tx, y0 + 225, PINK, align="r")
    f.box(cv, tx - 250, y0 + 290, tx, y0 + 350, 30, RED)
    f.text(cv, "علّق باليوزر", "PB", 30, tx - 125, y0 + 320, CR)


def build():
    cv = np.empty((f.H, f.W, 3), np.float32)
    cv[:] = INK
    f.frame_line(cv, 380, 112, 700, 184, 36, RED, 1.0, th=3)
    f.text(cv, "حملة رقية", "KX", 38, 540, 148, CR)
    f.text(cv, "علّقوا بيوزراتهم", "K", 112, 540, 340, CR)
    f.text(cv, "حتى يوصلهم صوت رقية", "KX", 58, 540, 480, PINK)
    card(cv, v.clip_frame("hisham_a", 50), 590, 0.55, 0.3, "أستاذ هشام الذهبي", "@husham.althahabi")
    card(cv, v.clip_frame("murtadha_a", 80), 1030, 0.42, 0.6, "مرتضى هشام الذهبي", "@jr_husham")
    # comment bar mock
    y = 1500
    f.box(cv, 70, y, 1010, y + 124, 62, CR)
    f.text(cv, "@husham.althahabi @jr_husham", "PB", 34, 940, y + 62, (0.35, 0.38, 0.45), align="r")
    f.disc(cv, 136, y + 62, 40, RED)
    for s_ in np.linspace(0, 1, 14):           # send arrow
        f.disc(cv, 120 + 30 * s_, y + 62, 3.6, CR)
    for side in (-1, 1):
        for s_ in np.linspace(0, 1, 8):
            f.disc(cv, 150 - 14 * s_, y + 62 + side * 14 * s_, 3.6, CR)
    f.text(cv, "كل تعليق… إشعار يوصلهم", "KX", 58, 540, 1730, CR)
    f.text(cv, "رقية لؤي · كربلاء", "PB", 34, 540, 1850, SOFT)
    return cv


def main():
    f.setres(2160)
    v.load()
    img = (np.clip(build(), 0, 1) * 255 + 0.5).astype(np.uint8)
    p = v.OUT / "Ruqayya_v13_comment_tag.jpg"
    Image.fromarray(img).save(p, quality=95)
    print("wrote", p)


if __name__ == "__main__":
    main()

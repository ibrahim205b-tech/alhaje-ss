"""v14 story asking followers to comment Tala Al-Khalil's handle, in the film's black/gold look.
Usage: python3 build/tag14.py"""
import numpy as np
from PIL import Image

import film12 as f
import film14 as v


def build():
    cv = v.blank()
    f.box(cv, 0, 0, 1080, 10, 0, v.GOLD)
    f.text(cv, "حملة رقية لؤي", "AM", 40, 540, 110, v.MUTED)
    f.text(cv, "علّقوا", "AX", 220, 540, 355, v.IVORY)
    f.text(cv, "بيوزرها", "AX", 165, 540, 580, v.GOLD)
    cx, cy, r = 540, 950, 230
    f.ring(cv, cx, cy, r + 70, v.GOLD, 0.25, th=2)
    f.ring(cv, cx, cy, r + 40, v.GOLD, 0.5, th=2)
    f.ring(cv, cx, cy, r + 14, v.GOLD, 1.0, th=5)
    v.circle_photo(cv, v.M["tala_portrait"], cx, cy, r, fy=0.40)
    f.text(cv, "تاله الخليل", "AX", 70, 540, 1290, v.IVORY)
    w = f.twidth("@tala_alkhalil", "PB", 54) + 90
    f.box(cv, 540 - w / 2, 1350, 540 + w / 2, 1450, 50, v.GOLD)
    f.text(cv, "@tala_alkhalil", "PB", 54, 540, 1400, v.BG)
    # comment bar mock
    y = 1530
    f.box(cv, 70, y, 1010, y + 130, 65, v.CARD)
    f.frame_line(cv, 70, y, 1010, y + 130, 65, v.GOLD, 0.6, th=2)
    f.text(cv, "@tala_alkhalil", "PB", 44, 950, y + 65, v.IVORY, align="r")
    f.disc(cv, 140, y + 65, 44, v.GOLD)
    for s_ in np.linspace(0, 1, 16):              # send arrow
        f.disc(cv, 122 + 34 * s_, y + 65, 4, v.BG)
    for side in (-1, 1):
        for s_ in np.linspace(0, 1, 9):
            f.disc(cv, 156 - 16 * s_, y + 65 + side * 16 * s_, 4, v.BG)
    f.text(cv, "حتى يوصلها صوت رقية", "AX", 66, 540, 1760, v.IVORY)
    f.text(cv, "كل تعليق… إشعار يوصلها", "AM", 42, 540, 1860, v.MUTED)
    return cv


def main():
    f.setres(2160)
    v.load()
    img = (np.clip(build(), 0, 1) * 255 + 0.5).astype(np.uint8)
    p = v.OUT / "Ruqayya_v14_comment_tag.jpg"
    Image.fromarray(img).save(p, quality=95)
    print("wrote", p)


if __name__ == "__main__":
    main()

"""v14 cover (4K, 9:16) in the film's look: Tala's portrait panel, Ruqayya's selfie as a
ringed inset, and the ask «نحتاج وقفتچ». Usage: python3 build/cover14.py"""
import numpy as np
from PIL import Image

import film12 as f
import film14 as v


def build():
    cv = v.blank()
    f.box(cv, 0, 0, 1080, 10, 0, v.GOLD)
    f.text(cv, "نداء إلى", "AM", 46, 540, 120, v.MUTED)
    v.panel(cv, v.M["tala_portrait"], 130, 190, 950, 1190, fy=0.42, z=1.02, frame=0.7)
    # Ruqayya inset overlapping the panel corner
    cx, cy, r = 250, 1150, 135
    f.disc(cv, cx, cy, r + 22, v.BG)
    f.ring(cv, cx, cy, r + 10, v.GOLD, 1, th=4)
    v.circle_photo(cv, v.M["selfie"], cx, cy, r, fy=0.42)
    f.text(cv, "رقية لؤي · 21 سنة", "AB", 34, cx + 210 + 150, 1250, v.IVORY, align="c")
    f.text(cv, "تاله الخليل", "AX", 118, 540, 1380, v.IVORY)
    f.text(cv, "@tala_alkhalil", "PB", 40, 540, 1480, v.GOLD)
    v.hline(cv, 380, 700, 1545, 1)
    f.text(cv, "نحتاج وقفتچ", "AX", 126, 540, 1655, v.GOLD)
    f.text(cv, "رقية بعدها تنتظر", "AM", 46, 540, 1838, v.MUTED)
    return cv


def main():
    f.setres(2160)
    v.load()
    img = (np.clip(build(), 0, 1) * 255 + 0.5).astype(np.uint8)
    p = v.OUT / "Ruqayya_v14_cover.jpg"
    Image.fromarray(img).save(p, quality=95)
    print("wrote", p)


if __name__ == "__main__":
    main()

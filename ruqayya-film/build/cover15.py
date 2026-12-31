"""v15 cover (4K, 9:16) in the trial reel's diary look. Usage: python3 build/cover15.py"""
import numpy as np
from PIL import Image

import film12 as f
import film14 as h
import film15 as v


def build():
    cv = v.blank()
    f.box(cv, 0, 0, 1080, 10, 0, v.ROSE)
    h.panel(cv, h.M["selfie"], 90, 110, 990, 1130, fy=0.45, frame=0)
    v.frame(cv, 90, 110, 990, 1130, 0.6)
    w = f.twidth("على لساني", "AB", 34) + 70
    f.box(cv, 950 - w, 150, 950, 214, 32, v.BG, 0.85)
    f.text(cv, "على لساني", "AB", 34, 950 - w / 2, 182, v.ROSE)
    x = 990
    w1 = f.text(cv, "أني رقية…", "AX", 130, x, 1290, v.WHITE, align="r")
    f.box(cv, x - w1 - 26, 1290 - 58, x - w1 - 18, 1290 + 58, 3, v.ROSE)
    f.text(cv, "21 سنة · من كربلاء", "AB", 56, x, 1430, v.MUTED, align="r")
    f.text(cv, "صارلي 5 أشهر أنتظر…", "AX", 84, x, 1580, v.ROSE, align="r")
    f.text(cv, "وماكو أي جواب", "AX", 84, x, 1710, v.WHITE, align="r")
    f.box(cv, 90, 1820, 290, 1824, 2, v.ROSE)
    f.text(cv, "شاركوا الفيديو", "AM", 38, 90, 1862, v.MUTED, align="l")
    return cv


def main():
    v.init(2160)
    img = (np.clip(build(), 0, 1) * 255 + 0.5).astype(np.uint8)
    p = v.OUT / "Ruqayya_v15_cover.jpg"
    Image.fromarray(img).save(p, quality=95)
    print("wrote", p)


if __name__ == "__main__":
    main()

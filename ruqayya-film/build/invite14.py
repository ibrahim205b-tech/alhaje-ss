"""v14 single invite story (4K, 9:16), second design: a wide hero panel of Tala Al-Khalil with a
child, her portrait as a ringed medallion overlapping it, and a centred ask to lead Ruqayya's
campaign. Usage: python3 build/invite14.py"""
import numpy as np
from PIL import Image

import film12 as f
import film14 as v


def build():
    cv = v.blank()
    f.box(cv, 0, 0, 1080, 10, 0, v.GOLD)
    # hero panel + portrait medallion
    v.panel(cv, v.M["tala_child"], 60, 140, 1020, 830, fy=0.42, fx=0.5, frame=0.7, r=40)
    w = f.twidth("دعوة خاصة", "AB", 34) + 70
    f.box(cv, 960 - w, 180, 960, 246, 33, v.BG, 0.85)
    f.text(cv, "دعوة خاصة", "AB", 34, 960 - w / 2, 213, v.GOLD)
    cx, cy, r = 540, 850, 150
    f.disc(cv, cx, cy, r + 26, v.BG)
    f.ring(cv, cx, cy, r + 12, v.GOLD, 1, th=5)
    v.circle_photo(cv, v.M["tala_portrait"], cx, cy, r, fy=0.36)
    # names
    f.text(cv, "تاله الخليل", "AX", 88, 540, 1095, v.IVORY)
    f.text(cv, "@tala_alkhalil", "PB", 38, 540, 1180, v.GOLD)
    # the ask
    f.text(cv, "بادري", "AX", 180, 540, 1345, v.GOLD)
    f.text(cv, "بحملة رقية", "AX", 88, 540, 1535, v.IVORY)
    f.box(cv, 240, 1640, 840, 1748, 54, v.GOLD)
    f.text(cv, "ووصّلي صوتها", "AX", 58, 540, 1692, v.BG)
    f.text(cv, "رقية لؤي · 21 سنة · كربلاء", "AM", 34, 540, 1850, v.MUTED)
    return cv


def main():
    f.setres(2160)
    v.load()
    img = (np.clip(build(), 0, 1) * 255 + 0.5).astype(np.uint8)
    p = v.OUT / "Ruqayya_v14_invite.jpg"
    Image.fromarray(img).save(p, quality=95)
    print("wrote", p)


if __name__ == "__main__":
    main()

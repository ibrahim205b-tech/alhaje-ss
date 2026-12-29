"""v14 single invite story (4K, 9:16): Tala Al-Khalil's full-length photo as a tall panel,
an editorial text column asking her to lead Ruqayya's campaign. Usage: python3 build/invite14.py"""
import numpy as np
from PIL import Image

import film12 as f
import film14 as v


def build():
    cv = v.blank()
    f.box(cv, 0, 0, 1080, 10, 0, v.GOLD)
    # tall photo panel on the left
    v.panel(cv, v.M["tala_seated"], 60, 150, 520, 1420, fy=0.42, z=1.0, frame=0.7)
    # text column on the right (RTL, right-aligned)
    xr = 1020
    w = f.twidth("دعوة خاصة", "AB", 36) + 70
    f.frame_line(cv, xr - w, 170, xr, 240, 35, v.GOLD, 1, th=2)
    f.text(cv, "دعوة خاصة", "AB", 36, xr - w / 2, 205, v.GOLD)
    f.text(cv, "إلى", "AM", 48, xr, 330, v.MUTED, align="r")
    f.text(cv, "تاله", "AX", 150, xr, 470, v.IVORY, align="r")
    f.text(cv, "الخليل", "AX", 110, xr, 625, v.IVORY, align="r")
    v.hline(cv, 600, xr, 735, 1, frm="r")
    f.text(cv, "بادري", "AX", 140, xr, 865, v.GOLD, align="r")
    f.text(cv, "بحملة", "AX", 88, xr, 1035, v.IVORY, align="r")
    f.text(cv, "رقية", "AX", 88, xr, 1160, v.IVORY, align="r")
    f.box(cv, 570, 1262, xr, 1378, 58, v.GOLD)
    f.text(cv, "ووصّلي صوتها", "AX", 58, (570 + xr) / 2, 1320, v.BG)
    # bottom strip: who she is helping
    y = 1520
    f.box(cv, 60, y, 1020, y + 230, 36, v.CARD)
    f.frame_line(cv, 60, y, 1020, y + 230, 36, v.GOLD, 0.45, th=2)
    cx, cy, r = 920, y + 115, 80
    f.ring(cv, cx, cy, r + 8, v.GOLD, 1, th=3)
    v.circle_photo(cv, v.M["selfie"], cx, cy, r, fy=0.4)
    f.text(cv, "رقية لؤي", "AX", 64, 800, y + 80, v.IVORY, align="r")
    f.text(cv, "21 سنة · كربلاء · تنتظر وقفتچ", "AM", 38, 800, y + 160, v.MUTED, align="r")
    f.text(cv, "@tala_alkhalil", "PB", 40, 540, 1840, v.GOLD)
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

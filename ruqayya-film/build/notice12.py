"""v12 teaser story: 'we publish at 8, comment the names we mention'. No names or photos.
Usage: python3 build/notice12.py [--res 1080|2160]"""
import argparse
import math

import numpy as np
from PIL import Image

import film12 as f


def frame():
    f.load_derived()
    cv = f.bg_dark(0, (0.5, 0.33), 0.2)
    f.grid_lines(cv, 0, 0.03)
    f.tag(cv, "تنبيه", 540, 190, 0, 10, f.RED, fg=f.WHITE, dot=True, size=36)
    # clock face
    cx, cy, R = 540, 560, 250
    for k in range(3):
        f.ring(cv, cx, cy, R + 40 + k * 46, f.AMBER, 0.22 - k * 0.06, th=3)
    f.disc(cv, cx, cy, R, (0.07, 0.07, 0.085))
    f.ring(cv, cx, cy, R, f.AMBER, 1.0, th=8)
    for k in range(12):
        a = k / 12 * 2 * math.pi
        f.disc(cv, cx + math.sin(a) * (R - 32), cy - math.cos(a) * (R - 32), 8 if k % 3 == 0 else 4.5,
               f.WHITE, 0.9)
    for ang, L, th, col in ((8 / 12 * 2 * math.pi, 130, 16, f.WHITE), (0.0, 195, 9, f.AMBER)):
        for s_ in np.linspace(0, 1, 50):
            f.disc(cv, cx + math.sin(ang) * L * s_, cy - math.cos(ang) * L * s_, th / 2, col)
    f.disc(cv, cx, cy, 18, f.AMBER)
    f.text(cv, "الساعة 8", "K", 150, 540, 960, f.WHITE)
    f.text(cv, "راح ننشر فيديو رقية", "KX", 70, 540, 1120, f.AMBER)
    # six empty placeholders
    xs = [880, 744, 608, 472, 336, 200]
    for i, x in enumerate(xs):
        f.disc(cv, x, 1320, 54, (0.10, 0.10, 0.12))
        f.ring(cv, x, 1320, 56, f.AMBER, 0.85, th=3)
        f.text(cv, "؟", "K", 56, x, 1322, f.AMBER)
    f.text(cv, "علّقوا بأسماء الأشخاص", "K", 76, 540, 1500, f.WHITE)
    f.text(cv, "اللي راح نذكرهم بالفيديو", "KX", 60, 540, 1620, f.WHITE)
    f.hbar(cv, 400, 680, 1710, 5, f.AMBER)
    f.text(cv, "خلّوا صوت رقية يوصل", "PB", 44, 540, 1790, (0.85, 0.84, 0.8))
    return f.finish(cv, 0.0, 0.03)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", type=int, default=2160)
    a = ap.parse_args()
    f.setres(a.res)
    img = (np.clip(frame(), 0, 1) * 255 + 0.5).astype(np.uint8)
    p = f.OUT / "Ruqayya_v12_notice_8pm.jpg"
    Image.fromarray(img).save(p, quality=95)
    print("wrote", p)


if __name__ == "__main__":
    main()

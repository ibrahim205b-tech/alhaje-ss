"""v12 story: asks followers to comment the six media figures' handles under the video.
Same night/amber look as film12. Usage: python3 build/tag12.py [--res 1080|2160]"""
import argparse

import numpy as np
from PIL import Image

import film12 as f


def frame():
    f.load_derived()
    cv = f.bg_dark(0, (0.5, 0.3), 0.16)
    f.grid_lines(cv, 0, 0.03)
    f.tag(cv, "رسالة من كربلاء", 540, 170, 0, 10, f.AMBER, dot=True, size=32)
    f.text(cv, "علّقوا بيوزراتهم", "K", 118, 540, 330, f.WHITE)
    f.text(cv, "حتى يوصلهم صوت رقية", "KX", 62, 540, 470, f.AMBER)
    for i in range(6):
        name, handle, _ = f.IMG["media"][i]
        y0 = 590 + i * 158
        f.box(cv, 80, y0, 1000, y0 + 136, 30, (0.085, 0.085, 0.10))
        f.frame_line(cv, 80, y0, 1000, y0 + 136, 30, (0.26, 0.24, 0.2), 1.0, th=2)
        cy = y0 + 68
        f.ring(cv, 922, cy, 52, f.AMBER, 1.0, th=4)
        f.avatar(cv, i, 922, cy, 48)
        f.text(cv, name, "KX", 40, 845, cy - 24, f.WHITE, align="r")
        f.text(cv, handle, "PB", 38, 845, cy + 28, f.AMBER, align="r")
        f.disc(cv, 150, cy, 30, f.AMBER)
        f.text(cv, str(i + 1), "K", 34, 150, cy + 2, (0.06, 0.05, 0.04))
    # comment bar mock
    y = 1560
    f.box(cv, 80, y, 1000, y + 120, 60, (0.95, 0.94, 0.91))
    f.text(cv, "أضف تعليقاً…", "PM", 36, 900, y + 60, (0.45, 0.45, 0.48), align="r")
    f.box(cv, 110, y + 22, 300, y + 98, 38, f.AMBER)
    f.text(cv, "@ منشن", "PB", 34, 205, y + 60, (0.06, 0.05, 0.04))
    f.text(cv, "كل تعليق… إشعار يوصلهم", "KX", 50, 540, 1770, f.WHITE)
    return f.finish(cv, 0.0, 0.03)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", type=int, default=2160)
    a = ap.parse_args()
    f.setres(a.res)
    img = (np.clip(frame(), 0, 1) * 255 + 0.5).astype(np.uint8)
    p = f.OUT / "Ruqayya_v12_tag_story.jpg"
    Image.fromarray(img).save(p, quality=95)
    print("wrote", p)


if __name__ == "__main__":
    main()

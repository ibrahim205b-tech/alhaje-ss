"""v12 cover: Ruqayya's selfie (toned), the appeal headline, the six media figures,
and the five-month line. Key content sits inside the 3:4 centre crop of the grid.
Usage: python3 build/cover12.py [--res 1080|2160]"""
import argparse
import math

import numpy as np
from PIL import Image

import film12 as f


def cover_frame():
    f.load_derived()
    W, H = f.W, f.H
    cv = f.cover(f.IMG["selfie_g"], 1.15, 0.5, 0.52, dy=-560)
    g = np.linspace(0, 1, H, dtype=np.float32)
    dark = np.clip((g - 0.24) / 0.3, 0, 1) ** 1.2
    cv = cv * (1 - 0.93 * dark)[:, None, None] + f.BG * (0.93 * dark)[:, None, None]
    cv *= (1 - 0.55 * np.clip((0.12 - g) / 0.12, 0, 1))[:, None, None]
    cv += (0.10 * np.clip(1 - np.abs(g - 0.62) / 0.3, 0, 1) ** 2)[:, None, None] * np.asarray(f.AMBER, np.float32)

    # tag
    f.tag(cv, "رسالة من كربلاء", 540, 300, 0, 10, f.AMBER, dot=True, size=34)
    # headline
    f.text(cv, "نناشدكم", "K", 200, 540, 560, (0, 0, 0), 0.55, blur=14)
    f.text(cv, "نناشدكم", "K", 200, 540, 560, f.WHITE)
    f.text(cv, "يا أصحاب الأصوات المسموعة", "KX", 64, 540, 745, f.AMBER)
    f.hbar(cv, 380, 700, 830, 5, f.AMBER)

    # six media figures, RTL: first at top-right
    xs = [870, 540, 210]
    for i in range(6):
        x, y = xs[i % 3], 1000 + (i // 3) * 270
        f.ring(cv, x, y, 98, f.AMBER, 1.0, th=5)
        f.avatar(cv, i, x, y, 92)
        f.text(cv, f.IMG["media"][i][0], "PB", 32, x, y + 132, f.WHITE)

    # five months line
    f.box(cv, 170, 1450, 910, 1550, 50, f.RED)
    f.text(cv, "5 أشهر… وماكو أي جواب", "K", 56, 540, 1500, f.WHITE)
    f.text(cv, "رقية لؤي · 21 سنة · علاجها برّا العراق", "PB", 40, 540, 1630, (0.85, 0.84, 0.8))
    return f.finish(cv, 0.0, 0.03)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", type=int, default=2160)
    a = ap.parse_args()
    f.setres(a.res)
    img = (np.clip(cover_frame(), 0, 1) * 255 + 0.5).astype(np.uint8)
    f.OUT.mkdir(parents=True, exist_ok=True)
    p = f.OUT / "Ruqayya_v12_cover.jpg"
    Image.fromarray(img).save(p, quality=95)
    print("wrote", p)


if __name__ == "__main__":
    main()

"""v13 stills in the open-letter look (solid cream, ink type, red stamps, polaroids):
  cover   - video cover
  invite  - story inviting Hisham Al-Dhahabi and Murtadha Hisham to lead the campaign
  tag     - story asking followers to comment both handles
Usage: python3 build/images13.py [--res 2160]"""
import argparse

import numpy as np
from PIL import Image

import film12 as f
import film13 as v

INK, INK2, RED, WHITE = v.INK, v.INK2, v.RED, v.WHITE
PEOPLE = [("أستاذ هشام الذهبي", "@husham.althahabi", "hisham"),
          ("مرتضى هشام الذهبي", "@jr_husham", "murtadha")]


def pill(cv, s, y, col=RED, fg=WHITE, size=52, k="K"):
    w = f.twidth(s, k, size) + 90
    f.box(cv, 540 - w / 2, y - size * 0.95, 540 + w / 2, y + size * 0.95, size * 0.95, col)
    f.text(cv, s, k, size, 540, y, fg)


def cover():
    cv = v.blank()
    v.stamp(cv, "رسالة مفتوحة", 540, 300, -4, 1.0, 50)
    f.text(cv, "إلى", "KX", 40, 540, 420, INK2)
    f.text(cv, "أستاذ هشام الذهبي", "R", 92, 540, 520, INK)
    f.text(cv, "ومرتضى هشام الذهبي", "R", 92, 540, 640, INK)
    v.polaroid(cv, v.M["hisham"], 820, 960, 290, 290, 7, caption="هشام", fy=0.4, bottom=80)
    v.polaroid(cv, v.M["murtadha"], 260, 960, 290, 290, -7, caption="مرتضى", fy=0.4, bottom=80)
    v.polaroid(cv, v.M["selfie"], 540, 1030, 330, 440, -1.5, caption="رقية", fy=0.62, bottom=80)
    f.text(cv, "رقية تنتظركم", "K", 130, 540, 1440, INK)
    pill(cv, "5 أشهر… وماكو أي جواب", 1600, size=50)
    return cv


def invite():
    """solid ink background, two large overlapping portraits, one ask"""
    cv = np.empty((f.H, f.W, 3), np.float32)
    cv[:] = np.asarray(INK, np.float32)
    CR = (0.957, 0.937, 0.898)
    f.text(cv, "نداء إلى", "KX", 44, 540, 250, (0.75, 0.78, 0.85))
    f.hbar(cv, 440, 640, 310, 4, RED)
    # portraits: rings + circular crops, overlapping in the middle
    import cv2
    for img, x in ((v.M["murtadha"], 300), (v.M["hisham"], 780)):
        d = int(360 * f.K)
        im = v.fit(img, d, d, 0.42)
        yy, xx = np.mgrid[0:d, 0:d].astype(np.float32)
        r = d / 2
        m = np.clip(r - 0.5 - np.sqrt((xx - r + .5) ** 2 + (yy - r + .5) ** 2), 0, 1)
        f.disc(cv, x, 640, 192, CR)
        x0, y0 = int(x * f.K - d / 2), int(640 * f.K - d / 2)
        reg = cv[y0:y0 + d, x0:x0 + d]
        reg += (im - reg) * m[..., None]
    f.disc(cv, 540, 640, 40, RED)
    f.text(cv, "+", "K", 64, 540, 646, CR)
    f.text(cv, "هشام الذهبي", "KX", 44, 780, 900, CR)
    f.text(cv, "مرتضى هشام الذهبي", "KX", 44, 300, 900, CR)
    f.text(cv, "@husham.althahabi", "PB", 32, 780, 960, (0.75, 0.78, 0.85))
    f.text(cv, "@jr_husham", "PB", 32, 300, 960, (0.75, 0.78, 0.85))
    f.text(cv, "بادروا", "K", 190, 540, 1210, CR)
    f.text(cv, "بحملة رقية", "K", 120, 540, 1400, CR)
    f.box(cv, 130, 1530, 950, 1690, 80, RED)
    f.text(cv, "ووصّلوا صوتها", "K", 84, 540, 1610, CR)
    return cv


def tag():
    cv = v.blank()
    v.stamp(cv, "عاجل", 540, 200, -6, 1.0, 48)
    f.text(cv, "علّقوا بيوزراتهم", "K", 126, 540, 380, INK)
    f.text(cv, "حتى توصلهم رسالة رقية", "KX", 62, 540, 520, RED)
    for i, (name, handle, key) in enumerate(PEOPLE):
        y0 = 660 + i * 360
        f.box(cv, 94, y0 + 14, 1000, y0 + 314, 36, (0.86, 0.83, 0.78))
        f.box(cv, 80, y0, 986, y0 + 300, 36, WHITE)
        f.box(cv, 80, y0, 96, y0 + 300, 6, RED if i == 0 else INK)
        v.polaroid(cv, v.M[key], 840, y0 + 150, 190, 190, 4 if i == 0 else -4, fy=0.4, bottom=18,
                   border=12, shadow=0.25)
        f.text(cv, name, "KX", 50, 710, y0 + 105, INK, align="r")
        f.text(cv, handle, "PB", 56, 710, y0 + 200, RED, align="r")
    y = 1440
    f.box(cv, 80, y, 986, y + 124, 62, WHITE)
    f.frame_line(cv, 80, y, 986, y + 124, 62, (0.75, 0.72, 0.66), 1.0, th=3)
    f.text(cv, "أضف تعليقاً…", "PM", 38, 900, y + 62, (0.5, 0.5, 0.52), align="r")
    f.box(cv, 104, y + 22, 300, y + 102, 40, RED)
    f.text(cv, "@ منشن", "PB", 34, 202, y + 62, WHITE)
    f.text(cv, "كل تعليق… إشعار يوصلهم", "KX", 58, 540, 1680, INK)
    f.text(cv, "لا تخلّونها وحدها", "K", 76, 540, 1800, RED)
    return cv


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", type=int, default=2160)
    a = ap.parse_args()
    f.setres(a.res)
    v.load()
    for name, fn in (("cover", cover), ("invite_story", invite), ("tag_story", tag)):
        img = (np.clip(fn(), 0, 1) * 255 + 0.5).astype(np.uint8)
        p = v.OUT / f"Ruqayya_v13_{name}.jpg"
        Image.fromarray(img).save(p, quality=95)
        print("wrote", p)


if __name__ == "__main__":
    main()

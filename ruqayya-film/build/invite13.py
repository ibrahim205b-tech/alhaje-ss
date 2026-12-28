"""v13 single invite story (4K, 9:16): two tall portrait panels from Hisham Al-Dhahabi's and
Murtadha Hisham's own clips, and one ask: lead Ruqayya's campaign and carry her voice.
Usage: python3 build/invite13.py"""
import cv2
import numpy as np
from PIL import Image

import film12 as f
import film13 as v

INK = np.asarray(v.INK, np.float32)
CR = (0.957, 0.937, 0.898)
SOFT = (0.70, 0.74, 0.83)
RED = v.RED


def panel(cv, img, x0, y0, x1, y1, fx, fy, name, handle):
    K = f.K
    w, h = int((x1 - x0) * K), int((y1 - y0) * K)
    ph = v.fit(img, w, h, fy, fx)
    g = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
    shade = np.clip((g - 0.55) / 0.45, 0, 1) ** 1.4 * 0.85
    ph = ph * (1 - shade) + INK * shade
    m = f.rrect(w, h, int(40 * K))
    X0, Y0 = int(x0 * K), int(y0 * K)
    reg = cv[Y0:Y0 + h, X0:X0 + w]
    reg += (ph - reg) * m[..., None]
    f.frame_line(cv, x0, y0, x1, y1, 40, CR, 0.25, th=2)
    cx = (x0 + x1) / 2
    f.text(cv, name, "KX", 36, cx, y1 - 108, CR)
    f.text(cv, handle, "PB", 32, cx, y1 - 56, (1.0, 0.55, 0.5))


def build():
    cv = np.empty((f.H, f.W, 3), np.float32)
    cv[:] = INK
    # header
    f.frame_line(cv, 380, 112, 700, 184, 36, RED, 1.0, th=3)
    f.text(cv, "دعوة خاصة", "KX", 38, 540, 148, CR)
    hisham = v.clip_frame("hisham_a", 50)
    murtadha = v.clip_frame("murtadha_a", 80)
    panel(cv, hisham, 553, 240, 1020, 1150, 0.55, 0.32, "أستاذ هشام الذهبي", "@husham.althahabi")
    panel(cv, murtadha, 60, 240, 527, 1150, 0.42, 0.62, "مرتضى هشام الذهبي", "@jr_husham")
    # red joint
    f.disc(cv, 540, 1150, 46, RED)
    f.text(cv, "+", "K", 70, 540, 1156, CR)
    # the ask
    f.text(cv, "بادروا", "K", 180, 540, 1345, CR)
    f.text(cv, "بحملة رقية", "K", 108, 540, 1525, CR)
    f.box(cv, 170, 1615, 910, 1755, 70, RED)
    f.text(cv, "ووصّلوا صوتها", "K", 80, 540, 1685, CR)
    f.text(cv, "رقية لؤي · كربلاء", "PB", 34, 540, 1850, SOFT)
    return cv


def main():
    f.setres(2160)
    v.load()
    img = (np.clip(build(), 0, 1) * 255 + 0.5).astype(np.uint8)
    p = v.OUT / "Ruqayya_v13_invite.jpg"
    Image.fromarray(img).save(p, quality=95)
    print("wrote", p)


if __name__ == "__main__":
    main()

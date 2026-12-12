"""Story image for followers: comment the five creators' handles under Ruqayya's video (v11 design).
Paper & crimson, the creators' own profile pictures, an empty frame for the link sticker.
Usage: python3 build/tagpost11.py"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import film11 as v  # noqa: E402

f = v.f
W, H = v.W, v.H
CRIM, INKT, WHITE, GREY = v.CRIM, v.INKT, v.WHITE, v.GREY


def card_shadow(cv, x0, y0, x1, y1, r, a=0.18):
    sm = cv2.GaussianBlur(f.rrect_mask(W, H, x0, y0 + 22, x1, y1 + 22, r), (0, 0), 28)
    cv *= (1 - a * sm)[..., None]


def dashed_box(cv, x0, y0, x1, y1, col, dash=46, gap=26, th=9):
    x = x0 + 40
    while x < x1 - 40:
        e = min(x + dash, x1 - 40)
        f.hline(cv, x, e, y0, col, 1.0, th=th)
        f.hline(cv, x, e, y1, col, 1.0, th=th)
        x += dash + gap
    y = y0 + 40
    while y < y1 - 40:
        e = min(y + dash, y1 - 40)
        f.vline(cv, x0, y, e, col, 1.0, th=th)
        f.vline(cv, x1, y, e, col, 1.0, th=th)
        y += dash + gap
    for cx, cy in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        f.disc(cv, cx, cy, th * 0.9, col, 1.0)


def story():
    v.load11()
    cv = v.C["paper"].copy()
    v.pill_text(cv, "خطوة بسيطة منك", "S", 66, W / 2, 230, INKT, WHITE)
    f.static_text(cv, "علّق بيوزرات هالخمسة", "B", 132, W / 2, 400, INKT, sh=0)
    f.static_text(cv, "تحت فيديو رقية", "B", 132, W / 2, 585, CRIM, sh=0)
    # steps
    steps = ["٣  شارك الفيديو", "٢  علّق باليوزرات", "١  افتح الرابط"]
    xs = [W / 2 - 620, W / 2, W / 2 + 620]
    for x, s in zip(xs, steps):
        v.pill_text(cv, s, "M", 54, x, 830, WHITE, INKT, padx=0.6)
    # five cards
    x0, x1 = 150, W - 150
    y = 1000
    ch, gap = 300, 28
    for i, p in enumerate(v.PEOPLE):
        y0, y1 = y + i * (ch + gap), y + i * (ch + gap) + ch
        card_shadow(cv, x0, y0, x1, y1, 48)
        v.fill_rrect(cv, x0, y0, x1, y1, 48, WHITE, 1.0)
        f.vline(cv, x1 - 4, y0 + 60, y1 - 60, CRIM, 1.0, th=10)
        cx, cy = x1 - 190, (y0 + y1) / 2
        v.avatar(cv, i, cx, cy, 112, 1.0, ring=CRIM, ring_a=0.9, ring_th=7)
        f.static_text(cv, p["name"], "S", 80, x1 - 360, y0 + 52, INKT, align="right", sh=0)
        a, pad, adv, asc = f.glyph(p["handle"], "M", 64)
        hw = adv + 76
        v.fill_rrect(cv, x1 - 360 - hw, y0 + 172, x1 - 360, y0 + 262, 45, CRIM, 1.0)
        f.blit(cv, a, int(x1 - 360 - hw / 2 - adv / 2 - pad), int(y0 + 217 - asc * 0.56 - pad), WHITE)
        # number badge
        f.disc(cv, x0 + 110, cy, 62, INKT, 1.0)
        f.ltr_text(cv, str(i + 1), "B", 72, x0 + 110, cy - 50, WHITE)
    # link frame
    ly = y + 5 * (ch + gap) + 30
    v.pill_text(cv, "رابط الفيديو هنا ↓", "S", 62, W / 2, ly, CRIM, WHITE)
    bx0, by0, bx1, by1 = W / 2 - 760, ly + 150, W / 2 + 760, ly + 450
    v.fill_rrect(cv, bx0, by0, bx1, by1, 44, WHITE, 0.55)
    dashed_box(cv, bx0, by0, bx1, by1, CRIM)
    f.static_text(cv, "تعليقك ممكن يوصّل صوتها", "M", 70, W / 2, by1 + 90, INKT, sh=0)
    f.static_text(cv, "لا تخلّونها وحدها", "B", 96, W / 2, by1 + 200, CRIM, sh=0)
    cv *= f.G["VIG"] * 0.5 + 0.5
    return np.clip(cv, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    out = v.OUT
    out.mkdir(parents=True, exist_ok=True)
    im = Image.fromarray(story())
    im.save(out / "Ruqayya_v11_tag_story_2160x3840.png")
    im.resize((1080, 1920), Image.LANCZOS).save(out / "Ruqayya_v11_tag_story_1080x1920.jpg", quality=95)
    print("ok")

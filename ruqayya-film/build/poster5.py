"""Story poster: tomorrow we publish the fifth video on Ruqayya - interact in the first two hours.
Same identity as the v9 film (Midnight & Ivory, Alexandria, rose accent). Only the user's own photo."""
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import film9 as f  # noqa: E402

W, H = f.W, f.H


def arc(cv, x, y, r, a0, a1, col, alpha, th):
    n = max(8, int(abs(a1 - a0) * r / 3))
    for s in np.linspace(a0, a1, n):
        f.disc(cv, x + r * math.cos(s), y + r * math.sin(s), th / 2, col, alpha, soft=1.2)


def chip(cv, text, x_right, y, size=74):
    w = f.word_w(text, "M", size) if " " not in text else sum(f.word_w(t, "M", size) for t in text.split())
    pw, ph = w + 150, size + 92
    x0 = x_right - pw
    m = f.rrect_mask(W, H, x0, y, x_right, y + ph, ph / 2)
    cv += (f.INK2 * 1.5 - cv) * (m * 0.9)[..., None]
    f.rrect_stroke(cv, x0, y, x_right, y + ph, ph / 2, f.IVORY, 0.45, th=4)
    f.static_text(cv, text, "M", size, x_right - 75, y + 30, f.IVORY, 1.0, align="right", sh=0)
    return pw


def main():
    f.load()
    cv = f.cam(f.G["hand"], 0.46, 0.60, 1.25)
    g = np.linspace(0, 1, H, dtype=np.float32)
    k = np.clip((g - 0.27) / 0.27, 0, 1) ** 1.3
    cv = cv * (1 - 0.94 * k)[:, None, None] + f.G["INKBG"] * (0.94 * k)[:, None, None]
    cv *= (1 - 0.40 * np.clip(1 - g / 0.14, 0, 1) ** 2)[:, None, None]
    R = W - 160

    # eyebrow
    y = 1330
    f.hline(cv, R - 110, R, y + 44, f.ROSE, 1.0, th=6)
    f.static_text(cv, "باچر · الفيديو الخامس", "M", 80, R - 150, y, f.ROSE, 1.0, align="right", sh=0.5)
    # time badge
    bx0, by0, bx1, by1 = 160, y - 40, 700, y + 120
    m = f.rrect_mask(W, H, bx0, by0, bx1, by1, 80)
    cv += (f.INK * 0.9 - cv) * (m * 0.85)[..., None]
    f.rrect_stroke(cv, bx0, by0, bx1, by1, 80, f.ROSE, 0.95, th=5)
    f.ltr_text(cv, "8:00", "S", 104, bx0 + 175, y - 18, f.IVORY, 1.0)
    f.static_text(cv, "الساعة", "M", 58, bx1 - 50, y + 10, f.ROSE, 1.0, align="right", sh=0)
    # headline
    f.static_text(cv, "رقية تحتاج", "B", 210, R, y + 170, f.IVORY, 1.0, align="right", sh=0.6)
    f.static_text(cv, "وقفتكم", "L", 230, R, y + 450, f.IVORY, 1.0, align="right", sh=0.6)
    f.vline(cv, W - 105, y + 210, y + 700, f.ROSE, 1.0, th=10)
    # body
    f.static_text(cv, "راح ننشر فيديو جديد عن حالة رقية،", "M", 80, R, y + 830, f.IVORY, 0.95, align="right", sh=0)
    f.static_text(cv, "ونحتاج تفاعلكم وياه", "M", 80, R, y + 950, f.IVORY, 0.95, align="right", sh=0)

    # the two hours: a clock ring with a two-hour arc
    cy, cx, r = 2700, 470, 270
    f.ring(cv, cx, cy, r, f.IVORY, 0.22, th=6)
    for hh in range(12):
        a = -math.pi / 2 + hh * math.pi / 6
        f.disc(cv, cx + (r - 40) * math.cos(a), cy + (r - 40) * math.sin(a), 6, f.IVORY, 0.45)
    arc(cv, cx, cy, r, -math.pi / 2, -math.pi / 2 + math.pi / 3, f.ROSE, 1.0, 22)
    f.static_text(cv, "ساعتين", "S", 96, cx, cy - 70, f.IVORY, 1.0, sh=0)
    f.static_text(cv, "أول ساعتين", "B", 150, R, 2470, f.ROSE, 1.0, align="right", sh=0)
    f.static_text(cv, "من النشر هي الأهم", "M", 84, R, 2680, f.IVORY, 1.0, align="right", sh=0)
    f.static_text(cv, "تفاعلكم بيها يوصّل قصتها", "M", 66, R, 2820, f.MUTED, 1.0, align="right", sh=0)
    f.static_text(cv, "لأكبر عدد من الناس", "M", 66, R, 2915, f.MUTED, 1.0, align="right", sh=0)

    # what to do
    y2, x = 3160, R
    for t in ("شاهد للنهاية", "علّق", "شارك", "احفظ"):
        x -= chip(cv, t, x, y2) + 36
    f.static_text(cv, "لا تخلّونها وحدها", "S", 104, W / 2, 3470, f.IVORY, 1.0, sh=0)

    rng = np.random.default_rng(5)
    cv += cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7)[..., None] * 2.6
    out = np.clip(cv, 0, 255).astype(np.uint8)
    o = f.OUT / "poster5"
    o.mkdir(parents=True, exist_ok=True)
    Image.fromarray(out).save(o / "Ruqayya_video5_story_2160x3840.png", optimize=True)
    Image.fromarray(out).save(o / "Ruqayya_video5_story_2160x3840.jpg", quality=95)
    Image.fromarray(out).resize((1080, 1920), Image.LANCZOS).save(o / "Ruqayya_video5_story_1080x1920.jpg", quality=94)
    print("poster ok")


if __name__ == "__main__":
    main()

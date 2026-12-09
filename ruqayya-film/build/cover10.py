"""v10 cover: the countdown, the seven figures the appeal is addressed to, and Ruqayya's own photo.
Real photos only (no compositing of people into a shared scene, no retouching). Key elements sit
inside the centre 3:4 area so the profile-grid crop keeps them."""
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import film10 as v  # noqa: E402

f, cb = v.f, v.cb
W, H = v.W, v.H
GOLD, IVORY, MUTED = v.GOLD, v.IVORY, v.MUTED


def circle(cv, img, cx, cy, d, ring_col, ring_a, th=6):
    t = cv2.resize(img, (d, d), interpolation=cv2.INTER_AREA if img.shape[0] > d else cv2.INTER_CUBIC)
    v.put(cv, t.astype(np.float32), cx - d / 2, cy - d / 2, 1.0, r=d // 2, stroke=ring_col, sa=ring_a, sth=th)


def cover():
    v.load10()
    cv = f.G["INKBG"].copy()
    # her photo, lower half, rising out of the ink
    PH0 = 1640                                   # the photo occupies y >= PH0, framed on her fist and wrist
    ph = np.zeros((H, W, 3), np.float32)
    ph[PH0:] = f.cam(f.G["wrist"], 0.42, 0.355, 1.0, out_w=W, out_h=H - PH0)
    g = np.linspace(0, 1, H, dtype=np.float32)
    m = np.clip((g - PH0 / H - 0.01) / 0.14, 0, 1) ** 1.4
    shade = 1 - 0.55 * np.clip((g - 0.72) / 0.28, 0, 1) ** 1.3       # darker toward the bottom for type
    cv = cv * (1 - m[:, None, None]) + ph * (m * shade)[:, None, None]

    # eyebrow
    R = W / 2
    f.hline(cv, R - 380, R - 300, 420, GOLD, 1.0, th=5)
    f.hline(cv, R + 300, R + 380, 420, GOLD, 1.0, th=5)
    f.static_text(cv, "رسالة من كربلاء", "M", 76, R, 375, GOLD, 1.0, sh=0)

    # the countdown
    cx, cy, rr = W / 2, 880, 300
    f.disc(cv, cx, cy, rr + 70, GOLD, 0.06)
    f.ring(cv, cx, cy, rr, IVORY, 0.18, th=10)
    cb.arc(cv, cx, cy, rr, -math.pi / 2, -math.pi / 2 + 2 * math.pi * 0.999, GOLD, 1.0, 26)
    f.ltr_text(cv, "0:40", "S", 210, cx, cy - 130, IVORY, 1.0)
    f.static_text(cv, "ثانية", "M", 70, cx, cy + 105, GOLD, 1.0, sh=0)

    # headline
    f.static_text(cv, "ممكن تغيّر", "S", 150, W / 2, 1300, IVORY, 1.0, sh=0)
    a, pad, adv, asc = f.glyph("حياة رقية", "B", 210)
    f.blit(cv, a, int(W / 2 - adv / 2 - pad), int(1480 - pad), GOLD, 1.0)

    # the seven: minister in the centre, larger
    order = [5, 3, 1, 0, 2, 4, 6]          # visual order R->L around the centre
    ds = [230, 230, 230, 330, 230, 230, 230]
    gap = 34
    total = sum(ds) + gap * 6
    x = W / 2 + total / 2
    yc = 1990
    for k, d in zip(order, ds):
        cxk = x - d / 2
        circle(cv, v.C["avatar"][k], cxk, yc, d, GOLD if k == 0 else IVORY, 0.95 if k == 0 else 0.55,
               th=8 if k == 0 else 5)
        x -= d + gap
    f.dark_patch(cv, 500, yc + 200, W - 500, yc + 430, 0.45, soft=120)
    f.static_text(cv, "نناشد معالي وزير الاتصالات", "M", 70, W / 2, yc + 220, IVORY, 0.95, sh=0.5)
    f.static_text(cv, "وأصوات تگدر توصل قصتها", "M", 70, W / 2, yc + 320, IVORY, 0.95, sh=0.5)

    # close
    f.dark_patch(cv, 250, 2900, W - 250, 3360, 0.45, soft=170)
    f.static_text(cv, "لا تخلّونها وحدها", "B", 168, W / 2, 2960, IVORY, 1.0, sh=0.7)
    f.hline(cv, W / 2 - 90, W / 2 + 90, 3230, GOLD, 1.0, th=5)
    f.static_text(cv, "شاهد الفيديو للنهاية", "M", 66, W / 2, 3270, GOLD, 1.0, sh=0.6)

    cv *= f.G["VIG"]
    rng = np.random.default_rng(11)
    cv += cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7)[..., None] * 2.2
    return np.clip(cv, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    out = v.OUT
    im = Image.fromarray(cover())
    im.save(out / "Ruqayya_v10_COVER_2160x3840.png", optimize=True)
    im.resize((1080, 1920), Image.LANCZOS).save(out / "Ruqayya_v10_COVER_1080x1920.jpg", quality=94)
    print("ok")

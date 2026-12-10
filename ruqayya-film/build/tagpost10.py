"""v10 story: ask followers to comment with the usernames of the people the appeal is addressed to,
with an empty frame left for the Instagram link sticker. Handles are public accounts; a person whose
account could not be confirmed is shown by name only (None) until the user supplies the handle."""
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
GOLD, IVORY, MUTED, INK2 = v.GOLD, v.IVORY, v.MUTED, v.INK2

# (index in cb.PEOPLE, display name, handle or None)
ROWS = [
    (0, "معالي وزير الاتصالات مصطفى سند", "@m_j_sanad"),
    (1, "الإعلامي علي الخالدي", "@alialkalede"),
    (2, "توفي العزاوي", "@tofe_alazaoy"),
    (3, "اللاعب أيمن حسين", "@aymanhussen9"),
    (4, "يوسف مازن", "@780o"),
    (5, "هدى يوسف", "@hud_a96"),
    (6, "خالد عمران", "@khalidimranofficial"),
]


def dashed_rrect(cv, x0, y0, x1, y1, r, col, alpha, th=6, dash=34, gapl=22):
    def seg_h(y, xa, xb):
        x = xa
        while x < xb:
            f.hline(cv, x, min(x + dash, xb), y, col, alpha, th=th)
            x += dash + gapl

    def seg_v(x, ya, yb):
        y = ya
        while y < yb:
            f.vline(cv, x, y, min(y + dash, yb), col, alpha, th=th)
            y += dash + gapl
    seg_h(y0, x0 + r, x1 - r)
    seg_h(y1, x0 + r, x1 - r)
    seg_v(x0, y0 + r, y1 - r)
    seg_v(x1, y0 + r, y1 - r)
    for cx, cy, a0 in [(x1 - r, y0 + r, -math.pi / 2), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, math.pi / 2),
                       (x0 + r, y0 + r, math.pi)]:
        cb.arc(cv, cx, cy, r, a0, a0 + math.pi / 2, col, alpha, th)


def avatar(cv, k, cx, cy, d, col, a, th):
    t = cv2.resize(v.C["avatar"][k], (d, d), interpolation=cv2.INTER_AREA)
    v.put(cv, t.astype(np.float32), cx - d / 2, cy - d / 2, 1.0, r=d // 2, stroke=col, sa=a, sth=th)


def story():
    v.load10()
    cv = f.G["INKBG"].copy()
    # header
    f.hline(cv, W / 2 - 470, W / 2 - 390, 335, GOLD, 1.0, th=5)
    f.hline(cv, W / 2 + 390, W / 2 + 470, 335, GOLD, 1.0, th=5)
    f.static_text(cv, "خطوة بسيطة منك", "M", 74, W / 2, 285, GOLD, 1.0, sh=0)
    f.static_text(cv, "علّق بيوزرات هالأشخاص", "B", 136, W / 2, 420, IVORY, 1.0, sh=0)
    f.static_text(cv, "تحت فيديو رقية", "B", 136, W / 2, 610, GOLD, 1.0, sh=0)
    f.static_text(cv, "حتى توصلهم قصتها ويشوفون المناشدة", "M", 70, W / 2, 820, IVORY, 0.85, sh=0)

    # rows
    x0, x1 = 140, W - 140
    top, rh, gp = 1000, 232, 26
    for i, (k, name, handle) in enumerate(ROWS):
        y0 = top + i * (rh + gp)
        y1 = y0 + rh
        lead = i == 0
        m = f.rrect_mask(W, H, x0, y0, x1, y1, 44)
        cv += (INK2 * (1.45 if lead else 1.25) - cv) * (m * 0.85)[..., None]
        f.rrect_stroke(cv, x0, y0, x1, y1, 44, GOLD if lead else IVORY, 0.9 if lead else 0.16, th=5 if lead else 3)
        d = 176
        avatar(cv, k, x1 - 40 - d / 2, (y0 + y1) / 2, d, GOLD if lead else IVORY, 0.9 if lead else 0.5, 6 if lead else 4)
        tx = x1 - 40 - d - 36
        if handle:
            f.static_text(cv, name, "S", 64 if lead else 70, tx, y0 + 38, IVORY, 1.0, align="right", sh=0, maxw=1500)
            f.ltr_text(cv, handle, "M", 66, tx, y0 + 134, GOLD, 1.0, align="right")
        else:
            f.static_text(cv, name, "S", 70, tx, (y0 + y1) / 2 - 52, IVORY, 1.0, align="right", sh=0)
        # copy cue on the reading end
        f.static_text(cv, str(i + 1), "L", 84, x0 + 80, (y0 + y1) / 2 - 62, MUTED, 0.6, sh=0)

    # link sticker frame
    ly0 = top + 7 * (rh + gp) + 110
    f.static_text(cv, "رابط الفيديو", "M", 66, W / 2, ly0 - 10, MUTED, 1.0, sh=0)
    bx0, bx1 = W / 2 - 720, W / 2 + 720
    by0, by1 = ly0 + 100, ly0 + 100 + 330
    dashed_rrect(cv, bx0, by0, bx1, by1, 60, GOLD, 0.9)
    m = f.rrect_mask(W, H, bx0, by0, bx1, by1, 60)
    cv += (GOLD * 0.25 + INK2 * 0.75 - cv) * (m * 0.22)[..., None]

    f.static_text(cv, "تعليقك ممكن يوصّل صوتها", "S", 84, W / 2, by1 + 110, IVORY, 1.0, sh=0)
    f.static_text(cv, "لا تخلّونها وحدها", "M", 66, W / 2, by1 + 230, GOLD, 1.0, sh=0)

    cv *= f.G["VIG"]
    rng = np.random.default_rng(12)
    cv += cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7)[..., None] * 2.2
    return np.clip(cv, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    im = Image.fromarray(story())
    im.save(v.OUT / "Ruqayya_v10_tag_story_2160x3840.png", optimize=True)
    im.resize((1080, 1920), Image.LANCZOS).save(v.OUT / "Ruqayya_v10_tag_story_1080x1920.jpg", quality=94)
    print("ok")

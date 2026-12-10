"""v10 story: ask followers to comment with the usernames of the people the appeal is addressed to,
with an empty frame left for the Instagram link sticker. Handles are public accounts (two supplied
by the user). Real photos only. Key content stays clear of the story UI bars at top and bottom."""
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
GOLD, IVORY, MUTED, INK, INK2 = v.GOLD, v.IVORY, v.MUTED, v.f.INK, v.INK2
GOLD_D = np.array((176, 136, 72), np.float32)

# (index in cb.PEOPLE, role or None, name, handle)
ROWS = [
    (0, "معالي وزير الاتصالات", "السيد مصطفى سند", "@m_j_sanad"),
    (1, "إعلامي", "علي الخالدي", "@alialkalede"),
    (2, None, "توفي العزاوي", "@tofe_alazaoy"),
    (3, "لاعب", "أيمن حسين", "@aymanhussen9"),
    (4, None, "يوسف مازن", "@780o"),
    (5, None, "هدى يوسف", "@hud_a96"),
    (6, None, "خالد عمران", "@khalidimranofficial"),
]


# ----------------------------------------------------------------------------- primitives
def fill_rrect(cv, x0, y0, x1, y1, r, col_top, col_bot, alpha):
    m = f.rrect_mask(W, H, x0, y0, x1, y1, r)
    Y0, Y1 = int(max(0, y0 - 2)), int(min(H, y1 + 2))
    g = np.clip((np.arange(Y0, Y1, dtype=np.float32) - y0) / max(1, y1 - y0), 0, 1)[:, None, None]
    col = col_top + (col_bot - col_top) * g
    reg = cv[Y0:Y1]
    reg += (col - reg) * (m[Y0:Y1] * alpha)[..., None]


def soft_shadow(cv, x0, y0, x1, y1, r, amt=0.55, blur=40, dy=22):
    pad = blur * 3
    X0, Y0, X1, Y1 = int(max(0, x0 - pad)), int(max(0, y0 - pad + dy)), int(min(W, x1 + pad)), int(min(H, y1 + pad + dy))
    m = f.rrect_mask(X1 - X0, Y1 - Y0, x0 - X0, y0 - Y0 + dy, x1 - X0, y1 - Y0 + dy, r)
    m = cv2.GaussianBlur(m, (0, 0), blur)
    cv[Y0:Y1, X0:X1] *= (1 - amt * m)[..., None]


def glow(cv, cx, cy, rx, ry, col, amt):
    X0, Y0, X1, Y1 = int(max(0, cx - rx * 2)), int(max(0, cy - ry * 2)), int(min(W, cx + rx * 2)), int(min(H, cy + ry * 2))
    yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
    d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    m = np.exp(-d * 1.6) * amt
    cv[Y0:Y1, X0:X1] += (col - cv[Y0:Y1, X0:X1]) * m[..., None]


def avatar(cv, k, cx, cy, d, ring, ra, th):
    t = cv2.resize(v.C["avatar"][k], (d, d), interpolation=cv2.INTER_AREA)
    soft_shadow(cv, cx - d / 2, cy - d / 2, cx + d / 2, cy + d / 2, d / 2, amt=0.5, blur=14, dy=8)
    v.put(cv, t.astype(np.float32), cx - d / 2, cy - d / 2, 1.0, r=d // 2, stroke=ring, sa=ra, sth=th)


def pill(cv, text, size, x_right, y_mid, fg, bg, bga, stroke=None, sa=0.0, fk="M", ltr=False, padx=None):
    a, pad, adv, asc = f.glyph(text, fk, size)
    padx = padx or size * 0.62
    h = size * 1.55
    x0, x1 = x_right - adv - 2 * padx, x_right
    y0, y1 = y_mid - h / 2, y_mid + h / 2
    m = f.rrect_mask(W, H, x0, y0, x1, y1, h / 2)
    cv += (bg - cv) * (m * bga)[..., None]
    if stroke is not None:
        f.rrect_stroke(cv, x0, y0, x1, y1, h / 2, stroke, sa, th=3)
    # centre on the real ink bounds (Latin: ignore descenders so the x-height sits mid-pill)
    rows = np.where(a.max(1) > 0.25)[0]
    top_i = rows[0]
    bot_i = (pad + asc) if ltr else rows[-1]
    f.blit(cv, a, int(round(x1 - padx - adv - pad)), int(round(y_mid - (top_i + bot_i) / 2)), fg, 1.0)
    return x0


def dashed_rrect(cv, x0, y0, x1, y1, r, alpha, th=6, dash=40, gapl=24):
    """dashed outline with a gentle gold gradient along y"""
    def col_at(y):
        k = (y - y0) / max(1, y1 - y0)
        return GOLD + (GOLD_D - GOLD) * k

    def seg_h(y, xa, xb):
        x = xa
        while x < xb:
            f.hline(cv, x, min(x + dash, xb), y, col_at(y), alpha, th=th)
            x += dash + gapl

    def seg_v(x, ya, yb):
        y = ya
        while y < yb:
            f.vline(cv, x, y, min(y + dash, yb), col_at(y), alpha, th=th)
            y += dash + gapl
    seg_h(y0, x0 + r, x1 - r)
    seg_h(y1, x0 + r, x1 - r)
    seg_v(x0, y0 + r, y1 - r)
    seg_v(x1, y0 + r, y1 - r)
    for cx, cy, a0 in [(x1 - r, y0 + r, -math.pi / 2), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, math.pi / 2),
                       (x0 + r, y0 + r, math.pi)]:
        cb.arc(cv, cx, cy, r, a0, a0 + math.pi / 2, col_at(cy), alpha, th)


def chevron_down(cv, cx, cy, s, col, a, th=6):
    for q in np.linspace(0, 1, 40):
        f.disc(cv, cx - s + s * q, cy - s / 2 + s * q * 0.9, th / 2, col, a, soft=1.0)
        f.disc(cv, cx + s - s * q, cy - s / 2 + s * q * 0.9, th / 2, col, a, soft=1.0)


def num_badge(cv, n, cx, cy, r, col, a, size):
    f.ring(cv, cx, cy, r, col, a, th=4)
    f.ltr_text(cv, str(n), "S", size, cx, cy - size * 0.62, col, a)


# ----------------------------------------------------------------------------- layout
def story():
    v.load10()
    cv = f.G["INKBG"].copy()
    # depth: her photo, far behind, very soft; warm light from the top
    back = f.cam(f.G["wrist"], 0.42, 0.40, 1.0)
    back = cv2.GaussianBlur(back, (0, 0), 46)
    g = np.linspace(0, 1, H, dtype=np.float32)
    wb = (0.16 * np.clip((g - 0.55) / 0.45, 0, 1) ** 1.2)[:, None, None]
    cv = cv * (1 - wb) + back * wb
    glow(cv, W / 2, 380, 1100, 520, GOLD, 0.075)
    rng = np.random.default_rng(3)
    for _ in range(26):                                   # fine dust of light, very quiet
        f.disc(cv, rng.uniform(80, W - 80), rng.uniform(120, 1000), rng.uniform(2, 4.5), GOLD, rng.uniform(0.08, 0.25))

    # header
    pill(cv, "خطوة بسيطة منك", 58, W / 2 + f.glyph("خطوة بسيطة منك", "M", 58)[2] / 2 + 36, 330,
         GOLD, GOLD, 0.10, stroke=GOLD, sa=0.55)
    f.static_text(cv, "علّق بيوزرات هالأشخاص", "B", 138, W / 2, 440, IVORY, 1.0, sh=0)
    f.static_text(cv, "تحت فيديو رقية", "B", 138, W / 2, 628, GOLD, 1.0, sh=0)
    f.static_text(cv, "حتى توصلهم قصتها ويشوفون المناشدة", "M", 64, W / 2, 845, IVORY, 0.72, sh=0)

    # steps strip (RTL: first step on the right)
    steps = ["افتح الرابط", "علّق باليوزرات", "شارك الفيديو"]
    sy = 1015
    seg = (W - 2 * 150) / 3
    for i, s in enumerate(steps):
        cxs = W - 150 - seg * (i + 0.5)
        a, pad, adv, asc = f.glyph(s, "M", 56)
        block = adv + 34 + 76
        right = cxs + block / 2
        num_badge(cv, i + 1, right - 38, sy, 38, GOLD, 0.95, 46)
        f.static_text(cv, s, "M", 56, right - 76 - 30, sy - 40, IVORY, 0.92, align="right", sh=0)
        if i < 2:
            xx = W - 150 - seg * (i + 1)
            for q in range(3):
                f.disc(cv, xx - 22 + q * 22, sy, 4.5, GOLD, 0.45)

    # cards
    x0, x1 = 130, W - 130
    y = 1110
    for i, (k, role, name, handle) in enumerate(ROWS):
        lead = i == 0
        h = 300 if lead else 206
        y0, y1 = y, y + h
        r = 52 if lead else 44
        soft_shadow(cv, x0, y0, x1, y1, r, amt=0.55 if lead else 0.45, blur=36 if lead else 26, dy=20 if lead else 14)
        if lead:
            glow(cv, (x0 + x1) / 2, (y0 + y1) / 2, 1000, 220, GOLD, 0.07)
            fill_rrect(cv, x0, y0, x1, y1, r, INK2 * 1.75 + GOLD * 0.05, INK2 * 1.20, 0.96)
            f.rrect_stroke(cv, x0, y0, x1, y1, r, GOLD, 0.95, th=5)
        else:
            fill_rrect(cv, x0, y0, x1, y1, r, INK2 * 1.55, INK2 * 1.12, 0.93)
            f.rrect_stroke(cv, x0, y0, x1, y1, r, IVORY, 0.13, th=3)
        f.hline(cv, x0 + r, x1 - r, y0 + 3, IVORY, 0.10 if not lead else 0.18, th=2)   # top light edge
        d = 214 if lead else 150
        acx, acy = x1 - 34 - d / 2, (y0 + y1) / 2
        avatar(cv, k, acx, acy, d, GOLD if lead else IVORY, 0.95 if lead else 0.45, 7 if lead else 4)
        tx = acx - d / 2 - 40
        if lead:
            f.static_text(cv, role, "M", 50, tx, y0 + 40, GOLD, 1.0, align="right", sh=0)
            f.static_text(cv, name, "B", 80, tx, y0 + 98, IVORY, 1.0, align="right", sh=0)
            pill(cv, handle, 56, tx + 6, y0 + 238, GOLD, GOLD, 0.16, stroke=GOLD, sa=0.35, ltr=True)
        else:
            f.static_text(cv, name, "S", 64, tx, y0 + 18, IVORY, 1.0, align="right", sh=0)
            if role:
                nw = f.layout(name.split(), "S", 64, 2000)[0][1]
                pill(cv, role, 38, tx - nw - 26, y0 + 66, GOLD, GOLD, 0.12, padx=20)
            pill(cv, handle, 52, tx + 6, y0 + 158, GOLD, GOLD, 0.13, ltr=True)
        num_badge(cv, i + 1, x0 + 86, (y0 + y1) / 2, 40, MUTED, 0.55, 46)
        y = y1 + (24 if lead else 16)

    # link sticker frame
    ly = y + 60
    lab = "رابط الفيديو"
    lw = f.glyph(lab, "M", 56)[2]
    pill(cv, lab, 56, W / 2 + lw / 2 + 36, ly, IVORY, INK2 * 1.6, 0.9, stroke=IVORY, sa=0.2)
    chevron_down(cv, W / 2, ly + 92, 26, GOLD, 0.9, th=7)
    bx0, bx1 = W / 2 - 740, W / 2 + 740
    by0, by1 = ly + 135, ly + 135 + 290
    glow(cv, W / 2, (by0 + by1) / 2, 900, 260, GOLD, 0.05)
    fill_rrect(cv, bx0, by0, bx1, by1, 64, INK2 * 1.35 + GOLD * 0.04, INK2 * 1.05, 0.70)
    dashed_rrect(cv, bx0, by0, bx1, by1, 64, 0.95, th=6)

    # footer
    f.static_text(cv, "تعليقك ممكن يوصّل صوتها", "S", 76, W / 2, by1 + 70, IVORY, 1.0, sh=0)
    f.static_text(cv, "لا تخلّونها وحدها", "M", 56, W / 2, by1 + 185, GOLD, 1.0, sh=0)

    cv *= f.G["VIG"]
    rng = np.random.default_rng(12)
    cv += cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7)[..., None] * 2.0
    return np.clip(cv, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    im = Image.fromarray(story())
    im.save(v.OUT / "Ruqayya_v10_tag_story_2160x3840.png", optimize=True)
    im.resize((1080, 1920), Image.LANCZOS).save(v.OUT / "Ruqayya_v10_tag_story_1080x1920.jpg", quality=95)
    print("ok")

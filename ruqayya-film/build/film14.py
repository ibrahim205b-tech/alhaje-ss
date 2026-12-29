"""v14: an appeal to Tala Al-Khalil ("we need you to stand with us").
A new look: one solid warm-black background for the whole film, ivory and gold type,
rounded photo panels with gold hairlines, a countdown timer + progress line for the full
length, and smooth transitions (soft diagonal wipe, cross-zoom dissolve, eased slide with
motion blur, soft circle reveal). Donation details come from assets/v12/donate.json (gitignored).
Usage: python3 build/film14.py [--res 1080|2160] [--still t1,t2,...] [--out dir]"""
import argparse
import json
import math
import subprocess
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

import film12 as f

ROOT = Path(__file__).resolve().parent.parent
A12 = ROOT / "assets" / "v12"
A = ROOT / "assets" / "v14"
OUT = ROOT / "output" / "v14"
FPS = 30
DUR = 40.0
VO = 0.6

BG = np.array([0.055, 0.050, 0.047], np.float32)
CARD = (0.105, 0.097, 0.090)
IVORY = (0.97, 0.95, 0.91)
GOLD = (0.86, 0.71, 0.45)
MUTED = (0.58, 0.55, 0.51)
DIM = (0.25, 0.23, 0.21)
f.FK.update({"AX": "Alexandria-ExtraBold.ttf", "AB": "Alexandria-Bold.ttf", "AM": "Alexandria-Medium.ttf"})

P, eo, eio = f.P, f.eo, f.eio


def T(x):
    return x + VO


# ---------------------------------------------------------------- media
M = {}


def load():
    if M:
        return

    def rd(p):
        return cv2.cvtColor(cv2.imread(str(p)), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    for k in ["selfie", "clinic", "iv_hand", "report_2026-09-21"]:
        M[k] = rd(A12 / "source" / f"{k}.jpg")
    for k in ["tala_portrait", "tala_child", "tala_seated"]:
        M[k] = rd(A / "source" / f"{k}.png")
    M["donate"] = json.load(open(A12 / "donate.json"))
    M["tala_a"] = sorted((A / "work" / "frames" / "tala_a").glob("*.jpg"))


@lru_cache(maxsize=6)
def clip_frame(c, i):
    fs = M[c]
    p = fs[max(0, min(len(fs) - 1, i))]
    return cv2.cvtColor(cv2.imread(str(p)), cv2.COLOR_BGR2RGB).astype(np.float32) / 255


# ---------------------------------------------------------------- drawing
def blank():
    cv = np.empty((f.H, f.W, 3), np.float32)
    cv[:] = BG
    return cv


def fit(img, w, h, fy=0.5, fx=0.5):
    ih, iw = img.shape[:2]
    s = max(w / iw, h / ih)
    cw, ch = w / s, h / s
    x0 = min(max(0, fx * iw - cw / 2), iw - cw)
    y0 = min(max(0, fy * ih - ch / 2), ih - ch)
    crop = img[int(y0):int(y0 + ch), int(x0):int(x0 + cw)]
    return cv2.resize(crop, (int(w), int(h)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)


def paste(cv, im, m, X0, Y0, al=1.0):
    h, w = m.shape
    x0, y0 = max(0, X0), max(0, Y0)
    x1, y1 = min(f.W, X0 + w), min(f.H, Y0 + h)
    if x1 <= x0 or y1 <= y0 or al <= 0.003:
        return
    sub = im[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0]
    mm = m[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0, None] * al
    reg = cv[y0:y1, x0:x1]
    reg += (sub - reg) * mm


def panel(cv, img, x0, y0, x1, y1, fy=0.5, fx=0.5, z=1.0, al=1.0, rev=1.0, dim=1.0, r=34, frame=0.55):
    """rounded photo panel; rev opens it from the middle (0..1), z = slow push-in"""
    if al <= 0.003 or rev <= 0.003:
        return
    K = f.K
    w, h = int((x1 - x0) * K), int((y1 - y0) * K)
    big = fit(img, int(w * z), int(h * z), fy, fx)
    oy, ox = (big.shape[0] - h) // 2, (big.shape[1] - w) // 2
    im = big[oy:oy + h, ox:ox + w]
    if dim != 1.0:
        im = im * dim
    m = f.rrect(w, h, int(r * K))
    if rev < 1:
        yy = np.abs(np.arange(h, dtype=np.float32) - h / 2)
        m = m * np.clip((rev * h / 2 - yy) / (4 * K), 0, 1)[:, None]
    paste(cv, im, m, int(x0 * K), int(y0 * K), al)
    if frame:
        hh = (y1 - y0) * rev
        cy = (y0 + y1) / 2
        f.frame_line(cv, x0, cy - hh / 2, x1, cy + hh / 2, r, GOLD, frame * al, th=2)


def circle_photo(cv, img, cx, cy, r, fy=0.5, fx=0.5, al=1.0, z=1.0):
    K = f.K
    d = int(2 * r * K)
    big = fit(img, int(d * z), int(d * z), fy, fx)
    o = (big.shape[0] - d) // 2
    im = big[o:o + d, o:o + d]
    yy, xx = np.mgrid[0:d, 0:d].astype(np.float32)
    m = np.clip(d / 2 - 0.5 - np.sqrt((xx - d / 2 + .5) ** 2 + (yy - d / 2 + .5) ** 2), 0, 1)
    paste(cv, im, m, int(cx * K - d / 2), int(cy * K - d / 2), al)


def arc(cv, cx, cy, r, a0, a1, col, th=10, al=1.0):
    if a1 <= a0 or al <= 0.003:
        return
    K = f.K
    m = np.zeros((f.H, f.W), np.float32)
    cv2.ellipse(m, (int(cx * K * 16), int(cy * K * 16)), (int(r * K * 16), int(r * K * 16)), 0, a0, a1, 1.0,
                max(1, int(th * K)), cv2.LINE_AA, shift=4)
    cv += (np.asarray(col, np.float32) - cv) * (m * al)[..., None]


def hline(cv, x0, x1, y, p, col=GOLD, th=2, al=1.0, frm="c"):
    """hairline drawn from the centre (or from the right) to full length at p=1"""
    if p <= 0:
        return
    if frm == "c":
        c, hw = (x0 + x1) / 2, (x1 - x0) / 2 * p
        f.box(cv, c - hw, y - th / 2, c + hw, y + th / 2, 0, col, al)
    else:
        f.box(cv, x1 - (x1 - x0) * p, y - th / 2, x1, y + th / 2, 0, col, al)


def rise(cv, s, k, size, x, y, t, t0, col=IVORY, dur=0.5, align="c", al=1.0):
    p = P(t, t0, t0 + dur)
    if p <= 0:
        return
    e = eo(p)
    f.text(cv, s, k, size, x, y + 26 * (1 - e), col, al * min(1, p * 1.8), align=align, blur=5 * (1 - e))


def words(cv, items, y, size, t, k="AX", col=IVORY, hi=None, hicol=GOLD, gap=0.30, dur=0.42, al=1.0, maxw=940):
    """RTL line whose words rise in with the voice. items: [(word, t_in)]"""
    ws = [f.twidth(w, k, size) for w, _ in items]
    sp = size * gap
    total = sum(ws) + sp * (len(ws) - 1)
    if total > maxw:
        size = int(size * maxw / total)
        ws = [f.twidth(w, k, size) for w, _ in items]
        sp = size * gap
        total = sum(ws) + sp * (len(ws) - 1)
    x = 540 + total / 2
    for i, ((w, ti), ww) in enumerate(zip(items, ws)):
        p = P(t, ti, ti + dur)
        if p > 0:
            e = eo(p)
            c = hicol if hi and i in hi else col
            f.text(cv, w, k, size, x - ww / 2, y + 24 * (1 - e), c, al * min(1, p * 1.8),
                   scale=0.94 + 0.06 * e, blur=5 * (1 - e))
        x -= ww + sp


# ---------------------------------------------------------------- scenes
C1, C2, C3, C4, C5, C6, C7, C8 = (T(x) for x in (3.85, 7.85, 10.95, 15.76, 21.08, 24.40, 26.76, 31.90))


def s_open(t):
    cv = blank()
    rv = eio(P(t, 0.15, 1.15))
    panel(cv, M["tala_portrait"], 150, 170, 930, 1130, fy=0.42, z=1.10 - 0.08 * eo(P(t, 0.1, C1)), rev=rv)
    hline(cv, 380, 700, 1205, eio(P(t, 0.6, 1.2)))
    rise(cv, "رسالة إلى", "AM", 40, 540, 1260, t, T(-0.2), MUTED)
    words(cv, [("تاله", T(0.07)), ("الخليل", T(0.4))], 1365, 124, t)
    rise(cv, "@tala_alkhalil", "PB", 40, 540, 1475, t, T(0.7), GOLD)
    words(cv, [("إحنا", T(1.36)), ("اليوم…", T(1.72))], 1610, 58, t, k="AM", col=MUTED)
    words(cv, [("نحتاج", T(2.48)), ("وقفتچ", T(3.04))], 1750, 116, t, col=GOLD)
    return cv


def s_ruqayya(t):
    cv = blank()
    panel(cv, M["selfie"], 200, 170, 880, 1170, fy=0.5, z=1.08 - 0.07 * eo(P(t, C1, C2)))
    words(cv, [("رقية", T(3.92)), ("لؤي", T(4.4))], 1300, 132, t)
    p = eo(P(t, T(5.04), T(5.5)))
    if p > 0:
        w = f.twidth("بنية من كربلاء", "AM", 46) + 100
        f.frame_line(cv, 540 - w / 2, 1400, 540 + w / 2, 1490, 45, GOLD, 0.8 * p, th=2)
        f.disc(cv, 540 + w / 2 - 40, 1445, 9, GOLD, p)
        f.text(cv, "بنية من كربلاء", "AM", 46, 528, 1445 + 12 * (1 - p), IVORY, p)
    q = P(t, T(6.56), T(7.3))
    if q > 0:
        n = int(round(21 * eo(q)))
        al = min(1, q * 3)
        f.text(cv, str(n), "AX", 230, 650, 1690, GOLD, al, scale=0.9 + 0.1 * eo(q))
        rise(cv, "سنة", "AX", 84, 400, 1712, t, T(7.36))
        rise(cv, "عمرها", "AM", 40, 540, 1560, t, T(6.16), MUTED)
    return cv


def s_report(t):
    cv = blank()
    rep = M["report_2026-09-21"]
    x0, y0, x1, y1 = 90, 330, 990, 1500
    pz = eio(P(t, T(9.0), T(9.9)))
    s0, s1 = 900 / 1200 * 1.02, 2.25
    s = s0 + (s1 - s0) * pz
    fx, fy = 600 + (308 - 600) * pz, 800 + (662 - 800) * pz
    cx, cy = 540, 915
    K = f.K
    sub = np.empty((f.H, f.W, 3), np.float32)
    sub[:] = CARD
    f.affine(rep, fx, fy, s, 0, cx, cy, out=sub)
    # gold highlight over «خارج العراق» (source x 235..382, y 640..690) once the zoom has landed
    hp = eio(P(t, T(10.1), T(10.7)))
    if hp > 0:
        X1 = cx + (382 - fx) * s
        X0 = cx + (246 - fx) * s
        Y0, Y1 = cy + (618 - fy) * s, cy + (668 - fy) * s
        xr = X1 - (X1 - X0) * hp
        a0, a1, b0, b1 = int(xr * K), int(X1 * K), int(Y0 * K), int(Y1 * K)
        reg = sub[b0:b1, a0:a1]
        reg *= (0.55 + 0.45 * np.asarray((1.0, 0.86, 0.45), np.float32))
        f.box(sub, xr, Y1 + 4, X1, Y1 + 12, 4, GOLD, 1)
    w, h = int((x1 - x0) * K), int((y1 - y0) * K)
    paste(cv, sub[int(y0 * K):int(y0 * K) + h, int(x0 * K):int(x0 * K) + w], f.rrect(w, h, int(30 * K)),
          int(x0 * K), int(y0 * K))
    f.frame_line(cv, x0, y0, x1, y1, 30, GOLD, 0.55, th=2)
    words(cv, [("تقاريرها", T(7.92)), ("الطبية", T(8.52)), ("تگول:", T(8.92))], 235, 66, t, k="AB")
    words(cv, [("علاجها", T(9.56)), ("برّا", T(9.92)), ("العراق", T(10.16))], 1660, 108, t, hi={1, 2})
    rise(cv, "تقرير مستشفى الإمام الحسن المجتبى · كربلاء", "AM", 34, 540, 1790, t, T(10.5), MUTED)
    return cv


def s_months(t):
    cv = blank()
    cx, cy, R = 540, 760, 330
    no = eio(P(t, T(14.48), T(15.0)))                   # «وماكو أي جواب»: the ring goes cold
    for j in range(5):
        a0 = -90 + j * 72 + 3
        p = eio(P(t, T(11.04) + j * 0.46, T(11.04) + j * 0.46 + 0.5))
        arc(cv, cx, cy, R, a0, a0 + 66, DIM, 14)
        col = tuple(g + (d - g) * no for g, d in zip(GOLD, MUTED))
        arc(cv, cx, cy, R, a0, a0 + 66 * p, col, 14, 1 - 0.55 * no)
    q = P(t, T(11.04), T(11.6))
    sh = 10 * math.sin((t - T(15.04)) * 60) * math.exp(-(t - T(15.04)) * 8) if t > T(15.04) else 0
    if q > 0:
        f.text(cv, "5", "AX", 420, cx + sh, cy + 10, IVORY, min(1, q * 2), scale=0.85 + 0.15 * eo(q),
               blur=6 * (1 - eo(q)))
    rise(cv, "أشهر", "AX", 92, 540, 1215, t, T(11.28))
    words(cv, [("وإحنا", T(11.88)), ("ننطر", T(12.12)), ("وزارة", T(12.6)), ("الصحة", T(12.84))], 1370, 60, t,
          k="AM", col=MUTED)
    words(cv, [("وماكو", T(14.48)), ("أي", T(14.84)), ("جواب", T(15.04))], 1560 + sh * 0.3, 112, t, hi={1, 2})
    hline(cv, 340, 740, 1680, eio(P(t, T(15.2), T(15.8))), MUTED, 2)
    return cv


def s_alone(t):
    cv = blank()
    panel(cv, M["iv_hand"], 150, 170, 930, 880, fy=0.45, z=1.07 - 0.06 * eo(P(t, C4, C5)), dim=0.8)
    words(cv, [("حاولنا", T(15.84)), ("وحدنا…", T(16.28))], 1000, 104, t)
    for j, (s, ti) in enumerate((("نشرنا", T(17.0)), ("حچينا", T(17.56)), ("دگّينا كل الأبواب", T(18.28)))):
        p = eo(P(t, ti, ti + 0.45))
        if p <= 0:
            continue
        y = 1150 + j * 118
        w = f.twidth(s, "AB", 50) + 110
        x1 = 540 + w / 2 + 60 * (1 - p)
        f.box(cv, x1 - w, y - 46, x1, y + 46, 46, CARD, p)
        f.frame_line(cv, x1 - w, y - 46, x1, y + 46, 46, GOLD, 0.7 * p, th=2)
        f.disc(cv, x1 - 42, y, 8, GOLD, p)
        f.text(cv, s, "AB", 50, x1 - w / 2 - 14, y, IVORY, p)
    # the voice we raised: grows with each try, then dies out at «ما وصل»
    grow = 0.25 + 0.25 * P(t, T(17.0), T(17.4)) + 0.25 * P(t, T(17.56), T(17.9)) + 0.25 * P(t, T(18.28), T(18.7))
    die = 1 - eio(P(t, T(20.1), T(20.95)))
    amp = 70 * grow * die * eo(P(t, C4, C4 + 0.6))
    y = 1560
    n = 46
    for i in range(n):
        x = 160 + i * 760 / (n - 1)
        a = amp * (0.25 + 0.75 * abs(math.sin(i * 0.83 + t * 7.0) * math.cos(i * 0.31 - t * 3.1)))
        a *= math.sin(math.pi * (i + 0.5) / n) ** 0.6
        f.box(cv, x - 5, y - a - 3, x + 5, y + a + 3, 5, GOLD, 0.35 + 0.65 * die)
    words(cv, [("بس", T(19.76)), ("صوتنا", T(19.88)), ("ما", T(20.24)), ("وصل", T(20.52))], 1740, 84, t,
          hi={2, 3})
    return cv


def s_need(t):
    cv = blank()
    fr = clip_frame("tala_a", int(max(0, t - (C5 - 0.3)) * 30))
    panel(cv, fr, 130, 170, 950, 1230, fy=0.33, z=1.06 - 0.05 * eo(P(t, C5, C6)))
    rise(cv, "وهنا…", "AM", 60, 540, 1340, t, T(21.17), MUTED)
    words(cv, [("نحتاج", T(21.8)), ("وقفتچ", T(22.24))], 1480, 128, t, col=GOLD)
    words(cv, [("وقفة", T(23.2)), ("وحدة", T(23.6)), ("منچ…", T(23.88))], 1650, 70, t, k="AB")
    return cv


def s_reach(t):
    cv = blank()
    cx, cy, r = 540, 760, 300
    for k in range(6):                                  # ripples: her voice reaching everywhere
        t0 = T(24.48) + k * 0.42
        p = P(t, t0, t0 + 1.9)
        if 0 < p < 1:
            f.ring(cv, cx, cy, r + 20 + 430 * eo(p), GOLD, 0.7 * (1 - p), th=3)
    f.ring(cv, cx, cy, r + 14, GOLD, 0.9, th=3)
    circle_photo(cv, M["tala_child"], cx, cy, r, fy=0.45, fx=0.5, z=1.06 - 0.05 * eo(P(t, C6, C7)))
    words(cv, [("تخلّي", T(24.48)), ("صوت", T(24.76)), ("رقية", T(25.08))], 1330, 104, t, hi={2})
    words(cv, [("يوصل", T(25.44)), ("لكل", T(25.76)), ("مكان", T(26.24))], 1480, 104, t, hi={1, 2})
    return cv


def s_together(t):
    cv = blank()
    j = eio(P(t, T(28.9), T(29.6)))                       # «وقفي ويّا رقية»: the two panels meet
    gap = 120 - 100 * j
    w, y0, y1 = 410, 400, 1290
    xr0 = 540 + gap / 2
    xl1 = 540 - gap / 2
    panel(cv, M["tala_seated"], xr0, y0, xr0 + w, y1, fy=0.36, z=1.05 - 0.04 * eo(P(t, C7, C8)))
    panel(cv, M["clinic"], xl1 - w, y0, xl1, y1, fy=0.5, fx=0.33, z=1.05 - 0.04 * eo(P(t, C7, C8)))
    q = eo(P(t, C7 + 0.2, C7 + 0.7))
    f.text(cv, "تاله الخليل", "AB", 40, xr0 + w / 2, 1350, IVORY, q)
    f.text(cv, "رقية لؤي", "AB", 40, xl1 - w / 2, 1350, IVORY, q)
    if j > 0:
        f.disc(cv, 540, (y0 + y1) / 2, 34 * eo(j), GOLD, 1)
        f.text(cv, "+", "AX", 54, 540, (y0 + y1) / 2 + 4, BG, j)
    rise(cv, "تاله…", "AB", 58, 540, 205, t, T(26.79), GOLD)
    words(cv, [("لا", T(27.4)), ("تخلّينا", T(27.56)), ("نوقف", T(27.88)), ("وحدنا", T(28.24))], 300, 70, t)
    words(cv, [("وقفي", T(29.0)), ("ويّا", T(29.28)), ("رقية…", T(29.56))], 1500, 108, t, hi={2})
    words(cv, [("هي", T(30.24)), ("بعدها", T(30.4)), ("تنتظر", T(30.76))], 1650, 76, t, k="AB", col=GOLD)
    return cv


def s_end(t):
    cv = blank()
    t0 = C8
    d = M["donate"]
    rise(cv, "إلى تاله الخليل", "AM", 50, 540, 230, t, t0 + 0.05, MUTED)
    rise(cv, "@tala_alkhalil", "PB", 76, 540, 335, t, t0 + 0.2, GOLD)
    hline(cv, 340, 740, 435, eio(P(t, t0 + 0.4, t0 + 1.0)))
    rise(cv, "للتبرع لرقية", "AX", 78, 540, 540, t, t0 + 0.45)
    for k, key in enumerate(("wallet", "bank")):
        q = eo(P(t, t0 + 0.6 + k * 0.18, t0 + 1.2 + k * 0.18))
        if q <= 0:
            continue
        y = 640 + k * 360 + 40 * (1 - q)
        f.box(cv, 90, y, 990, y + 310, 30, CARD, q)
        f.frame_line(cv, 90, y, 990, y + 310, 30, GOLD, 0.45 * q, th=2)
        f.box(cv, 968, y + 60, 976, y + 250, 4, GOLD, q)
        f.text(cv, d[key]["label"], "AB", 46, 930, y + 68, GOLD, q, align="r")
        f.text(cv, d[key]["number"], "PB", 88, 540, y + 168, IVORY, q)
        f.text(cv, d[key]["name"], "PM", 38, 540, y + 260, MUTED, q)
    rise(cv, d["site"], "PB", 46, 540, 1410, t, t0 + 1.1, MUTED)
    hline(cv, 440, 640, 1500, eio(P(t, t0 + 1.3, t0 + 1.8)), GOLD, 2)
    rise(cv, "رقية بعدها تنتظر", "AX", 84, 540, 1620, t, t0 + 1.5)
    rise(cv, "وقفتچ تفرق", "AM", 48, 540, 1745, t, t0 + 1.8, GOLD)
    return cv


CUTS = [
    (0.0, s_open, None),
    (C1, s_ruqayya, "wipe"),
    (C2, s_report, "zoomx"),
    (C3, s_months, "slide_l"),
    (C4, s_alone, "lift"),
    (C5, s_need, "circle"),
    (C6, s_reach, "zoomx"),
    (C7, s_together, "slide_r"),
    (C8, s_end, "wipe"),
]
TR = 0.6


def scene_render(i, t):
    return CUTS[i][1](t)


# ---------------------------------------------------------------- transitions
def warp(img, s, dx=0.0, dy=0.0):
    M_ = cv2.getRotationMatrix2D((f.W / 2, f.H / 2), 0, s)
    M_[0, 2] += dx
    M_[1, 2] += dy
    return cv2.warpAffine(img, M_, (f.W, f.H), flags=cv2.INTER_LINEAR, borderValue=tuple(float(c) for c in BG))


def t_slide(a, b, p, d):
    W, H = f.W, f.H
    e = eio(p)
    sp = math.sin(p * math.pi)
    if d in ("l", "r"):
        s = -1 if d == "l" else 1
        out = warp(a, 1 - 0.04 * sp, s * W * e) * 1
        bb = warp(b, 1 - 0.04 * sp, s * W * (e - 1))
        xb = int(W * (1 - e)) if s < 0 else int(W * e)
        if s < 0:
            out[:, xb:] = bb[:, xb:]
        else:
            out[:, :xb] = bb[:, :xb]
        k = int(180 * f.K * sp)
        return cv2.blur(out, (k, 1)) if k > 2 else out
    out = warp(a, 1, 0, -H * e)
    bb = warp(b, 1, 0, H * (1 - e))
    yb = int(H * (1 - e))
    out[yb:] = bb[yb:]
    k = int(220 * f.K * sp)
    return cv2.blur(out, (1, k)) if k > 2 else out


def t_zoomx(a, b, p):
    e = eio(p)
    al = P(p, 0.25, 0.75)
    A_ = warp(a, 1 + 0.18 * e)
    B_ = warp(b, 0.88 + 0.12 * e)
    out = A_ * (1 - al) + B_ * al
    sp = math.sin(p * math.pi)
    if sp > 0.1:
        acc = out.copy()
        for i in range(1, 4):
            acc += warp(out, 1 + 0.025 * sp * i)
        out = acc / 4
    return out


def t_wipe(a, b, p):
    """soft diagonal wipe with a glowing gold edge"""
    W, H = f.W, f.H
    e = eio(p)
    yy, xx = np.ogrid[0:H, 0:W]
    u = (xx * 0.42 + yy * 0.91) / (W * 0.42 + H * 0.91)
    pos = -0.08 + 1.16 * e
    m = np.clip((pos - u) / 0.035 + 0.5, 0, 1).astype(np.float32)[..., None]
    edge = np.exp(-((u - pos) / 0.006) ** 2).astype(np.float32)[..., None] * math.sin(p * math.pi)
    out = a * (1 - m) + b * m
    return out + (np.asarray(GOLD, np.float32) - out) * edge * 0.9


def t_circle(a, b, p, cx=540, cy=700):
    W, H = f.W, f.H
    e = eio(p)
    R = e * math.hypot(1080, 1920) * f.K
    yy, xx = np.ogrid[0:H, 0:W]
    dd = np.sqrt((xx - cx * f.K) ** 2 + (yy - cy * f.K) ** 2)
    m = np.clip((R - dd) / (40 * f.K) + 0.5, 0, 1).astype(np.float32)[..., None]
    ring = np.clip(1 - np.abs(R - dd) / (5 * f.K), 0, 1).astype(np.float32)[..., None] * math.sin(p * math.pi)
    out = warp(a, 1 + 0.06 * e) * (1 - m) + warp(b, 1.06 - 0.06 * e) * m
    return out + (np.asarray(GOLD, np.float32) - out) * ring * 0.8


def render(t):
    load()
    idx = 0
    for i, c in enumerate(CUTS):
        if t >= c[0]:
            idx = i
    cv = None
    for i in range(1, len(CUTS)):
        c0, _, kind = CUTS[i]
        if c0 - TR / 2 <= t < c0 + TR / 2:
            p = (t - (c0 - TR / 2)) / TR
            a, b = scene_render(i - 1, t), scene_render(i, t)
            if kind == "wipe":
                cv = t_wipe(a, b, p)
            elif kind == "zoomx":
                cv = t_zoomx(a, b, p)
            elif kind == "slide_l":
                cv = t_slide(a, b, p, "l")
            elif kind == "slide_r":
                cv = t_slide(a, b, p, "r")
            elif kind == "lift":
                cv = t_slide(a, b, p, "u")
            elif kind == "circle":
                cv = t_circle(a, b, p)
            break
    if cv is None:
        cv = scene_render(idx, t)
    timer(cv, t)
    if t < 0.35:
        cv = BG + (cv - BG) * P(t, 0, 0.35)
    if t > DUR - 0.8:
        cv = BG + (cv - BG) * (1 - P(t, DUR - 0.8, DUR))
    return (np.clip(cv, 0, 1) * 255 + 0.5).astype(np.uint8)


def timer(cv, t):
    """countdown for the whole film + a gold progress line along the top"""
    p = min(1, t / DUR)
    f.box(cv, 0, 0, 1080, 8, 0, DIM, 1)
    f.box(cv, 1080 - 1080 * p, 0, 1080, 8, 0, GOLD, 1)
    rem = max(0, math.ceil(DUR - t - 1e-6))
    f.box(cv, 452, 40, 628, 104, 32, CARD, 1)
    f.frame_line(cv, 452, 40, 628, 104, 32, GOLD, 0.6, th=2)
    f.disc(cv, 488, 72, 8, GOLD, 0.45 + 0.55 * (int(t * 2) % 2 == 0))
    f.text(cv, f"00:{rem:02d}", "PB", 38, 556, 72, IVORY, 1)


def init(res):
    f.setres(res)
    load()


def frame_bytes(i):
    return render(i / FPS).tobytes()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", type=int, default=2160)
    ap.add_argument("--still", default="")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    f.setres(a.res)
    OUT.mkdir(parents=True, exist_ok=True)
    if a.still:
        load()
        d = Path(a.out or "/tmp")
        d.mkdir(parents=True, exist_ok=True)
        for s in a.still.split(","):
            t = float(s)
            Image.fromarray(render(t)).resize((540, 960), Image.LANCZOS).save(d / f"s_{t:05.2f}.jpg", quality=88)
        return
    n = int(DUR * FPS)
    vid = OUT / f"_v14_silent_{a.res}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{f.W}x{f.H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                           "-crf", "18", "-pix_fmt", "yuv420p", str(vid)], stdin=subprocess.PIPE)
    with Pool(4, initializer=init, initargs=(a.res,)) as pool:
        for k, b in enumerate(pool.imap(frame_bytes, range(n), chunksize=2)):
            ff.stdin.write(b)
            if k % 150 == 0:
                print(f"{k}/{n}", flush=True)
    ff.stdin.close()
    ff.wait()
    print("wrote", vid)


if __name__ == "__main__":
    main()

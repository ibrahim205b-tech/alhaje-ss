"""v13: an open letter to Hisham Al-Dhahabi and Murtadha Hisham Al-Dhahabi.
One solid cream background for the whole film, ink-blue type, red stamps and pen marks,
polaroid frames for the people's own clips and Ruqayya's photos, a countdown timer and
progress bar running the full length, and pro transitions (push with motion blur, iris,
zoom-through). Donation details come from assets/v12/donate.json (gitignored).
Usage: python3 build/film13.py [--res 1080|2160] [--still t1,t2,...] [--out dir]"""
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
A = ROOT / "assets" / "v13"
OUT = ROOT / "output" / "v13"
FPS = 30
DUR = 45.0
VO = 0.6

CREAM = np.array([0.957, 0.937, 0.898], np.float32)
INK = (0.09, 0.15, 0.29)
INK2 = (0.30, 0.35, 0.45)
RED = (0.78, 0.15, 0.13)
OLIVE = (0.33, 0.38, 0.20)
WHITE = (1.0, 1.0, 1.0)
f.FK["R"] = "ArefRuqaa-Regular.ttf"


def T(x):
    return x + VO


P, eo, eio, back = f.P, f.eo, f.eio, f.back


# ---------------------------------------------------------------- media
M = {}


def load():
    if M:
        return
    def rd(p):
        return cv2.cvtColor(cv2.imread(str(p)), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    for k in ["selfie", "clinic", "report_2026-09-21", "mri_2026-10-05", "treatment_card"]:
        M[k] = rd(A12 / "source" / f"{k}.jpg")
    M["hisham"] = rd(A12 / "people" / "media08_crop.png")
    M["murtadha"] = rd(A12 / "people" / "media07_crop.png")
    M["hisham_src"] = rd(A12 / "people" / "media08_source.png")
    M["murtadha_src"] = rd(A12 / "people" / "media07_source.png")
    M["donate"] = json.load(open(A12 / "donate.json"))
    for c in ["hisham_a", "hisham_b", "murtadha_a", "murtadha_b"]:
        M[c] = sorted((A / "work" / "frames" / c).glob("*.jpg"))


@lru_cache(maxsize=8)
def clip_frame(c, i):
    fs = M[c]
    p = fs[max(0, min(len(fs) - 1, i))]
    return cv2.cvtColor(cv2.imread(str(p)), cv2.COLOR_BGR2RGB).astype(np.float32) / 255


def clip_at(c, t, t0, speed=1.0):
    return clip_frame(c, int(max(0, t - t0) * 30 * speed))


# ---------------------------------------------------------------- drawing
def blank():
    cv = np.empty((f.H, f.W, 3), np.float32)
    cv[:] = CREAM
    return cv


def fit(img, w, h, fy=0.5, fx=0.5):
    ih, iw = img.shape[:2]
    s = max(w / iw, h / ih)
    cw, ch = w / s, h / s
    x0 = min(max(0, fx * iw - cw / 2), iw - cw)
    y0 = min(max(0, fy * ih - ch / 2), ih - ch)
    crop = img[int(y0):int(y0 + ch), int(x0):int(x0 + cw)]
    return cv2.resize(crop, (int(w), int(h)), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)


def polaroid(cv, img, cx, cy, w, h, ang=0.0, al=1.0, scale=1.0, fy=0.5, caption=None, shadow=0.35,
             border=18, bottom=90):
    """image card with a white border; w,h = photo area in design px"""
    if al <= 0.003 or scale <= 0.01:
        return
    K = f.K
    pw, ph = int(w * K), int(h * K)
    b, bb = int(border * K), int(bottom * K)
    card = np.ones((ph + b + bb, pw + 2 * b, 3), np.float32)
    card[b:b + ph, b:b + pw] = fit(img, pw, ph, fy)
    if caption:
        a, oy, asc = f.glyph(caption, "R", int(46 * K))
        x = (card.shape[1] - a.shape[1]) // 2
        y = b + ph + (bb - a.shape[0]) // 2
        if a.shape[1] < card.shape[1] and y >= 0:
            m = a[..., None]
            reg = card[y:y + a.shape[0], x:x + a.shape[1]]
            reg += (np.asarray(INK, np.float32) - reg) * m
    ch, cw = card.shape[:2]
    f.affine(card, cw / 2, ch / 2, scale / K * 1.0, ang, cx, cy, out=cv, al=al, shadow=shadow)


def stamp(cv, s, x, y, ang, p, size=64, col=RED, ring=False):
    """rubber stamp: hits from 1.6x scale with a small overshoot"""
    if p <= 0:
        return
    K = f.K
    a, oy, asc = f.glyph(s, "K", int(size * K))
    pad = int(26 * K)
    h, w = a.shape[0] + 2 * pad, a.shape[1] + 2 * pad
    if ring:
        w = h = max(h, w)
    m = np.zeros((h, w), np.float32)
    m[(h - a.shape[0]) // 2:(h - a.shape[0]) // 2 + a.shape[0],
      (w - a.shape[1]) // 2:(w - a.shape[1]) // 2 + a.shape[1]] = a
    th = max(2, int(7 * K))
    if ring:
        cv2.circle(m, (w // 2, h // 2), w // 2 - th, 1.0, th, cv2.LINE_AA)
        cv2.circle(m, (w // 2, h // 2), w // 2 - th * 3, 1.0, max(1, th // 2), cv2.LINE_AA)
    else:
        cv2.rectangle(m, (th, th), (w - th, h - th), 1.0, th, cv2.LINE_AA)
    # worn ink texture
    rng = np.random.default_rng(len(s) * 7 + int(size))
    tex = cv2.resize(rng.random((h // 8 + 1, w // 8 + 1)).astype(np.float32), (w, h))
    m *= np.clip(0.55 + tex, 0, 1)
    q = eo(p / 0.35) if p < 0.35 else 1.0
    sc = 1.6 - 0.6 * q - 0.05 * math.sin(min(1, p / 0.5) * math.pi) * (p > 0.35)
    al = min(1, p / 0.2) * 0.9
    M_ = cv2.getRotationMatrix2D((w / 2, h / 2), ang, sc)
    M_[0, 2] += x * K - w / 2
    M_[1, 2] += y * K - h / 2
    mm = cv2.warpAffine(m, M_, (f.W, f.H), flags=cv2.INTER_LINEAR)
    cv += (np.asarray(col, np.float32) - cv) * (mm * al)[..., None]


def pen_line(cv, pts, p, col=RED, th=7):
    """hand-drawn stroke revealed along its length (design px points)"""
    if p <= 0:
        return
    K = f.K
    pts = np.asarray(pts, np.float32)
    seg = np.sqrt(((pts[1:] - pts[:-1]) ** 2).sum(1))
    L = seg.sum() * min(1, p)
    out = [pts[0]]
    acc = 0
    for i, s_ in enumerate(seg):
        if acc + s_ >= L:
            r = (L - acc) / max(s_, 1e-6)
            out.append(pts[i] + (pts[i + 1] - pts[i]) * r)
            break
        out.append(pts[i + 1])
        acc += s_
    m = np.zeros((f.H, f.W), np.float32)
    cv2.polylines(m, [(np.array(out) * K * 16).astype(np.int32)], False, 1.0, max(1, int(th * K)),
                  cv2.LINE_AA, shift=4)
    cv += (np.asarray(col, np.float32) - cv) * m[..., None]


def words(cv, items, y, size, t, k="K", col=INK, hi=None, gap=0.32, dur=0.38, al=1.0):
    """a line whose words appear with the voice. items: [(word, t_in)]; RTL layout, centred.
    hi: set of word indexes drawn in RED"""
    ws = [f.twidth(w, k, size) for w, _ in items]
    sp = size * gap
    total = sum(ws) + sp * (len(ws) - 1)
    if total > 940:
        size = int(size * 940 / total)
        ws = [f.twidth(w, k, size) for w, _ in items]
        sp = size * gap
        total = sum(ws) + sp * (len(ws) - 1)
    x = 540 + total / 2
    for i, ((w, ti), ww) in enumerate(zip(items, ws)):
        p = P(t, ti, ti + dur)
        if p > 0:
            c = RED if hi and i in hi else col
            dy = 18 * (1 - eo(p))
            f.text(cv, w, k, size, x - ww / 2, y + dy, c, al * min(1, p * 2), scale=0.9 + 0.1 * eo(p),
                   blur=4 * (1 - eo(p)))
        x -= ww + sp


def line_draw(cv, x0, y0, x1, y1, col=INK, th=4, al=1.0):
    K = f.K
    m = np.zeros((f.H, f.W), np.float32)
    cv2.line(m, (int(x0 * K * 16), int(y0 * K * 16)), (int(x1 * K * 16), int(y1 * K * 16)), 1.0,
             max(1, int(th * K)), cv2.LINE_AA, shift=4)
    cv += (np.asarray(col, np.float32) - cv) * (m * al)[..., None]


def rect_line(cv, x0, y0, x1, y1, r, col=INK, th=4, al=1.0):
    f.frame_line(cv, x0, y0, x1, y1, r, col, al, th=th)


def shake(t, t0, amp=10, dur=0.35):
    p = P(t, t0, t0 + dur)
    if p <= 0 or p >= 1:
        return 0.0
    return amp * math.sin(p * 40) * (1 - p)


# ---------------------------------------------------------------- scenes
def s_envelope(t):
    cv = blank()
    up = eio(P(t, T(3.3), T(3.95)))
    oy = 1500 * up
    if up < 1:
        x0, y0, x1, y1 = 110, 640 + oy, 970, 1240 + oy
        pin = eo(P(t, 0.0, 0.5))
        y0 += 120 * (1 - pin)
        y1 += 120 * (1 - pin)
        f.box(cv, x0 + 10, y0 + 18, x1 + 10, y1 + 18, 18, (0.86, 0.83, 0.78), pin)
        f.box(cv, x0, y0, x1, y1, 18, WHITE, pin)
        rect_line(cv, x0, y0, x1, y1, 18, INK, 4, pin)
        line_draw(cv, x0 + 10, y0 + 10, 540, y0 + 300, INK2, 3, pin)
        line_draw(cv, x1 - 10, y0 + 10, 540, y0 + 300, INK2, 3, pin)
        # airmail edge
        for k in range(18):
            xx = x0 + 30 + k * 46
            f.box(cv, xx, y1 - 26, xx + 24, y1 - 14, 3, RED if k % 2 == 0 else INK, pin * 0.85)
        f.text(cv, "إلى:", "KX", 40, 900, y0 + 370, INK2, pin, align="r")
        a1 = P(t, T(0.36), T(0.6))
        f.text(cv, "أستاذ هشام الذهبي", "R", 74, 540, y0 + 400, INK, a1, scale=0.92 + 0.08 * eo(a1))
        line_draw(cv, 180, y0 + 455, 900, y0 + 455, INK2, 2, pin * 0.6)
        a2 = P(t, T(1.76), T(2.0))
        f.text(cv, "مرتضى هشام الذهبي", "R", 74, 540, y0 + 500, INK, a2, scale=0.92 + 0.08 * eo(a2))
        line_draw(cv, 180, y0 + 555, 900, y0 + 555, INK2, 2, pin * 0.6)
        stamp(cv, "عاجل", 250, y0 + 120 + shake(t, 0.55, 6), -12, P(t, 0.45, 1.3), 52)
        f.text(cv, "من: كربلاء", "PB", 34, 860, y0 + 110, INK2, pin, align="r")
    if t >= T(3.3):
        words(cv, [("هالمرة…", T(3.44))], 760, 96, t, col=INK2)
        words(cv, [("الرسالة", T(4.4)), ("إلكم", T(4.92))], 930, 150, t, hi={1})
        words(cv, [("إنتو", T(5.28)), ("بالذات", T(5.6))], 1110, 130, t)
        pen_line(cv, [(330, 1200), (540, 1212), (760, 1196)], eio(P(t, T(5.7), T(6.3))))
    return cv


def s_pillars(t):
    cv = blank()
    t0 = T(6.4)
    words(cv, [("إنتو", T(6.48)), ("اللي", T(6.77)), ("العراق", T(6.92)), ("كله", T(7.36)),
               ("يعرفكم…", T(7.64))], 250, 66, t, k="KX")
    for i, (c, x, ang, cap) in enumerate((("hisham_a", 772, 3.5, "هشام الذهبي"),
                                           ("murtadha_a", 308, -3.5, "مرتضى هشام"))):
        p = eo(P(t, t0 + i * 0.15, t0 + 0.7 + i * 0.15))
        polaroid(cv, clip_at(c, t, t0), x, 860 + 700 * (1 - p), 400, 640, ang * p + 8 * (1 - p),
                 caption=cap, fy=0.35)
    words(cv, [("سند", T(8.56)), ("للي", T(8.92)), ("ماله", T(9.32)), ("سند", T(9.6))], 1560, 120, t,
          hi={0, 3})
    return cv


def s_karbala(t):
    cv = blank()
    words(cv, [("واليوم…", T(10.31))], 620, 100, t, col=INK2)
    words(cv, [("أكو", T(11.24)), ("بنية", T(11.52)), ("من", T(11.76)), ("كربلاء", T(11.92))], 820, 120, t,
          hi={3})
    words(cv, [("تنتظر", T(12.48)), ("هالسند", T(12.92))], 1010, 120, t)
    stamp(cv, "كربلاء", 540, 1330 + shake(t, T(12.15), 8), -9, P(t, T(12.0), T(13.2)), 70, ring=True)
    return cv


def s_ruqayya(t):
    cv = blank()
    t0 = T(13.9)
    p = eo(P(t, t0, t0 + 0.7))
    z = 1 + 0.04 * P(t, t0, T(16.9))
    polaroid(cv, M["selfie"], 540, 820 + 500 * (1 - p), 600, 900, -2.5 * p + 6 * (1 - p), scale=z, fy=0.62)
    words(cv, [("رقية", T(13.96)), ("لؤي", T(14.32))], 1520, 130, t)
    q = P(t, T(15.44), T(15.9))
    if q > 0:
        f.text(cv, "21", "K", 170, 690, 1720, RED, eo(q), scale=0.8 + 0.2 * back(q))
        words(cv, [("سنة", T(16.08))], 1725, 90, t)
        cv2_shift = 0
    words(cv, [("عمرها", T(15.0))], 1725, 60, t, col=INK2) if q <= 0 else None
    return cv


def s_reports(t):
    cv = blank()
    t0 = T(16.8)
    rep = M["report_2026-09-21"]
    pz = eio(P(t, T(18.3), T(19.0)))
    fan = 1 - pz
    for j, (k, ang, x, y) in enumerate((("treatment_card", -9, 300, 980), ("mri_2026-10-05", 8, 790, 1000))):
        img = M[k]
        sp = eo(P(t, t0 + j * 0.12, t0 + 0.6 + j * 0.12))
        if fan > 0.01:
            polaroid(cv, img, x, y + 900 * (1 - sp), 440, 600, ang, al=fan, border=12, bottom=12)
    s0, s1 = 640 / rep.shape[1], 2.0
    s = s0 + (s1 - s0) * pz
    fx, fy = 600 + (305 - 600) * pz, 800 + (650 - 800) * pz
    sp = eo(P(t, t0 + 0.25, t0 + 0.9))
    ty = 1000 + 900 * (1 - sp)
    if fan > 0.01:
        f.box(cv, 540 - 330 * fan, ty - 450 * fan - 5, 540 + 330 * fan, ty + 450 * fan, 6, WHITE, 0)
    f.affine(rep, fx, fy, s, -2 * fan, 540, ty, out=cv, shadow=0.4 * fan)
    # paper clip
    if fan > 0.05:
        f.box(cv, 520, ty - 520 * fan + 0, 560, ty - 430 * fan, 14, INK2, fan)
    # red pen under 'خارج العراق' (source x 240..372, y ~672)
    pp = eio(P(t, T(19.36), T(20.1)))
    if pp > 0 and pz > 0.98:
        xr = 540 + (380 - fx) * s
        xl = 540 + (235 - fx) * s
        yl = ty + (676 - fy) * s
        pen_line(cv, [(xr, yl), ((xr + xl) / 2, yl + 6), (xl, yl - 2)], pp, RED, 9)
        cx_, cy_ = (xr + xl) / 2, ty + (650 - fy) * s
        pen_line(cv, [(cx_ + (xr - xl) * 0.62 * math.cos(a), cy_ + 58 * math.sin(a))
                      for a in np.linspace(-0.3, 2 * math.pi + 0.2, 40)], eio(P(t, T(19.9), T(20.5))), RED, 6)
    # top band text
    f.box(cv, 0, 150, 1080, 420, 0, CREAM, 1.0)
    words(cv, [("تقاريرها", T(16.84)), ("الطبية", T(17.24))], 250, 90, t, al=1)
    words(cv, [("بين", T(17.72)), ("إيديكم…", T(17.92))], 360, 70, t, k="KX", col=INK2)
    f.box(cv, 0, 1560, 1080, 1920, 0, CREAM, P(t, T(18.4), T(18.7)))
    words(cv, [("وعلاجها", T(18.56)), ("برّا", T(19.36)), ("العراق", T(19.6))], 1700, 120, t, hi={1, 2})
    return cv


MONTH_X = [T(20.67), T(21.2), T(21.75), T(22.4), T(23.04)]


def s_months(t):
    cv = blank()
    words(cv, [("خمس", T(20.67)), ("أشهر…", T(20.84))], 330, 150, t, hi={0})
    words(cv, [("وإحنا", T(21.4)), ("ننطر", T(21.68)), ("وزارة", T(22.12)), ("الصحة", T(22.36))], 520, 72, t,
          k="KX", col=INK2)
    sx = shake(t, T(24.1), 14)
    for m in range(5):
        x1 = 1000 - m * 186
        x0 = x1 - 166
        y0, y1 = 760, 1000
        p = eo(P(t, T(20.7) + m * 0.08, T(21.2) + m * 0.08))
        yy = 80 * (1 - p)
        f.box(cv, x0 + sx, y0 + yy, x1 + sx, y1 + yy, 16, WHITE, p)
        f.box(cv, x0 + sx, y0 + yy, x1 + sx, y0 + 62 + yy, 16, INK, p)
        f.box(cv, x0 + sx, y0 + 40 + yy, x1 + sx, y0 + 62 + yy, 0, INK, p)
        f.text(cv, "شهر", "PB", 30, (x0 + x1) / 2 + sx, y0 + 32 + yy, WHITE, p)
        f.text(cv, str(m + 1), "K", 96, (x0 + x1) / 2 + sx, y0 + 150 + yy, INK, p)
        q = P(t, MONTH_X[m], MONTH_X[m] + 0.3)
        if q > 0:
            pen_line(cv, [(x0 + 22 + sx, y0 + 80), (x1 - 22 + sx, y1 - 22)], min(1, q * 2), RED, 9)
            pen_line(cv, [(x1 - 22 + sx, y0 + 80), (x0 + 22 + sx, y1 - 22)], max(0, q * 2 - 1), RED, 9)
    words(cv, [("خمس", T(23.04)), ("أشهر…", T(23.44))], 1200, 92, t, k="KX", col=INK2)
    words(cv, [("وماكو", T(24.08)), ("أي", T(24.48)), ("جواب", T(24.64))], 1420, 132, t)
    stamp(cv, "لا جواب", 540, 880 + shake(t, T(24.7), 10), -10, P(t, T(24.6), T(25.6)), 120)
    return cv


DOOR_T = [T(25.4), T(25.76), T(26.1), T(26.45)]


def door(cv, cx, y0, w, h, closed, al=1.0, open_=0.0, label=None):
    x0, x1, y1 = cx - w / 2, cx + w / 2, y0 + h
    f.box(cv, x0 - 10, y0 - 10, x1 + 10, y1, 10, INK, al)               # frame
    f.box(cv, x0, y0, x1, y1, 6, (1.0, 0.97, 0.90), al)                  # light inside
    leaf = w * (1 - open_)
    if leaf > 1:
        f.box(cv, x0, y0, x0 + leaf, y1, 6, (0.60, 0.42, 0.27) if not closed else (0.40, 0.27, 0.18), al)
        rect_line(cv, x0 + leaf * 0.12, y0 + h * 0.06, x0 + leaf * 0.88, y0 + h * 0.45, 6, (0.30, 0.2, 0.13),
                  3, al * (leaf > w * 0.3))
        rect_line(cv, x0 + leaf * 0.12, y0 + h * 0.52, x0 + leaf * 0.88, y0 + h * 0.94, 6, (0.30, 0.2, 0.13),
                  3, al * (leaf > w * 0.3))
        f.disc(cv, x0 + leaf * 0.86, y0 + h * 0.5, max(2, w * 0.035), (0.85, 0.7, 0.3), al)
    if closed:
        f.disc(cv, cx, y0 + h * 0.5, w * 0.17, RED, al * 0.95)
        f.box(cv, cx - w * 0.1, y0 + h * 0.5 - w * 0.025, cx + w * 0.1, y0 + h * 0.5 + w * 0.025, 3, WHITE, al)
    if label:
        f.text(cv, label, "KX", 46, cx, y0 - 60, INK, al)


def s_doors(t):
    cv = blank()
    words(cv, [("دگّينا", T(25.32)), ("كل", T(25.76)), ("الأبواب…", T(26.08))], 300, 120, t)
    fade = 1 - eo(P(t, T(26.95), T(27.4)))
    if fade > 0:
        for i in range(4):
            cx = 900 - i * 240
            k = P(t, DOOR_T[i], DOOR_T[i] + 0.2)
            dx = shake(t, DOOR_T[i], 9, 0.3)
            p = eo(P(t, T(25.0) + i * 0.07, T(25.5) + i * 0.07))
            door(cv, cx + dx, 640 + 60 * (1 - p), 170, 330, k > 0, al=p * fade)
    big = eo(P(t, T(27.0), T(27.6)))
    if big > 0:
        op = eio(P(t, T(28.0), T(28.6)))
        sc = 0.6 + 0.4 * big
        door(cv, 540, 560 + 200 * (1 - big), 360 * sc, 700 * sc, False, al=big, open_=op,
             label="هشام · مرتضى")
    words(cv, [("وبقى", T(27.08)), ("بابكم", T(27.28))], 1560, 150, t, hi={1})
    return cv


def s_voice(t):
    cv = blank()
    t0 = T(28.1)
    p = eo(P(t, t0, t0 + 0.6))
    polaroid(cv, clip_at("hisham_b", t, t0), 540, 800 + 600 * (1 - p), 560, 820, 2.0 * p, caption="هشام الذهبي",
             fy=0.32)
    words(cv, [("كلمتكم", T(28.13)), ("تنسمع…", T(28.6))], 1500, 110, t)
    words(cv, [("وخطوتكم", T(29.16)), ("تغيّر", T(29.92))], 1660, 110, t, hi={1})
    return cv


def s_story(t):
    cv = blank()
    t0 = T(30.3)
    p = eo(P(t, t0, t0 + 0.6))
    cx, cy, w, h = 540, 800 + 600 * (1 - p), 470, 840
    f.box(cv, cx - w / 2 - 22, cy - h / 2 - 22, cx + w / 2 + 22, cy + h / 2 + 22, 64, INK, 1.0)
    fr = fit(clip_at("murtadha_b", t, t0), int(w * f.K), int(h * f.K), 0.4)
    m = f.rrect(int(w * f.K), int(h * f.K), int(46 * f.K))
    X0, Y0 = int((cx - w / 2) * f.K), int((cy - h / 2) * f.K)
    hh, ww = m.shape
    Y1, X1 = min(f.H, Y0 + hh), min(f.W, X0 + ww)
    if Y1 > Y0:
        reg = cv[Y0:Y1, X0:X1]
        reg += (fr[:Y1 - Y0, :X1 - X0] - reg) * m[:Y1 - Y0, :X1 - X0, None]
    # story progress bar + avatar row
    sp = P(t, t0, T(34.4))
    f.box(cv, cx - w / 2 + 24, cy - h / 2 + 24, cx + w / 2 - 24, cy - h / 2 + 31, 3, (1, 1, 1), 0.45)
    f.box(cv, cx + w / 2 - 24 - (w - 48) * sp, cy - h / 2 + 24, cx + w / 2 - 24, cy - h / 2 + 31, 3, WHITE, 1)
    f.disc(cv, cx + w / 2 - 60, cy - h / 2 + 80, 26, WHITE, 1)
    f.disc(cv, cx + w / 2 - 60, cy - h / 2 + 80, 22, OLIVE, 1)
    f.text(cv, "jr_husham", "PB", 30, cx + w / 2 - 98, cy - h / 2 + 80, WHITE, 1, align="r")
    words(cv, [("ستوري", T(30.48)), ("وحدة", T(30.88)), ("منكم…", T(31.24))], 280, 96, t)
    words(cv, [("ممكن", T(31.72)), ("توصّل", T(32.08)), ("رقية", T(32.48))], 1500, 104, t)
    words(cv, [("للي", T(32.92)), ("يعالجها", T(33.2))], 1660, 120, t, hi={1})
    return cv


def s_waiting(t):
    cv = blank()
    t0 = T(33.95)
    for i, (img, x, ang, cap, ti) in enumerate(((M["hisham"], 810, 6, "أستاذ هشام", T(34.28)),
                                                (M["murtadha"], 270, -6, "مرتضى", T(35.16)))):
        p = eo(P(t, ti - 0.15, ti + 0.45))
        polaroid(cv, img, x, 520 + 500 * (1 - p), 330, 330, ang, al=min(1, p * 3), caption=cap, fy=0.4)
    p = eo(P(t, T(36.0), T(36.6)))
    polaroid(cv, M["clinic"], 540, 930 + 600 * (1 - p), 420, 520, -1.5, al=min(1, p * 3), fy=0.45)
    words(cv, [("رقية", T(36.04)), ("تنتظركم", T(36.4))], 1480, 128, t)
    words(cv, [("لا", T(37.4)), ("تخلّونها", T(37.52)), ("وحدها", T(38.0))], 1660, 116, t, hi={2})
    pen_line(cv, [(250, 1750), (540, 1762), (830, 1745)], eio(P(t, T(38.3), T(38.9))))
    return cv


def s_donate(t):
    cv = blank()
    t0 = T(38.9)
    d = M["donate"]
    p = eo(P(t, t0, t0 + 0.5))
    f.text(cv, "للتبرع لرقية", "K", 96, 540, 330, INK, p)
    pen_line(cv, [(390, 410), (540, 418), (690, 406)], eio(P(t, t0 + 0.2, t0 + 0.7)))
    for j, key in enumerate(("wallet", "bank")):
        q = eo(P(t, t0 + 0.2 + j * 0.15, t0 + 0.75 + j * 0.15))
        y = 520 + j * 400 + 50 * (1 - q)
        f.box(cv, 104, y + 14, 994, y + 344, 30, (0.86, 0.83, 0.78), q)
        f.box(cv, 90, y, 980, y + 330, 30, WHITE, q)
        f.box(cv, 90, y, 104, y + 330, 6, RED if j == 0 else INK, q)
        f.text(cv, d[key]["label"], "KX", 50, 920, y + 70, RED if j == 0 else INK, q, align="r")
        f.text(cv, d[key]["number"], "PB", 92, 540, y + 175, INK, q)
        f.text(cv, d[key]["name"], "PM", 38, 540, y + 275, INK2, q)
    q = eo(P(t, t0 + 0.6, t0 + 1.2))
    f.text(cv, "إلى أستاذ هشام الذهبي ومرتضى هشام الذهبي", "KX", 40, 540, 1420, INK, q)
    f.text(cv, "@husham.althahabi", "PB", 44, 790, 1510, RED, q)
    f.text(cv, "@jr_husham", "PB", 44, 290, 1510, RED, q)
    f.text(cv, d["site"], "PB", 44, 540, 1640, INK2, q)
    stamp(cv, "عاجل", 540, 1780, -6, P(t, t0 + 1.2, t0 + 2.2), 46)
    return cv


CUTS = [
    (0.0, s_envelope, None),
    (T(6.42), s_pillars, "zoom"),
    (T(10.26), s_karbala, "push_l"),
    (T(13.9), s_ruqayya, "iris"),
    (T(16.8), s_reports, "push_u"),
    (T(20.55), s_months, "zoom"),
    (T(25.25), s_doors, "push_r"),
    (T(28.1), s_voice, "iris_door"),
    (T(30.3), s_story, "push_l"),
    (T(33.95), s_waiting, "zoom"),
    (T(38.9), s_donate, "push_u"),
]
TR = 0.5


def scene_render(i, t):
    cv = CUTS[i][1](t)
    t0 = CUTS[i][0]
    t1 = CUTS[i + 1][0] if i + 1 < len(CUTS) else DUR
    z = 1.0 + 0.035 * eio(P(t, t0 - TR / 2, t1 + TR / 2))
    if i == len(CUTS) - 1:
        z = 1.0 + 0.015 * eio(P(t, t0, DUR))
    M_ = cv2.getRotationMatrix2D((f.W / 2, f.H / 2), 0, z)
    return cv2.warpAffine(cv, M_, (f.W, f.H), flags=cv2.INTER_LINEAR,
                          borderValue=tuple(float(c) for c in CREAM))


def push(a, b, p, d):
    W, H = f.W, f.H
    e = eio(p)
    sp = math.sin(p * math.pi)
    out = np.empty_like(a)
    out[:] = CREAM
    if d in ("l", "r"):
        s = -1 if d == "l" else 1
        dx = int(s * W * e)
        A_ = np.roll(a, dx, axis=1)
        B_ = np.roll(b, dx - s * W, axis=1)
        if s < 0:
            out[:, :W + dx] = A_[:, :W + dx]
            out[:, W + dx:] = B_[:, W + dx:]
        else:
            out[:, dx:] = A_[:, dx:]
            out[:, :dx] = B_[:, :dx]
        k = int(260 * f.K * sp)
        if k > 2:
            out = cv2.blur(out, (k, 1))
    else:
        dy = int(-H * e)
        out[:H + dy] = a[-dy:]
        out[H + dy:] = b[:-dy] if dy != 0 else b[:0]
        k = int(300 * f.K * sp)
        if k > 2:
            out = cv2.blur(out, (1, k))
    return out


def zoom(a, b, p):
    W, H = f.W, f.H
    e = eio(p)
    if p < 0.5:
        s = 1 + 0.35 * e * 2
        M_ = cv2.getRotationMatrix2D((W / 2, H / 2), 0, s)
        x = cv2.warpAffine(a, M_, (W, H), borderValue=tuple(float(c) for c in CREAM))
        al = 1 - P(p, 0.25, 0.5)
        out = x * al + b * (1 - al) if al < 1 else x
    else:
        s = 0.8 + 0.2 * eo((p - 0.5) * 2)
        M_ = cv2.getRotationMatrix2D((W / 2, H / 2), 0, s)
        x = cv2.warpAffine(b, M_, (W, H), borderValue=tuple(float(c) for c in CREAM))
        out = x
    sp = math.sin(p * math.pi)
    if sp > 0.05:
        out = radial_blur(out, 0.06 * sp)
    return out


def radial_blur(img, amt):
    W, H = f.W, f.H
    acc = img.copy()
    n = 5
    for i in range(1, n):
        s = 1 + amt * i / n
        M_ = cv2.getRotationMatrix2D((W / 2, H / 2), 0, s)
        acc += cv2.warpAffine(img, M_, (W, H), borderMode=cv2.BORDER_REPLICATE)
    return acc / n


def iris(a, b, p, cx=540, cy=960):
    W, H = f.W, f.H
    e = eio(p)
    R = e * math.hypot(1080, 1920) * f.K
    yy, xx = np.ogrid[0:H, 0:W]
    d = np.sqrt((xx - cx * f.K) ** 2 + (yy - cy * f.K) ** 2)
    m = np.clip((R - d) / (6 * f.K) + 0.5, 0, 1)[..., None].astype(np.float32)
    ring = np.clip(1 - np.abs(R - d) / (10 * f.K), 0, 1)[..., None].astype(np.float32) * (0 < p < 1)
    out = a * (1 - m) + b * m
    return out * (1 - ring) + np.asarray(RED, np.float32) * ring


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
            if kind == "zoom":
                cv = zoom(a, b, p)
            elif kind == "push_l":
                cv = push(a, b, p, "l")
            elif kind == "push_r":
                cv = push(a, b, p, "r")
            elif kind == "push_u":
                cv = push(a, b, p, "u")
            elif kind == "iris":
                cv = iris(a, b, p)
            elif kind == "iris_door":
                cv = iris(a, b, p, 540, 860)
            break
    if cv is None:
        cv = scene_render(idx, t)
    timer(cv, t)
    if t < 0.3:
        cv = CREAM + (cv - CREAM) * P(t, 0, 0.3)
    return (np.clip(cv, 0, 1) * 255 + 0.5).astype(np.uint8)


def timer(cv, t):
    """countdown for the whole film + progress bar at the very top"""
    p = min(1, t / DUR)
    f.box(cv, 0, 0, 1080, 14, 0, (0.85, 0.82, 0.76), 1)
    f.box(cv, 1080 - 1080 * p, 0, 1080, 14, 0, RED, 1)
    rem = max(0, math.ceil(DUR - t - 1e-6))
    s = f"00:{rem:02d}"
    f.box(cv, 440, 44, 640, 112, 34, INK, 1)
    f.disc(cv, 478, 78, 9, RED, 0.5 + 0.5 * (int(t * 2) % 2))
    f.text(cv, s, "PB", 40, 556, 78, (0.98, 0.96, 0.92), 1)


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
    vid = OUT / f"_v13_silent_{a.res}.mp4"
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

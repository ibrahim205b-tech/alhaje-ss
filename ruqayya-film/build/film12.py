"""v12: appeal to six media figures. A new look: night-black and amber broadcast graphics.
Group-call wall for the names, an audio-reactive appeal, CRT on/off, whip and slice cuts,
the hospital papers on a desk with a highlighter pass, a five-month waiting file UI,
a signal field with an opening door, and a donation end card.
Personal data (donation numbers) is read from assets/v12/donate.json, which is gitignored.
Usage: python3 build/film12.py [--res 1080|2160] [--still t1,t2,...]"""
import argparse
import json
import math
import subprocess
import sys
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "assets" / "v12"
FONTS = ROOT / "assets" / "fonts"
OUT = ROOT / "output" / "v12"
FPS = 30
DUR = 49.5
VO = 0.5

W, H, K = 1080, 1920, 1.0

BG = np.array([0.035, 0.035, 0.045], np.float32)
WHITE = (0.96, 0.95, 0.93)
AMBER = (1.0, 0.69, 0.13)
AMBER2 = (1.0, 0.52, 0.08)
GREY = (0.55, 0.55, 0.58)
DIM = (0.30, 0.30, 0.34)
RED = (0.86, 0.22, 0.20)
FK = {"K": "NotoKufiArabic-Black.ttf", "KX": "NotoKufiArabic-ExtraBold.ttf", "KB": "NotoKufiArabic-Bold.ttf",
      "P": "IBMPlexSansArabic-SemiBold.ttf", "PB": "IBMPlexSansArabic-Bold.ttf", "PM": "IBMPlexSansArabic-Medium.ttf",
      "Q": "AmiriQuran-Regular.ttf"}


def setres(r):
    global W, H, K
    W, H = (1080, 1920) if r == 1080 else (2160, 3840)
    K = W / 1080


# ---------------------------------------------------------------- easing / timing
def cl(x):
    return 0.0 if x < 0 else 1.0 if x > 1 else x


def P(t, a, b):
    return cl((t - a) / (b - a)) if b > a else float(t >= a)


def eo(x):  # ease out expo
    x = cl(x)
    return 1 - 2 ** (-10 * x) if x < 1 else 1.0


def eio(x):
    x = cl(x)
    return 3 * x * x - 2 * x * x * x


def back(x, s=1.6):
    x = cl(x) - 1
    return 1 + x * x * ((s + 1) * x + s)


# ---------------------------------------------------------------- text
@lru_cache(maxsize=64)
def font(k, size):
    return ImageFont.truetype(str(FONTS / FK[k]), size, layout_engine=ImageFont.Layout.RAQM)


@lru_cache(maxsize=600)
def glyph(s, k, size, stroke=0):
    """alpha mask of a text line. returns (alpha float32, ascent-based top offset)"""
    f = font(k, int(size))
    asc, desc = f.getmetrics()
    x0, y0, x1, y1 = f.getbbox(s, stroke_width=stroke)
    pad = 4 + stroke
    w, h = x1 - x0 + 2 * pad, max(y1, asc + desc) - min(y0, 0) + 2 * pad
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)
    oy = pad - min(y0, 0)
    if stroke:
        d.text((pad - x0, oy), s, font=f, fill=255, stroke_width=stroke, stroke_fill=255)
        inner = Image.new("L", (w, h), 0)
        ImageDraw.Draw(inner).text((pad - x0, oy), s, font=f, fill=255)
        a = np.clip(np.asarray(im, np.float32) - np.asarray(inner, np.float32), 0, 255) / 255
    else:
        d.text((pad - x0, oy), s, font=f, fill=255)
        a = np.asarray(im, np.float32) / 255
    # vertical reference: the band between ascent and baseline
    return a, oy, asc


def blit(cv, a, x, y, col, al=1.0):
    if al <= 0.003:
        return
    x, y = int(round(x)), int(round(y))
    h, w = a.shape
    X0, Y0, X1, Y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if X1 <= X0 or Y1 <= Y0:
        return
    m = a[Y0 - y:Y1 - y, X0 - x:X1 - x, None] * al
    cv[Y0:Y1, X0:X1] += (np.asarray(col, np.float32) - cv[Y0:Y1, X0:X1]) * m


def text(cv, s, k, size, x, y, col, al=1.0, align="c", scale=1.0, blur=0.0, stroke=0, track_y=0.5):
    """y is the visual middle of the line; x center (c), right edge (r) or left edge (l)"""
    if al <= 0.003:
        return 0
    a, oy, asc = glyph(s, k, int(size * K), int(stroke * K))
    if scale != 1.0 and scale > 0.02:
        a = cv2.resize(a, (max(1, int(a.shape[1] * scale)), max(1, int(a.shape[0] * scale))),
                       interpolation=cv2.INTER_LINEAR if scale > 1 else cv2.INTER_AREA)
        oy, asc = oy * scale, asc * scale
    if blur > 0.3:
        b = int(blur * K * 3) * 2 + 1
        a = cv2.GaussianBlur(np.pad(a, b), (b, b), blur * K)
        oy += b
    h, w = a.shape
    xx = x * K
    if align == "c":
        xx -= w / 2
    elif align == "r":
        xx -= w
    yy = y * K - (oy + asc * 0.62)
    blit(cv, a, xx, yy, col, al)
    return w / K


def twidth(s, k, size):
    return glyph(s, k, int(size * K))[0].shape[1] / K


# ---------------------------------------------------------------- shapes
@lru_cache(maxsize=256)
def rrect(w, h, r, feather=1.2):
    ss = 3
    im = Image.new("L", (int(w * ss), int(h * ss)), 0)
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), radius=int(r * ss), fill=255)
    return np.asarray(im.resize((int(w), int(h)), Image.LANCZOS), np.float32) / 255


def box(cv, x0, y0, x1, y1, r, col, al=1.0):
    x0, y0, x1, y1 = x0 * K, y0 * K, x1 * K, y1 * K
    w, h = int(round(x1 - x0)), int(round(y1 - y0))
    if w < 2 or h < 2:
        return
    blit(cv, rrect(w, h, int(r * K)), x0, y0, col, al)


def frame_line(cv, x0, y0, x1, y1, r, col, al=1.0, th=3):
    x0, y0, x1, y1 = x0 * K, y0 * K, x1 * K, y1 * K
    w, h = int(round(x1 - x0)), int(round(y1 - y0))
    t = max(1, int(th * K))
    if w < 2 * t + 2 or h < 2 * t + 2:
        return
    o = rrect(w, h, int(r * K))
    i = np.zeros_like(o)
    i[t:h - t, t:w - t] = rrect(w - 2 * t, h - 2 * t, max(1, int(r * K) - t))
    blit(cv, np.clip(o - i, 0, 1), x0, y0, col, al)


def disc(cv, x, y, r, col, al=1.0):
    x, y, r = x * K, y * K, r * K
    if r < 0.5:
        return
    R = int(r + 2)
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32)
    m = np.clip(r - np.sqrt(xx * xx + yy * yy) + 0.5, 0, 1)
    blit(cv, m, x - R, y - R, col, al)


def ring(cv, x, y, r, col, al=1.0, th=3):
    x, y, r, th = x * K, y * K, r * K, th * K
    if r < 1:
        return
    R = int(r + th + 2)
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32)
    d = np.abs(np.sqrt(xx * xx + yy * yy) - r)
    m = np.clip(th / 2 - d + 0.5, 0, 1)
    blit(cv, m, x - R, y - R, col, al)


def hbar(cv, x0, x1, y, th, col, al=1.0):
    if x1 < x0:
        x0, x1 = x1, x0
    box(cv, x0, y - th / 2, x1, y + th / 2, th / 2, col, al)


# ---------------------------------------------------------------- images
IMG = {}


def load():
    if IMG:
        return
    def rd(p):
        return cv2.cvtColor(cv2.imread(str(p)), cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    for k in ["selfie", "clinic", "doctors", "report_2026-09-21", "mri_2026-10-05", "treatment_card"]:
        IMG[k] = rd(A / "source" / f"{k}.jpg")
    ppl = json.load(open(A / "people" / "people.json"))
    IMG["media"] = [(p["name"], p["handle"], rd(A / "people" / p["photo"])) for p in ppl if p["group"] == "media"]
    IMG["donate"] = json.load(open(A / "donate.json"))
    IMG["voice_env"] = np.load(A / "work" / "env.npy")
    rng = np.random.default_rng(3)
    IMG["grain"] = [cv2.resize(rng.normal(0, 1, (H // 3, W // 3)).astype(np.float32), (W, H),
                               interpolation=cv2.INTER_LINEAR) for _ in range(6)]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2)
    IMG["vig"] = (1 - 0.55 * np.clip(r - 0.35, 0, 1) ** 1.6)[..., None]
    sl = 1 - 0.06 * (0.5 + 0.5 * np.cos(np.arange(H, dtype=np.float32) * 2 * np.pi / max(3, int(3 * K))))
    IMG["scan"] = sl[:, None, None]


def bw(img, warm=0.0, contrast=1.15):
    g = img @ np.array([0.299, 0.587, 0.114], np.float32)
    g = np.clip((g - 0.5) * contrast + 0.5, 0, 1)[..., None]
    tint = np.array([1.0 + 0.06 * warm, 1.0 + 0.02 * warm, 1.0 - 0.07 * warm], np.float32)
    return np.clip(g * tint, 0, 1)


def affine(img, cx, cy, sx, ang, tx, ty, out=None, al=1.0, shadow=0.0, border=None):
    """place img so that its point (cx,cy) lands at canvas (tx,ty) (design px), scale sx, rotation ang deg"""
    s = sx * K
    M = cv2.getRotationMatrix2D((float(cx), float(cy)), ang, s)
    M[0, 2] += tx * K - cx
    M[1, 2] += ty * K - cy
    warped = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    mask = cv2.warpAffine(np.ones(img.shape[:2], np.float32), M, (W, H), flags=cv2.INTER_LINEAR)
    if out is None:
        return warped, mask
    if shadow > 0:
        sm = cv2.GaussianBlur(mask, (0, 0), 22 * K)
        sm = np.roll(sm, int(18 * K), axis=0)
        out *= (1 - shadow * sm)[..., None]
    out += (warped - out) * (mask * al)[..., None]
    return mask


def cover(img, zoom=1.0, fx=0.5, fy=0.5, dx=0.0, dy=0.0):
    h, w = img.shape[:2]
    s = max(W / w, H / h) * zoom
    M = np.array([[s, 0, W / 2 - fx * w * s + dx * K], [0, s, H / 2 - fy * h * s + dy * K]], np.float32)
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


@lru_cache(maxsize=64)
def circ_photo(i, d):
    img = IMG["media"][i][2]
    im = cv2.resize(img, (d, d), interpolation=cv2.INTER_AREA if d < img.shape[0] else cv2.INTER_CUBIC)
    yy, xx = np.mgrid[0:d, 0:d].astype(np.float32)
    r = d / 2
    m = np.clip(r - 0.5 - np.sqrt((xx - r + 0.5) ** 2 + (yy - r + 0.5) ** 2), 0, 1)
    return im, m


def avatar(cv, i, x, y, r, al=1.0, gray=0.0):
    d = int(2 * r * K)
    if d < 4 or al <= 0:
        return
    im, m = circ_photo(i, d)
    if gray > 0:
        im = im * (1 - gray) + bw(im) * gray
    x0, y0 = int(round(x * K - d / 2)), int(round(y * K - d / 2))
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + d), min(H, y0 + d)
    if X1 <= X0 or Y1 <= Y0:
        return
    mm = m[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None] * al
    cv[Y0:Y1, X0:X1] += (im[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] - cv[Y0:Y1, X0:X1]) * mm


# ---------------------------------------------------------------- post effects
def chroma(cv, px):
    p = int(px * K)
    if p < 1:
        return cv
    out = cv.copy()
    out[:, p:, 0] = cv[:, :-p, 0]
    out[:, :-p, 2] = cv[:, p:, 2]
    return out


def glitch(cv, amt, seed):
    if amt <= 0.01:
        return cv
    rng = np.random.default_rng(seed)
    out = cv.copy()
    for _ in range(int(4 + 14 * amt)):
        y0 = rng.integers(0, H - 10)
        hh = int(rng.integers(4, int(10 + 120 * amt)) * K)
        sh = int(rng.normal(0, 90 * amt) * K)
        out[y0:y0 + hh] = np.roll(cv[y0:y0 + hh], sh, axis=1)
    return chroma(out, 14 * amt)


def hblur(cv, px):
    k = int(px * K)
    if k < 3:
        return cv
    return cv2.blur(cv, (k, 1))


def vblur(cv, px):
    k = int(px * K)
    if k < 3:
        return cv
    return cv2.blur(cv, (1, k))


def crt(cv, p_open):
    """p_open 0 -> dot, 1 -> full frame (power on); reverse for off"""
    if p_open >= 1:
        return cv
    out = np.zeros_like(cv) + BG
    if p_open <= 0.0:
        return out
    if p_open < 0.35:  # dot to horizontal line
        q = eo(p_open / 0.35)
        w = max(2, int(W * q))
        h = max(2, int(4 * K))
        line = np.ones((h, w, 3), np.float32)
        y0, x0 = H // 2 - h // 2, W // 2 - w // 2
        out[y0:y0 + h, x0:x0 + w] = line
        g = cv2.GaussianBlur(out, (0, 0), 12 * K)
        return np.clip(out + g * 1.5, 0, 1)
    q = eo((p_open - 0.35) / 0.65)
    h = max(4, int(H * q))
    sm = cv2.resize(cv, (W, h), interpolation=cv2.INTER_AREA)
    y0 = H // 2 - h // 2
    out[y0:y0 + h] = sm * (0.5 + 0.5 * q) + (1 - q) * 0.6
    return np.clip(out, 0, 1)


def finish(cv, t, grain=0.035, scan=False):
    cv = cv * IMG["vig"]
    if scan:
        cv = cv * IMG["scan"]
    g = IMG["grain"][int(t * FPS) % 6]
    cv = cv + g[..., None] * grain
    return np.clip(cv, 0, 1)


# ---------------------------------------------------------------- scene helpers
def bg_dark(t, glow=(0.5, 0.45), amt=0.10, col=AMBER):
    cv = np.empty((H, W, 3), np.float32)
    cv[:] = BG
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    xx = np.linspace(0, 1, W, dtype=np.float32)[None, :]
    r = np.sqrt((xx - glow[0]) ** 2 * 0.6 + (yy - glow[1]) ** 2)
    cv += (amt * np.clip(1 - r * 1.6, 0, 1) ** 2)[..., None] * np.asarray(col, np.float32)
    return cv


def grid_lines(cv, t, al=0.06, step=90):
    off = (t * 12) % step
    for x in np.arange(-step, 1080 + step, step):
        xx = int((x + off * 0) * K)
        if 0 <= xx < W:
            cv[:, xx:xx + max(1, int(K))] += al * 0.5
    for y in np.arange(0, 1920 + step, step):
        yy = int((y - off) * K)
        if 0 <= yy < H:
            cv[yy:yy + max(1, int(K))] += al * 0.5


def tag(cv, s, x, y, t_in, t, col=AMBER, fg=(0.05, 0.05, 0.06), size=34, dot=False, align="c"):
    p = eo(P(t, t_in, t_in + 0.35))
    if p <= 0:
        return
    w = twidth(s, "PB", size) + 56 + (34 if dot else 0)
    hh = size * 1.7
    if align == "r":
        x = x - w / 2
    xl = x - w / 2 * p
    box(cv, xl, y - hh / 2, xl + w * p, y + hh / 2, hh / 2, col, 1.0)
    if p > 0.6:
        a = P(t, t_in + 0.15, t_in + 0.4)
        text(cv, s, "PB", size, x - (17 if dot else 0), y, fg, a)
        if dot:
            blink = 0.5 + 0.5 * math.cos(t * 6)
            disc(cv, x + w / 2 - 34, y, 9, RED if col != RED else WHITE, a * (0.4 + 0.6 * blink))


def word_pop(cv, s, k, size, x, y, t_in, t, col=WHITE, dur=0.45, al=1.0, align="c"):
    p = P(t, t_in, t_in + dur)
    if p <= 0:
        return
    sc = 0.86 + 0.14 * back(p, 2.2)
    text(cv, s, k, size, x, y, col, al * min(1, p * 2.2), align=align, scale=sc, blur=6 * (1 - eo(p)))


# ---------------------------------------------------------------- times (video time = word time + VO)
def T(x):
    return x + VO


NAME_T = [T(0.08), T(1.28), T(2.64), T(3.92), T(4.96), T(6.08)]


# ---------------------------------------------------------------- scenes
def sc_call(t):
    """group call wall: 6 tiles light up as each name is said"""
    cv = bg_dark(t, (0.5, 0.35), 0.07)
    grid_lines(cv, t, 0.035)
    # top bar
    al = P(t, 0.0, 0.3)
    disc(cv, 980, 118, 10, RED, al * (0.55 + 0.45 * math.cos(t * 5)))
    text(cv, "رسالة من كربلاء", "PB", 34, 950, 118, WHITE, al, align="r")
    sec = int(max(0, t))
    text(cv, f"00:{sec:02d}", "PM", 32, 90, 118, GREY, al, align="l")
    text(cv, "إلى ستة أصوات مسموعة", "KX", 64, 540, 228, WHITE, eo(P(t, 0.05, 0.5)), scale=1.0)
    # tiles 2 x 3, RTL order: first tile top-right
    tw, th = 452, 420
    gx, gy = 34, 34
    x_r = 540 + gx / 2
    out_p = eo(P(t, T(7.2), T(8.3)))  # zoom-out / dim for "هالرسالة إلكم"
    for i in range(6):
        col, row = i % 2, i // 2
        x0 = x_r + (0 if col == 0 else -(tw + gx)) if False else (540 + gx / 2 if col == 0 else 540 - gx / 2 - tw)
        y0 = 330 + row * (th + gy)
        on = P(t, NAME_T[i], NAME_T[i] + 0.35)
        active = 1.0 if (NAME_T[i] <= t < (NAME_T[i + 1] if i < 5 else T(7.2))) else 0.0
        cxx, cyy = x0 + tw / 2, y0 + th / 2
        # tile body
        box(cv, x0, y0, x0 + tw, y0 + th, 26, (0.075, 0.075, 0.09), 1.0)
        if on <= 0:
            # standby static
            rng = np.random.default_rng(int(t * 30) * 7 + i)
            n = rng.random((int(th * K / 6) + 1, int(tw * K / 6) + 1)).astype(np.float32)
            n = cv2.resize(n, (int(tw * K), int(th * K)), interpolation=cv2.INTER_NEAREST)
            m = rrect(int(tw * K), int(th * K), int(26 * K))
            blit(cv, m * (0.12 + 0.10 * n), x0 * K, y0 * K, (0.8, 0.8, 0.85), 1.0)
            text(cv, "بانتظار الاتصال…", "PM", 28, cxx, cyy, DIM, 1.0)
            continue
        q = eo(on)
        # power-on flash bar
        if on < 1:
            hh = th * (0.08 + 0.92 * q)
            box(cv, x0, cyy - hh / 2, x0 + tw, cyy + hh / 2, 20, (0.9, 0.88, 0.84), (1 - q) * 0.9)
        r = 118
        pulse = active * (0.5 + 0.5 * math.sin(t * 9 + i))
        if active:
            for k2 in range(3):
                rr = r + 14 + ((t * 70 + k2 * 26) % 78)
                ring(cv, cxx, cyy - 38, rr, AMBER, 0.35 * (1 - (rr - r - 14) / 78) * q, th=3)
        ring(cv, cxx, cyy - 38, r + 7, AMBER if active else DIM, q * (0.9 if active else 0.6), th=5)
        avatar(cv, i, cxx, cyy - 38, r * (0.9 + 0.1 * q), q, gray=0.0 if active or out_p > 0 else 0.55)
        name, handle, _ = IMG["media"][i]
        text(cv, name, "KX", 40, cxx, y0 + th - 92, WHITE, q)
        text(cv, handle, "PM", 26, cxx, y0 + th - 46, AMBER if active else GREY, q)
        frame_line(cv, x0, y0, x0 + tw, y0 + th, 26, AMBER, active * 0.95, th=4)
        # mic icon dot
        disc(cv, x0 + 34, y0 + 34, 9, AMBER if active else DIM, q * (0.6 + 0.4 * pulse))
    # big lower name strip for the active name
    for i in range(6):
        a_in = NAME_T[i]
        a_out = NAME_T[i + 1] if i < 5 else T(7.2)
        p = P(t, a_in, a_in + 0.3) * (1 - P(t, a_out - 0.05, a_out + 0.12))
        if p <= 0:
            continue
        name = IMG["media"][i][0]
        y = 1690
        box(cv, 70, y - 70, 1010, y + 70, 18, (0.0, 0.0, 0.0), 0.55 * p)
        hbar(cv, 1004, 1004, y, 6, AMBER, 0)
        box(cv, 996, y - 56, 1004, y + 56, 4, AMBER, p)
        text(cv, name, "K", 74, 960, y, WHITE, p, align="r", scale=0.94 + 0.06 * eo(p))
        text(cv, f"{i + 1}/6", "PB", 32, 110, y, AMBER, p, align="l")
    if out_p > 0:
        cv *= 1 - 0.72 * out_p
        p1 = P(t, T(7.2), T(7.55))
        word_pop(cv, "هالرسالة…", "K", 128, 540, 860, T(7.2), t, WHITE, al=p1)
        word_pop(cv, "إلكم", "K", 190, 540, 1080, T(7.72), t, AMBER)
    return finish(cv, t, 0.03, scan=True)


def sc_appeal(t):
    """'نناشدكم… يا أصحاب الأصوات المسموعة' over an audio-reactive bar field"""
    cv = bg_dark(t, (0.5, 0.52), 0.12)
    env = IMG["voice_env"]
    n = 48
    cx, cy = 540, 1060
    for j in range(n):
        k = abs(j - (n - 1) / 2) / (n / 2)
        idx = int(max(0, (t - VO) * 100 - k * 14))
        v = env[min(idx, len(env) - 1)] if idx >= 0 else 0
        hgt = 14 + 330 * v * (1 - 0.65 * k) * (0.75 + 0.25 * math.sin(j * 1.7 + t * 3))
        x = cx + (j - (n - 1) / 2) * 20
        box(cv, x - 6, cy - hgt / 2, x + 6, cy + hgt / 2, 6, AMBER, 0.35 + 0.65 * (1 - k))
    for k2 in range(4):
        rr = 160 + ((t - 9) * 160 + k2 * 190) % 760
        ring(cv, cx, cy, rr, WHITE, 0.07 * (1 - rr / 920), th=2)
    word_pop(cv, "نناشدكم", "K", 170, 540, 620, T(8.6), t, WHITE)
    word_pop(cv, "يا أصحاب", "KX", 92, 540, 1450, T(9.55), t, WHITE)
    word_pop(cv, "الأصوات المسموعة", "K", 108, 540, 1590, T(10.12), t, AMBER)
    p = P(t, T(10.48), T(11.2))
    hbar(cv, 540 - 330 * eo(p), 540 + 330 * eo(p), 1690, 6, AMBER, p)
    return finish(cv, t, 0.035)


def sc_selfie(t):
    t0 = T(11.5)
    img = IMG["selfie_g"]
    z = 1.04 + 0.06 * eio(P(t, t0, T(15.9)))
    cv = cover(img, z, 0.5, 0.42)
    # bottom gradient for type
    g = np.linspace(0, 1, H, dtype=np.float32)
    cv *= (1 - 0.82 * np.clip((g - 0.52) / 0.42, 0, 1) ** 1.3)[:, None, None]
    cv *= (1 - 0.45 * np.clip((0.16 - g) / 0.16, 0, 1))[:, None, None]
    # caption block
    tag(cv, "كربلاء", 948, 1385, T(13.2), t, AMBER, align="r")
    p = P(t, T(11.6), T(12.0))
    box(cv, 1000, 1470, 1008, 1470 + 150 * eo(p), 4, AMBER, p)
    word_pop(cv, "رقية لؤي", "K", 150, 970, 1540, T(11.6), t, WHITE, align="r")
    # 21
    p21 = P(t, T(14.4), T(14.9))
    if p21 > 0:
        text(cv, "21", "K", 360, 330, 1610, AMBER, 0.95 * eo(p21), stroke=3, scale=0.9 + 0.1 * eo(p21))
        text(cv, "21", "K", 360, 330, 1610, AMBER, 0.18 * eo(p21), scale=0.9 + 0.1 * eo(p21))
        word_pop(cv, "سنة", "KX", 64, 330, 1800, T(15.1), t, WHITE)
    word_pop(cv, "عمرها", "PB", 44, 970, 1680, T(14.04), t, GREY, align="r")
    return finish(cv, t, 0.045)


def sc_clinic(t):
    a, b = T(15.9), T(18.0)
    if t < b:
        z = 1.06 + 0.05 * P(t, a, b + 0.5)
        cv = cover(IMG["clinic_g"], z, 0.42, 0.48, dx=-30 * P(t, a, b))
    else:
        z = 1.08 + 0.05 * P(t, b, T(19.6))
        cv = cover(IMG["doctors_g"], z, 0.5, 0.45)
    g = np.linspace(0, 1, H, dtype=np.float32)
    cv *= (1 - 0.8 * np.clip((g - 0.6) / 0.35, 0, 1))[:, None, None]
    word_pop(cv, "بعمر الورد…", "K", 120, 540, 1560, T(15.88), t, WHITE, al=1 - P(t, T(17.0), T(17.2)))
    if t >= T(17.0):
        word_pop(cv, "بين المستشفيات", "K", 104, 540, 1540, T(18.0), t, WHITE)
        word_pop(cv, "والأوراق", "K", 116, 540, 1700, T(18.92), t, AMBER)
    # slice transition clinic -> doctors at b
    q = P(t, b - 0.12, b + 0.22)
    if 0 < q < 1:
        cv = slices(cv, 1 - abs(2 * q - 1), int(t * 30))
    # papers fly in on 'والأوراق'
    pf = P(t, T(18.95), T(19.9))
    if pf > 0:
        docs = [("mri_2026-10-05", -14, 250), ("treatment_card", 11, 820), ("report_2026-09-21", -4, 540)]
        for j, (k, ang, x) in enumerate(docs):
            pj = eo(P(t, T(18.95) + j * 0.12, T(19.6) + j * 0.12))
            if pj <= 0:
                continue
            img = IMG[k]
            s = 760 / img.shape[1]
            affine(img, img.shape[1] / 2, img.shape[0] / 2, s, ang * (1 - 0.3 * pj), x + (540 - x) * 0.0,
                   2500 - 1500 * pj, out=cv, shadow=0.55)
    return finish(cv, t, 0.045)


def slices(cv, amt, seed):
    n = 9
    out = cv.copy()
    rng = np.random.default_rng(seed)
    bw_ = W // n
    for j in range(n):
        sh = int((rng.random() - 0.5) * 2 * 260 * amt * K)
        out[:, j * bw_:(j + 1) * bw_] = np.roll(cv[:, j * bw_:(j + 1) * bw_], sh, axis=0)
    return chroma(out, 10 * amt)


def desk(t):
    cv = bg_dark(t, (0.5, 0.42), 0.16, (1.0, 0.82, 0.55))
    return cv


def sc_papers(t):
    cv = desk(t)
    t0, tz = T(19.9), T(21.75)
    rep = IMG["report_2026-09-21"]
    # fan of three
    pz = eio(P(t, tz, T(22.55)))
    fan = 1 - pz
    if fan > 0.001:
        for k, ang, x, y in (("mri_2026-10-05", -11, 300, 980), ("treatment_card", 10, 790, 1000)):
            img = IMG[k]
            s = 600 / img.shape[1]
            sp = eo(P(t, t0, t0 + 0.6))
            affine(img, img.shape[1] / 2, img.shape[0] / 2, s, ang * sp, 540 + (x - 540) * sp,
                   y + 40 * (1 - sp), out=cv, shadow=0.5, al=fan)
    # report: from fan (whole page) to close-up on the line
    s0, s1 = 700 / rep.shape[1], 2.05
    s = s0 + (s1 - s0) * pz
    fx = 600 + (330 - 600) * pz
    fy = 800 + (650 - 800) * pz
    ang = -3 * (1 - pz)
    ty = 1000 + (980 - 1000) * pz + 30 * (1 - eo(P(t, t0, t0 + 0.6)))
    affine(rep, fx, fy, s * (1 + 0.03 * P(t, T(22.55), T(23.6))), ang, 540, ty, out=cv, shadow=0.6)
    # highlighter on 'خارج العراق' (src x 245..372, y 630..670) during 'برّا العراق'
    ph = eo(P(t, T(22.38), T(22.95)))
    if ph > 0 and pz > 0.95:
        sc = s * (1 + 0.03 * P(t, T(22.55), T(23.6)))
        xr = 540 + (372 - fx) * sc
        xl_full = 540 + (240 - fx) * sc
        xl = xr - (xr - xl_full) * ph
        y0 = ty + (628 - fy) * sc
        y1 = ty + (672 - fy) * sc
        X0, X1, Y0, Y1 = int(xl * K), int(xr * K), int(y0 * K), int(y1 * K)
        if X1 > X0 and Y1 > Y0:
            reg = cv[Y0:Y1, X0:X1]
            cv[Y0:Y1, X0:X1] = reg * (0.35 + 0.65 * np.asarray(AMBER, np.float32))
    # captions
    g = np.linspace(0, 1, H, dtype=np.float32)
    shade = 0.75 * np.clip((g - 0.72) / 0.2, 0, 1) + 0.6 * np.clip((0.2 - g) / 0.2, 0, 1)
    cv *= (1 - shade)[:, None, None]
    word_pop(cv, "تقاريرها الطبية", "K", 104, 540, 250, T(20.04), t, WHITE, al=1 - P(t, T(21.8), T(22.0)))
    word_pop(cv, "بين إيديكم", "KX", 84, 540, 390, T(20.92), t, AMBER, al=1 - P(t, T(21.8), T(22.0)))
    word_pop(cv, "وعلاجها", "KX", 96, 540, 1640, T(21.88), t, WHITE)
    word_pop(cv, "برّا العراق", "K", 150, 540, 1790, T(22.4), t, AMBER)
    return finish(cv, t, 0.04)


MONTH_T = [T(23.52), T(24.3), T(25.1), T(26.0), T(26.48)]


def sc_months(t):
    cv = bg_dark(t, (0.5, 0.3), 0.09)
    grid_lines(cv, t, 0.03)
    # big 5 + months
    filled = sum(1 for m in MONTH_T if t >= m)
    p5 = eo(P(t, T(23.52), T(23.95)))
    shown = max(1, filled)
    word = {1: "شهر", 2: "شهرين"}.get(shown, "أشهر")
    text(cv, str(shown), "K", 430, 760, 470, AMBER, p5, scale=0.85 + 0.15 * p5)
    text(cv, word, "K", 120, 600, 520, WHITE, p5, align="r")
    text(cv, "منتظرين وزارة الصحة", "KX", 64, 540, 780, WHITE, eo(P(t, T(24.52), T(25.0))))
    # month track
    for m in range(5):
        x1 = 960 - m * 180
        x0 = x1 - 160
        box(cv, x0, 900, x1, 916, 8, (0.18, 0.18, 0.21), p5)
        pm = eo(P(t, MONTH_T[m], MONTH_T[m] + 0.5))
        if pm > 0:
            box(cv, x1 - 160 * pm, 900, x1, 916, 8, AMBER, 1.0)
        text(cv, f"شهر {m + 1}", "PM", 26, x1 - 80, 956, AMBER if pm > 0.5 else DIM, p5)
    # file card
    pc = eo(P(t, T(24.6), T(25.2)))
    if pc > 0:
        y = 1180 + 60 * (1 - pc)
        stuck = P(t, T(27.52), T(27.7))
        jit = 0
        box(cv, 110, y, 970, y + 380, 30, (0.09, 0.09, 0.11), pc)
        frame_line(cv, 110, y, 970, y + 380, 30, (0.25, 0.25, 0.29), pc, th=2)
        # doc icon
        box(cv, 840, y + 60, 920, y + 165, 10, (0.96, 0.95, 0.93), pc)
        box(cv, 896, y + 60, 920, y + 84, 4, AMBER, pc)
        for k2 in range(4):
            hbar(cv, 852, 906 - (k2 == 3) * 20, y + 100 + k2 * 15, 5, (0.4, 0.4, 0.44), pc)
        text(cv, "ملف رقية لؤي", "KX", 54, 800, y + 90, WHITE, pc, align="r")
        text(cv, "إلى: وزارة الصحة", "PM", 34, 800, y + 155, GREY, pc, align="r")
        hbar(cv, 150, 930, y + 225, 2, (0.22, 0.22, 0.26), pc)
        no = P(t, T(29.84), T(30.05))
        if no < 1:
            dots = "".join("•" if (int(t * 3) % 4) > k2 else " " for k2 in range(3)) if stuck <= 0 else "•••"
            text(cv, "بانتظار الرد " + dots, "PB", 40, 870, y + 300, AMBER, pc * (1 - no), align="r")
            # sent / stuck indicator
            text(cv, "الحالة", "PM", 30, 190, y + 300, DIM, pc * (1 - no) * (1 - stuck), align="l")
        if no > 0:
            box(cv, 560, y + 262, 920, y + 338, 38, RED, no)
            text(cv, "ماكو أي جواب", "PB", 38, 740, y + 300, WHITE, no)
        # 'بمكانه' freeze marker: a still timestamp that does not move
        if stuck > 0:
            text(cv, "آخر تحديث: قبل 5 أشهر", "PM", 28, 150, y + 300, (0.75, 0.6, 0.35), stuck * (1 - no), align="l")
    word_pop(cv, "والملف بمكانه…", "KX", 72, 540, 1680, T(27.52), t, WHITE, al=1 - P(t, T(28.8), T(29.0)))
    word_pop(cv, "ولحد هسّه…", "KX", 72, 540, 1680, T(28.84), t, WHITE, al=1 - P(t, T(29.8), T(29.95)))
    pn = P(t, T(29.84), T(30.2))
    if pn > 0:
        word_pop(cv, "ماكو أي جواب", "K", 128, 540, 1700, T(29.84), t, WHITE)
    g = 0.9 * (1 - P(t, T(29.84), T(30.3))) * P(t, T(29.8), T(29.84))
    if t >= T(29.84):
        cv = glitch(cv, max(0, 1 - P(t, T(29.84), T(30.35))) * 0.9, int(t * 30))
    return finish(cv, t, 0.03, scan=True)


def sc_days(t):
    t0 = T(31.04)
    card = IMG["card_blur"]
    cv = cover(card, 1.12 + 0.05 * P(t, t0, T(33.5)), 0.5, 0.5) * 0.32
    cv += BG * 0.5
    # clock
    cx, cy, R = 540, 860, 300
    ring(cv, cx, cy, R, (0.85, 0.84, 0.8), 0.9, th=6)
    for k2 in range(60):
        a = k2 / 60 * 2 * math.pi
        L = 30 if k2 % 5 == 0 else 12
        for d in range(int(L)):
            pass
        x1, y1 = cx + math.sin(a) * (R - 18), cy - math.cos(a) * (R - 18)
        disc(cv, x1, y1, 5 if k2 % 5 == 0 else 2.2, WHITE, 0.8)
    sp = (t - t0)
    ang_h = sp * 2 * math.pi * 0.9
    ang_m = sp * 2 * math.pi * 10.8
    for ang, L, th, col in ((ang_h, 170, 14, WHITE), (ang_m, 250, 7, AMBER)):
        for s_ in np.linspace(0, 1, 40):
            disc(cv, cx + math.sin(ang) * L * s_, cy - math.cos(ang) * L * s_, th / 2, col, 1.0)
    disc(cv, cx, cy, 14, AMBER, 1)
    # day counter
    day = 1 + int(max(0, t - t0) * 46)
    text(cv, f"يوم {day}", "KX", 70, 540, 1270, AMBER, P(t, t0, t0 + 0.3))
    word_pop(cv, "وكل يوم يعبر…", "K", 108, 540, 1480, T(31.12), t, WHITE)
    word_pop(cv, "مو بصالح رقية", "K", 120, 540, 1650, T(32.24), t, AMBER)
    cv = hblur(cv, 0)
    return finish(cv, t, 0.045)


def sc_voices(t):
    t0 = T(33.52)
    cv = bg_dark(t, (0.5, 0.42), 0.10)
    cx, cy = 540, 880
    # dot field lighting up in a wave from the centre on 'لناس هواية'
    wave = (t - T(34.4)) * 900
    step = 44
    for gy in range(140, 1800, step):
        for gx in range(30, 1080, step):
            d = math.hypot(gx - cx, gy - cy)
            on = 1.0 if (wave > d) else 0.0
            if wave > d:
                f = math.exp(-((wave - d) / 160) ** 2)
                disc(cv, gx, gy, 4.0 + 5 * f, AMBER, 0.35 + 0.65 * f)
            else:
                disc(cv, gx, gy, 2.4, (0.35, 0.35, 0.4), 0.5)
    # rings
    for k2 in range(5):
        rr = 230 + ((t - t0) * 260 + k2 * 150) % 750
        ring(cv, cx, cy, rr, AMBER, 0.28 * (1 - (rr - 230) / 750), th=3)
    # six avatars on a ring
    R = 300
    for i in range(6):
        p = eo(P(t, t0 + i * 0.07, t0 + 0.5 + i * 0.07))
        a = -math.pi / 2 + i * math.pi / 3 + 0.15 * (t - t0)
        x, y = cx + math.cos(a) * R * p, cy + math.sin(a) * R * p
        ring(cv, x, y, 84, AMBER, p, th=4)
        avatar(cv, i, x, y, 80, p)
    disc(cv, cx, cy, 70 * eo(P(t, t0, t0 + 0.4)), AMBER, 1)
    text(cv, "صوتكم", "K", 40, cx, cy, (0.06, 0.05, 0.04), P(t, t0 + 0.2, t0 + 0.5))
    al1 = 1 - P(t, T(35.5), T(35.65))
    word_pop(cv, "صوتكم يوصل", "K", 110, 540, 1440, T(33.52), t, WHITE, al=al1)
    word_pop(cv, "لناس هواية", "K", 130, 540, 1610, T(34.56), t, AMBER, al=al1)
    word_pop(cv, "وكلمة وحدة منكم…", "K", 100, 540, 1500, T(35.6), t, WHITE)
    return finish(cv, t, 0.035)


def sc_door(t):
    """'ممكن تفتح الباب اللي مسدود بوجهها': two panels close, then open on light"""
    base = sc_voices_raw(t) if t < T(37.5) else np.zeros((H, W, 3), np.float32) + BG
    close = eo(P(t, T(36.84), T(37.4)))
    opn = eio(P(t, T(38.5), T(39.3)))
    gap = (1 - close) * 540 + opn * 560
    # light behind
    if opn > 0:
        light = np.zeros((H, W, 3), np.float32)
        xx = np.abs(np.arange(W, dtype=np.float32) - W / 2) / (W / 2)
        beam = np.clip(1 - xx / max(0.02, opn * 1.1), 0, 1) ** 1.5
        light += (np.asarray((1.0, 0.86, 0.6), np.float32) * (0.4 + 0.6 * opn))[None, None, :] * beam[None, :, None]
        base = base * (1 - opn) + light + opn * 0.35
    cv = base
    # panels
    pw = 540 - gap / 2 if gap < 540 else 0
    if pw > 0.5:
        for side in (0, 1):
            x0 = 0 if side == 0 else 1080 - pw
            box(cv, x0, -10, x0 + pw, 1930, 0, (0.13, 0.12, 0.12), 1.0)
            gx_ = np.linspace(0, 1, max(2, int(pw * K)), dtype=np.float32)
            shade_ = (0.75 + 0.25 * (gx_ if side == 0 else gx_[::-1]))[None, :, None]
            X0_ = int(x0 * K)
            cv[:, X0_:X0_ + shade_.shape[1]] *= shade_[:, :max(0, min(W - X0_, shade_.shape[1]))]
            # panel detail
            for yy in (300, 900, 1500):
                frame_line(cv, x0 + 50 if side == 0 else x0 + 30, yy, x0 + pw - 30 if side == 0 else x0 + pw - 50,
                           yy + 420, 10, (0.24, 0.22, 0.2), 1.0 if pw > 120 else 0, th=3)
            # edge light leak
            ex = x0 + pw if side == 0 else x0
            box(cv, ex - 3, -10, ex + 3, 1930, 3, (1.0, 0.8, 0.45), 0.9 * close)
    if close > 0.9 and opn < 0.3:
        text(cv, "الباب", "K", 170, 540, 960, (0, 0, 0), 0.6, blur=10)
        word_pop(cv, "الباب", "K", 170, 540, 960, T(37.52), t, AMBER)
    word_pop(cv, "ممكن تفتح…", "K", 104, 540, 1500, T(36.84), t, WHITE, al=1 - P(t, T(37.45), T(37.6)))
    a_ = P(t, T(37.8), T(38.1)) * (1 - P(t, T(39.15), T(39.3)))
    text(cv, "اللي مسدود بوجهها", "K", 96, 540, 1520, (0, 0, 0), 0.75 * a_, blur=12)
    word_pop(cv, "اللي مسدود بوجهها", "K", 96, 540, 1520, T(37.8), t, WHITE, al=a_)
    return finish(cv, t, 0.03)


def sc_voices_raw(t):
    return sc_voices(t)


def sc_share(t):
    t0 = T(39.28)
    w = 0.8 * (1 - P(t, t0, t0 + 0.28)) ** 2
    cv = bg_dark(t, (0.5, 0.55), 0.20, AMBER2)
    cx, cy = 540, 980
    for k2 in range(7):
        rr = 60 + ((t - t0) * 330 + k2 * 130) % 900
        ring(cv, cx, cy, rr, AMBER, 0.45 * (1 - rr / 960), th=4)
    # share arrows burst
    for j in range(10):
        a = j / 10 * 2 * math.pi + 0.4
        p = eo(P(t, t0 + 0.15 + j * 0.03, t0 + 0.9 + j * 0.03))
        d = 140 + 360 * p
        x, y = cx + math.cos(a) * d, cy + math.sin(a) * d
        arrow(cv, x, y, a, 34, WHITE, p * (1 - P(t, T(40.9), T(41.3))))
    word_pop(cv, "انشروا", "K", 190, 540, 760, t0 + 0.05, t, WHITE)
    word_pop(cv, "قصتها", "K", 190, 540, 1000, T(39.72), t, AMBER)
    al2 = P(t, T(40.48), T(40.8))
    if al2 > 0:
        cv *= 1 - 0.0
        word_pop(cv, "خلّوا صوت رقية", "KX", 92, 540, 1380, T(40.48), t, WHITE)
        word_pop(cv, "يوصل لكل العراق", "K", 112, 540, 1540, T(41.36), t, AMBER)
    cv = cv * (1 - w) + w * 1.0
    return finish(cv, t, 0.035)


def arrow(cv, x, y, a, L, col, al):
    if al <= 0:
        return
    for s_ in np.linspace(-1, 1, 14):
        disc(cv, x + math.cos(a) * L * s_, y + math.sin(a) * L * s_, 4.5, col, al)
    for side in (-1, 1):
        b = a + math.pi + side * 0.6
        for s_ in np.linspace(0, 1, 8):
            disc(cv, x + math.cos(a) * L + math.cos(b) * 26 * s_, y + math.sin(a) * L + math.sin(b) * 26 * s_,
                 4.5, col, al)


def sc_alone(t):
    t0 = T(42.96)
    cv = bg_dark(t, (0.5, 0.5), 0.06)
    word_pop(cv, "لا تخلّونها", "K", 150, 540, 860, t0, t, WHITE, dur=0.7)
    word_pop(cv, "وحدها", "K", 210, 540, 1100, T(43.6), t, AMBER, dur=0.8)
    p = eio(P(t, T(43.9), T(44.6)))
    hbar(cv, 540 - 300 * p, 540 + 300 * p, 1250, 6, AMBER, p)
    return finish(cv, t, 0.04)


def sc_donate(t):
    t0 = T(44.7)
    cv = bg_dark(t, (0.5, 0.25), 0.12)
    d = IMG["donate"]
    p = eo(P(t, t0, t0 + 0.6))
    text(cv, "للتبرع لرقية", "K", 92, 540, 250, WHITE, p)
    hbar(cv, 400, 680, 340, 5, AMBER, p)
    for j, key in enumerate(("wallet", "bank")):
        q = eo(P(t, t0 + 0.2 + j * 0.18, t0 + 0.8 + j * 0.18))
        y = 470 + j * 420 + 40 * (1 - q)
        box(cv, 90, y, 990, y + 360, 32, (0.09, 0.09, 0.11), q)
        frame_line(cv, 90, y, 990, y + 360, 32, AMBER, q * 0.8, th=3)
        text(cv, d[key]["label"], "KX", 54, 930, y + 75, AMBER, q, align="r")
        text(cv, d[key]["number"], "PB", 96, 540, y + 190, WHITE, q)
        text(cv, d[key]["name"], "PM", 40, 540, y + 295, GREY, q)
    q = eo(P(t, t0 + 0.6, t0 + 1.2))
    text(cv, "نناشد", "PB", 36, 540, 1390, GREY, q)
    for i in range(6):
        col, row = i % 2, i // 2
        x = 790 if col == 0 else 290
        y = 1470 + row * 80
        text(cv, IMG["media"][i][1], "PM", 34, x, y, WHITE, q)
    text(cv, d["site"], "PB", 40, 540, 1790, AMBER, q)
    return finish(cv, t, 0.03)


# ---------------------------------------------------------------- timeline
CUTS = [  # (start, scene)
    (0.0, sc_call),
    (T(8.45), sc_appeal),
    (T(11.5), sc_selfie),
    (T(15.88), sc_clinic),
    (T(19.9), sc_papers),
    (T(23.48), sc_months),
    (T(31.04), sc_days),
    (T(33.52), sc_voices),
    (T(36.8), sc_door),
    (T(39.28), sc_share),
    (T(42.9), sc_alone),
    (T(44.7), sc_donate),
]


def scene_at(t):
    cur = CUTS[0]
    for c in CUTS:
        if t >= c[0]:
            cur = c
    return cur


def render(t):
    load_derived()
    s0, fn = scene_at(t)
    cv = fn(t)
    # transitions at cut points
    for i, (c, f2) in enumerate(CUTS[1:], 1):
        prev = CUTS[i - 1][1]
        dt = t - c
        if f2 is sc_appeal and -0.14 < dt < 0.18:     # glitch cut
            cv = glitch(cv, 1 - abs(dt) / 0.18, int(t * 30))
        if f2 is sc_selfie:                            # CRT off -> on
            if -0.3 < dt < 0:
                cv = crt(prev(t) if False else cv, 1 - P(dt, -0.3, 0))
            elif 0 <= dt < 0.45:
                cv = crt(cv, P(dt, 0, 0.45))
        if f2 is sc_clinic and -0.12 < dt < 0.16:     # whip
            k = 1 - abs(dt) / 0.16
            cv = hblur(np.roll(cv, int(-dt * 2400 * K), axis=1), 160 * k)
        if f2 is sc_papers and -0.05 < dt < 0.2:
            cv = cv * (1 - 0.0) + (1 - P(dt, -0.05, 0.2)) * 0.25
        if f2 is sc_months and -0.12 < dt < 0.16:     # vertical whip
            k = 1 - abs(dt) / 0.16
            cv = vblur(np.roll(cv, int(dt * 3800 * K), axis=0), 220 * k)
        if f2 is sc_days and -0.1 < dt < 0.22:        # flash + chroma
            k = 1 - P(dt, -0.1, 0.22)
            cv = chroma(np.clip(cv + 0.5 * k, 0, 1), 16 * k)
        if f2 is sc_voices and -0.14 < dt < 0.18:
            cv = glitch(cv, 0.7 * (1 - abs(dt) / 0.18), int(t * 30) + 5)
        if f2 is sc_alone and -0.2 < dt < 0.25:       # dip to black
            cv = cv * (abs(dt) / 0.25) ** 1.4
        if f2 is sc_donate and -0.25 < dt < 0.3:
            cv = cv * (abs(dt) / 0.3)
    # very first frames: fade from black + tiny chroma
    if t < 0.25:
        cv = cv * P(t, 0, 0.25)
    return (np.clip(cv, 0, 1) * 255 + 0.5).astype(np.uint8)


def load_derived():
    load()
    if "selfie_g" in IMG:
        return
    s = IMG["selfie"]
    IMG["selfie_g"] = np.clip(s * 0.45 + bw(s, 0.6) * 0.55, 0, 1)
    IMG["clinic_g"] = bw(IMG["clinic"], 0.4)
    IMG["doctors_g"] = bw(IMG["doctors"], 0.5, 1.2)
    c = IMG["treatment_card"]
    IMG["card_blur"] = cv2.GaussianBlur(c, (0, 0), 6)


def init(res):
    setres(res)
    load_derived()


def frame_bytes(i):
    return render(i / FPS).tobytes()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", type=int, default=1080)
    ap.add_argument("--still", default="")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    setres(a.res)
    OUT.mkdir(parents=True, exist_ok=True)
    if a.still:
        load_derived()
        d = Path(a.out or "/tmp")
        d.mkdir(parents=True, exist_ok=True)
        for s in a.still.split(","):
            t = float(s)
            Image.fromarray(render(t)).resize((540, 960), Image.LANCZOS).save(d / f"s_{t:05.2f}.jpg", quality=88)
        return
    n = int(DUR * FPS)
    vid = OUT / f"_v12_silent_{a.res}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                           "-crf", "19" if a.res == 1080 else "21", "-pix_fmt", "yuv420p", str(vid)],
                          stdin=subprocess.PIPE)
    with Pool(4, initializer=init, initargs=(a.res,)) as pool:
        for k, b in enumerate(pool.imap(frame_bytes, range(n), chunksize=4)):
            ff.stdin.write(b)
            if k % 150 == 0:
                print(f"{k}/{n}", flush=True)
    ff.stdin.close()
    ff.wait()
    print("wrote", vid)


if __name__ == "__main__":
    main()

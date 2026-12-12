"""Ruqayya v11 - appeal to five content creators. A completely new edit (design, animation, transitions).

Design: warm paper and deep crimson, black editorial type. Photos move as physical prints (polaroids that fly,
fan, drop and stack with real shadows); captions are karaoke-style with the spoken word on a crimson pill.
Transitions: iris, blinds, page-up, columns, zoom-blur, diagonal crimson wipe.
The forty seconds: a slot-machine "40", then a stopwatch pill counting down in the corner.
Her photos only, each once; no hand or wrist photos. Faces and documents are never altered.
It is an appeal, not an endorsement: the creators are addressed, never quoted or shown as supporters.
Usage: python3 build/film11.py [--stills t1,t2,...]"""
import json
import math
import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import film9 as f  # noqa: E402
import celebs10 as cb  # noqa: E402

W, H, FPS = f.W, f.H, 30
ROOT = f.ROOT
A11 = ROOT / "assets" / "v11"
OUT = ROOT / "output" / "v11"
VOICE = A11 / "voice" / "final_voice.wav"
PAPER = np.array((243, 237, 226), np.float32)
INKT = np.array((24, 22, 26), np.float32)
CRIM = np.array((196, 30, 52), np.float32)
CRIM2 = np.array((150, 18, 36), np.float32)
WHITE = np.array((255, 252, 246), np.float32)
GREY = np.array((120, 112, 104), np.float32)
f.ROSE = CRIM
P, ease, eout, lerp, clamp = f.P, f.ease, f.eout, f.lerp, f.clamp

WORDS = [(w["w"], w["s"], w["e"]) for w in json.load(open(A11 / "work" / "words.json"))]
PEOPLE = json.load(open(A11 / "people" / "people.json"))
CROPS = ["01_junaid_crop.png", "02_gaim_crop.png", "03_hus_crop.png", "04_jafar_crop.png", "05_ahmed_crop.png"]
N = len(PEOPLE)
T_ZERO = WORDS[-1][2]
T_DON = 40.35
DUR = 45.0
NFR = int(round(DUR * FPS))
ACCENT = {"أربعين", "سرطان", "بالعظم.", "وزاد.", "ماكو", "قصتها.", "وياها،", "علاجها.", "ستوري"}


def idx(word, after=0):
    return next(i for i, w in enumerate(WORDS) if w[0] == word and i >= after)


def ws(i0, i1):
    return [WORDS[i][0] for i in range(i0, i1 + 1)], [WORDS[i][1] for i in range(i0, i1 + 1)]


def tw(i):
    return WORDS[i][1]


I_NATLUB = idx("نطلب")
I_ARB = idx("أربعين")
I_THANYA = idx("ثانية")
I_YMKN = idx("يمكن")
I_BNAYA = idx("بنية.")
I_HAY = idx("هاي")
I_SANA = idx("سنة.")
I_ADHA = idx("عدها")
I_ATHM = idx("بالعظم.")
I_SAWWAT = idx("سوّت")
I_KIMIA = idx("كيمياوي…")
I_BAS = idx("بس", I_KIMIA)
I_ZAD = idx("وزاد.")
I_ILAJ = idx("علاجها")
I_IRAQ = idx("بالعراق…")
I_MILF = idx("وملفها")
I_MUHAD = idx("ومحد")
I_WAHNA = idx("وهنا")
I_INTU = idx("انتو")
I_NWSL = idx("نوصلهم.")
I_KUL = idx("كل")
I_QISSA = idx("قصتها.")
I_STORY = idx("ستوري")
I_ILAJHA = idx("علاجها.")
I_LA = idx("لا", I_ILAJHA)
NAMED = [idx("جنيد"), idx("غيم"), idx("حسين"), idx("جعفر"), idx("أحمد")]
REV = [tw(i) - 0.10 for i in NAMED]

T_SECS = tw(I_NATLUB) - 0.12
T_SELFIE = tw(I_HAY) - 0.25
T_CARD = tw(I_ADHA) - 0.15
T_TREAT = tw(I_SAWWAT) - 0.15
T_PET = tw(I_BAS) - 0.12
T_FILE = tw(I_ILAJ) - 0.22
T_TURN = tw(I_WAHNA) - 0.12
T_NAMES = REV[0] - 0.08
T_REACH = tw(I_INTU) - 0.10
T_HUG = tw(I_STORY) - 0.18

# ----------------------------------------------------------------------------- assets
C = {}


def circle_mask(d, feather=2.0):
    yy, xx = np.mgrid[0:d, 0:d].astype(np.float32)
    r = np.sqrt((xx - d / 2 + 0.5) ** 2 + (yy - d / 2 + 0.5) ** 2)
    return np.clip((d / 2 - r) / feather, 0, 1)


def rmask(w, h, r):
    return f.rrect_mask(w, h, 0, 0, w, h, r)


def lblit(arr, a, x0, y0, col, alpha=1.0):
    """blit a glyph tile onto a local array (RGB, or a single-channel mask when col is None)"""
    h, w = a.shape
    Hh, Ww = arr.shape[:2]
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(Ww, x0 + w), min(Hh, y0 + h)
    if X1 <= X0 or Y1 <= Y0:
        return
    m = a[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] * alpha
    if arr.ndim == 2:
        arr[Y0:Y1, X0:X1] = np.maximum(arr[Y0:Y1, X0:X1], m)
    else:
        arr[Y0:Y1, X0:X1] += (np.asarray(col, np.float32) - arr[Y0:Y1, X0:X1]) * m[..., None]


def ltext(arr, text, fk, size, cx, y, col):
    a, pad, adv, asc = f.glyph(text, fk, size)
    lblit(arr, a, int(round(cx - adv / 2 - pad)), int(round(y - pad)), col)


def polaroid(photo, pw, ph, border=30, bottom=120, circle=False):
    """a print: white border, photo inside, rounded corners -> (rgb float, mask)"""
    w, h = pw + 2 * border, ph + border + bottom
    img = np.empty((h, w, 3), np.float32)
    img[:] = WHITE
    ph_ = cv2.resize(photo, (pw, ph), interpolation=cv2.INTER_AREA)
    if circle:                                # the creators' profile pictures are circles: keep them round
        cm = cv2.resize(circle_mask(1200), (pw, ph))[..., None]
        ph_ = WHITE * (1 - cm) + ph_ * cm
    img[border:border + ph, border:border + pw] = ph_
    return img, rmask(w, h, 16)


def fit_crop(img, aspect, cx=0.5, cy=0.5):
    h, w = img.shape[:2]
    if w / h > aspect:
        nw = int(h * aspect)
        x0 = int(clamp(cx * w - nw / 2, 0, w - nw))
        return img[:, x0:x0 + nw]
    nh = int(w / aspect)
    y0 = int(clamp(cy * h - nh / 2, 0, h - nh))
    return img[y0:y0 + nh]


def load11():
    f.load()
    if C:
        return
    for k in ("hug", "pet_report", "clinic"):
        C[k] = cv2.cvtColor(cv2.imread(str(A11 / "work" / f"{k}_4000.png")), cv2.COLOR_BGR2RGB)
    av = []
    for fn in CROPS:
        im = cv2.cvtColor(cv2.imread(str(A11 / "people" / fn)), cv2.COLOR_BGR2RGB)
        h, w = im.shape[:2]
        r = int(min(h, w) * 0.485)
        im = im[h // 2 - r:h // 2 + r, w // 2 - r:w // 2 + r]
        big = cv2.resize(im, (1200, 1200), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
        bl = cv2.GaussianBlur(big, (0, 0), 2.0)
        av.append(np.clip(big * 1.3 - bl * 0.3, 0, 255))
    C["av"] = av
    C["pola"] = [polaroid(a, 600, 600, circle=True) for a in av]
    card = fit_crop(f.G["card"].astype(np.float32), 0.80, 0.42, 0.55)
    C["card_pola"] = polaroid(card, 1300, 1625, border=44, bottom=170)
    pet = C["pet_report"].astype(np.float32)
    C["pet_card"] = (cv2.resize(pet, (1500, 2000), interpolation=cv2.INTER_AREA), rmask(1500, 2000, 10))
    # grounds: paper, crimson, dark
    g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    xx = np.linspace(-1, 1, W, dtype=np.float32)[None, :, None]
    paper = PAPER * (1 - 0.05 * g) - 10 * xx ** 2
    rng = np.random.default_rng(5)
    fib = cv2.GaussianBlur(rng.normal(0, 1, (H // 4, W // 4)).astype(np.float32), (0, 0), 1.2)
    paper = paper + cv2.resize(fib, (W, H))[..., None] * 3.0
    C["paper"] = paper.astype(np.float32)
    yy, xx2 = np.mgrid[0:H, 0:W].astype(np.float32)
    rr = np.sqrt(((xx2 - W / 2) / W) ** 2 + ((yy - H * 0.42) / H) ** 2)
    cr = np.empty((H, W, 3), np.float32)
    cr[:] = CRIM
    C["crim"] = cr + (CRIM2 - CRIM) * np.clip(rr * 1.6, 0, 1)[..., None]
    dk = np.empty((H, W, 3), np.float32)
    dk[:] = INKT
    C["dark"] = dk + 14 * np.clip(1 - rr * 1.5, 0, 1)[..., None]
    # tear-off calendar sheets
    C["sheets"] = []
    for n in range(1, 5):
        sw, shh = 900, 980
        s = np.empty((shh, sw, 3), np.float32)
        s[:] = WHITE
        s[:230] = CRIM
        ltext(s, "الشهر", "M", 92, sw / 2, 60, WHITE)
        ltext(s, str(n), "B", 560, sw / 2, 260, INKT)
        C["sheets"].append((s, rmask(sw, shh, 30)))
    # the stamp (mask, drawn in crimson)
    st = f.rrect_mask(1500, 420, 14, 14, 1486, 406, 40) - f.rrect_mask(1500, 420, 32, 32, 1468, 388, 26)
    st = np.clip(st, 0, 1)
    a, pad, adv, asc = f.glyph("ومحد رد عليه", "B", 170)
    lblit(st, a, int(750 - adv / 2 - pad), int(210 - asc * 0.62 - pad), None)
    C["stamp"] = st
    C["cache"] = {}


# ----------------------------------------------------------------------------- drawing primitives
def sprite(cv, img, m, cx, cy, s=1.0, ang=0.0, alpha=1.0, sh=0.0, col=None):
    """place an image (or one colour through a mask) rotated/scaled about its centre, with a soft shadow"""
    if alpha <= 0.003 or s <= 0.01:
        return
    h, w = m.shape
    a = math.radians(ang)
    c, sn = math.cos(a) * s, math.sin(a) * s
    pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    xs = [cx + c * x - sn * y for x, y in pts]
    ys = [cy + sn * x + c * y for x, y in pts]
    pad = int(140 * s) if sh > 0 else 2
    X0, Y0 = int(max(0, min(xs) - pad)), int(max(0, min(ys) - pad))
    X1, Y1 = int(min(W, max(xs) + pad)), int(min(H, max(ys) + pad))
    if X1 <= X0 or Y1 <= Y0:
        return
    M = np.float32([[c, -sn, cx - X0 - (c * w / 2 - sn * h / 2)], [sn, c, cy - Y0 - (sn * w / 2 + c * h / 2)]])
    size = (X1 - X0, Y1 - Y0)
    wm = cv2.warpAffine(m, M, size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    reg = cv[Y0:Y1, X0:X1]
    if sh > 0:
        M2 = M.copy()
        M2[1, 2] += 46 * s
        sm = cv2.warpAffine(m, M2, size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        sm = cv2.GaussianBlur(sm, (0, 0), max(2, 34 * s))
        reg *= (1 - sm * sh * alpha)[..., None]
    if col is not None:
        reg += (np.asarray(col, np.float32) - reg) * (wm * alpha)[..., None]
        return
    wi = cv2.warpAffine(img, M, size, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    reg += (wi - reg) * (wm * alpha)[..., None]


def avatar(cv, i, cx, cy, r, alpha=1.0, ring=None, ring_a=0.0, ring_th=8):
    if alpha <= 0 or r < 4:
        return
    d = int(round(2 * r))
    key = (i, d)
    if key not in C["cache"]:
        if len(C["cache"]) > 120:
            C["cache"].clear()
        im = cv2.resize(C["av"][i], (d, d), interpolation=cv2.INTER_AREA if d < 1200 else cv2.INTER_CUBIC)
        C["cache"][key] = (im, circle_mask(d))
    im, m = C["cache"][key]
    x0, y0 = int(round(cx - d / 2)), int(round(cy - d / 2))
    Xa, Ya, Xb, Yb = max(0, x0), max(0, y0), min(W, x0 + d), min(H, y0 + d)
    if Xb <= Xa or Yb <= Ya:
        return
    mm = m[Ya - y0:Yb - y0, Xa - x0:Xb - x0, None] * alpha
    cv[Ya:Yb, Xa:Xb] += (im[Ya - y0:Yb - y0, Xa - x0:Xb - x0] - cv[Ya:Yb, Xa:Xb]) * mm
    if ring is not None and ring_a > 0:
        f.ring(cv, cx, cy, r + ring_th * 0.6, ring, ring_a * alpha, th=ring_th)


def fill_rrect(cv, x0, y0, x1, y1, r, col, alpha):
    if alpha <= 0:
        return
    X0, Y0, X1, Y1 = int(max(0, x0 - 2)), int(max(0, y0 - 2)), int(min(W, x1 + 2)), int(min(H, y1 + 2))
    if X1 <= X0 or Y1 <= Y0:
        return
    m = f.rrect_mask(X1 - X0, Y1 - Y0, x0 - X0, y0 - Y0, x1 - X0, y1 - Y0, r)
    cv[Y0:Y1, X0:X1] += (np.asarray(col, np.float32) - cv[Y0:Y1, X0:X1]) * (m * alpha)[..., None]


def pill_text(cv, text, fk, size, cx, y, bg, fg, alpha=1.0, padx=0.55):
    a, pad, adv, asc = f.glyph(text, fk, size)
    w = adv + size * padx * 2
    hh = size * 1.55
    fill_rrect(cv, cx - w / 2, y, cx + w / 2, y + hh, hh / 2, bg, alpha)
    f.blit(cv, a, int(cx - adv / 2 - pad), int(y + (hh - asc) / 2 - pad - size * 0.08), fg, alpha)


def words_pop(cv, words, times, t, fk, size, cx, y, cols, maxw=1900, lh=1.3):
    """word-by-word: each word scales up from 70% with a small overshoot, centred lines"""
    lines = f.layout(words, fk, size, maxw)
    for li, (ln, lw) in enumerate(lines):
        right = cx + lw / 2
        for i, xo, ww in ln:
            p = P(t, times[i] - 0.05, times[i] + 0.30)
            if p <= 0:
                continue
            k = 1 + 0.12 * math.sin(math.pi * min(1, p * 1.3)) * (1 - p)
            s = lerp(0.7, 1.0, eout(p, 3)) * k
            a, pad, adv, asc = f.glyph(words[i], fk, size)
            wx = right - xo - adv / 2
            wy = y + li * size * lh + size * 0.55
            sprite(cv, None, a, wx, wy, s=s, alpha=clamp(p * 2.5), col=cols[i])


def ein_(x):
    return x * x * (3 - 2 * x) * x if x > 0 else 0.0


# ----------------------------------------------------------------------------- karaoke captions
def kcap(cv, t, i0, i1, y=3040, size=92, dark=False):
    words, times = ws(i0, i1)
    a, b = times[0], WORDS[i1][2]
    if t < a - 0.25 or t > b + 0.55:
        return
    al = eout(P(t, a - 0.25, a + 0.05), 3) * (1 - ease(P(t, b + 0.25, b + 0.55)))
    lines = f.layout(words, "M", size, 1640)
    lp = int(size * 1.62)
    hgt = len(lines) * lp + 56
    yy = y + (1 - al) * 60
    fill_rrect(cv, 130, yy, W - 130, yy + hgt, 54, INKT if dark else PAPER, 0.94 * al)
    for li, (ln, lw) in enumerate(lines):
        right = W / 2 + lw / 2
        ly = yy + 28 + li * lp
        for i, xo, ww in ln:
            ga, pad, adv, asc = f.glyph(words[i], "M", size)
            st = times[i]
            en = times[i + 1] if i + 1 < len(times) else b + 0.25
            x0 = right - xo - adv
            if st - 0.04 <= t < en:
                k = eout(P(t, st - 0.04, st + 0.12), 3)
                fill_rrect(cv, x0 - 20 - 6 * (1 - k), ly + 2, x0 + adv + 20 + 6 * (1 - k), ly + lp - 14, 30, CRIM,
                           al * k)
                col = WHITE
            elif t >= en:
                col = CRIM if words[i] in ACCENT else (WHITE if dark else INKT)
            else:
                col = (WHITE * 0.35 + INKT * 0.65) if dark else (INKT * 0.28 + PAPER * 0.72)
            f.blit(cv, ga, int(x0 - pad), int(ly + (lp - 12 - asc) / 2 - pad - size * 0.10), col, al)


# ----------------------------------------------------------------------------- stopwatch
def remaining(t):
    return max(0.0, 40.0 * (1 - t / T_ZERO))


def stopwatch(cv, t, alpha):
    if alpha <= 0:
        return
    x0, y0, x1, y1 = 110, 110, 560, 250
    fill_rrect(cv, x0, y0, x1, y1, 70, INKT, 0.92 * alpha)
    rem = remaining(t)
    frac = rem / 40.0
    cx, cy, r = x0 + 70, (y0 + y1) / 2, 40
    f.ring(cv, cx, cy, r, WHITE, 0.25 * alpha, th=8)
    if frac > 0.002:
        cb.arc(cv, cx, cy, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * frac, CRIM, alpha, 9)
    sec = int(math.ceil(rem - 1e-6))
    pulse = 0.5 + 0.5 * math.cos((rem % 1) * 2 * math.pi)
    f.disc(cv, cx, cy, 9 + 3 * pulse, CRIM, alpha)
    f.ltr_text(cv, f"0:{sec:02d}", "S", 84, x0 + 300, cy - 50, WHITE, alpha)


# ----------------------------------------------------------------------------- scenes
FAN = [(-600, 150, -15), (-300, 45, -7.5), (0, 0, 0), (300, 45, 7.5), (600, 150, 15)]
FAN_WHO = [4, 3, 0, 2, 1]                     # creator on each fan slot (the first named in the centre)


def sc_hook(t):
    """'شوفوا هالوجوه زين… خمس أشخاص،' - five prints fly up and fan out"""
    cv = C["paper"].copy()
    words, times = ws(0, 2)
    words_pop(cv, words, times, t, "B", 160, W / 2, 330, [INKT, INKT, CRIM])
    for j in [0, 4, 1, 3, 2]:                 # outer cards first, centre on top
        dx, dy, ang = FAN[j]
        s0 = 0.05 + [2, 1, 0, 1, 2][j] * 0.12
        p = P(t, s0, s0 + 0.75)
        if p <= 0:
            continue
        e = eout(p, 4)
        img, m = C["pola"][FAN_WHO[j]]
        sprite(cv, img, m, W / 2 + dx * e, lerp(H + 600, 1850 + dy, e), s=0.95, ang=lerp(ang * 3 + 20, ang, e),
               sh=0.45)
    tk = tw(idx("خمس"))
    k = eout(P(t, tk - 0.1, tk + 0.35), 4)
    if k > 0:
        pill_text(cv, "خمس أشخاص · صوت واحد", "S", 78, W / 2, 2800 + (1 - k) * 40, CRIM, WHITE, k)
        names = "  ·  ".join(p_["name"].split()[0] for p_ in PEOPLE)
        f.static_text(cv, names, "M", 62, W / 2, 3060, INKT, k * 0.8, sh=0)
    return cv


def roll_digits(cv, t, txt, t_settle, cx, y, size, col, alpha=1.0, spin=0.9):
    """slot-machine digits that spin and land on txt at t_settle"""
    gl = [f.glyph(ch, "B", size) for ch in txt]
    total = sum(g_[2] for g_ in gl) + size * 0.04 * (len(txt) - 1)
    x = cx - total / 2
    step = size * 1.05
    for j, (ch, g_) in enumerate(zip(txt, gl)):
        p = P(t, t_settle - spin + j * 0.12, t_settle + j * 0.12)
        r = (1 - eout(p, 3)) * (10 + 4 * j)
        base = int(math.floor(r))
        fr = r - base
        for q in (0, 1):
            d = str((int(ch) + base + q) % 10)
            a, pad, adv, asc = f.glyph(d, "B", size)
            yy = y + (fr - q) * step
            f.blit(cv, a, int(x + (g_[2] - adv) / 2 - pad), int(yy - pad), col, alpha,
                   clip=(y - size * 0.05, y + size * 1.0))
        x += g_[2] + size * 0.04


def sc_secs(t):
    """'نطلب منكم أربعين ثانية بس… يمكن تفرق بحياة بنية.' - crimson ground, the forty spins in"""
    cv = C["crim"].copy()
    words, times = ws(I_NATLUB, I_NATLUB + 1)
    words_pop(cv, words, times, t, "M", 110, W / 2, 620, [WHITE, WHITE])
    ta = tw(I_ARB)
    k = eout(P(t, ta - 0.8, ta - 0.4), 3)
    if k > 0:
        roll_digits(cv, t, "40", ta + 0.15, W / 2, 900, 880, WHITE, k)
    words, times = ws(I_THANYA, I_THANYA + 1)
    words_pop(cv, words, times, t, "S", 150, W / 2, 1880, [WHITE, WHITE])
    g = eout(P(t, tw(I_THANYA), tw(I_THANYA) + 0.6))
    f.hline(cv, W / 2 - 420 * g, W / 2 + 420 * g, 2170, WHITE, 0.6, th=6)
    words, times = ws(I_YMKN, I_BNAYA)
    words_pop(cv, words, times, t, "B", 140, W / 2, 2420, [WHITE, WHITE, WHITE, INKT])
    return cv


def sc_selfie(t):
    """her photo in a tall arch window on paper; her name set huge behind it"""
    cv = C["paper"].copy()
    p = P(t, T_SELFIE, T_CARD + 0.3)
    k = eout(P(t, T_SELFIE - 0.1, T_SELFIE + 0.7), 3)
    a, pad, adv, asc = f.glyph("رقية", "B", 760)
    f.blit(cv, a, int(W / 2 - adv / 2 - pad), int(160 - pad + (1 - k) * 80), INKT, k)
    ww, hh = int(lerp(1300, 1480, ease(p))), int(lerp(2050, 2240, ease(p)))
    X0, Y0 = int(W / 2 - ww / 2), 900
    x, y = f.drift(t, 2)
    ph = f.cam(f.G["selfie"], 0.56 + x, 0.52 + y, lerp(1.0, 1.08, ease(p)), out_w=ww, out_h=hh)
    m = np.maximum(f.rrect_mask(ww, hh, 0, 0, ww, hh * 0.7, ww / 2), f.rrect_mask(ww, hh, 0, hh * 0.3, ww, hh, 40))
    rev = eout(P(t, T_SELFIE - 0.05, T_SELFIE + 0.6), 3)
    if rev < 1:
        m[int(hh * rev):] = 0
    reg = cv[Y0:Y0 + hh, X0:X0 + ww]
    reg += (ph - reg) * m[..., None]
    tA = tw(idx("واحد"))
    kb = eout(P(t, tA - 0.1, tA + 0.35), 4)
    if kb > 0:
        s = lerp(0.4, 1.0, kb) * (1 + 0.1 * math.sin(math.pi * kb))
        bx, by = X0 + ww - 40, Y0 + 640
        f.disc(cv, bx, by, 230 * s, CRIM, kb)
        f.ltr_text(cv, "21", "B", int(190 * s), bx, by - 150 * s, WHITE, kb)
        f.static_text(cv, "سنة", "M", int(70 * s), bx, by + 50 * s, WHITE, kb, sh=0)
    tk = tw(idx("كربلاء،"))
    kk = eout(P(t, tk - 0.1, tk + 0.4), 4)
    if kk > 0:
        pill_text(cv, "كربلاء · العراق", "S", 70, X0 + 300 - (1 - kk) * 80, Y0 + 1500, INKT, WHITE, kk)
    return cv


def sc_card(t):
    """'عدها سرطان بالعظم.' - her treatment card drops onto the table as a print"""
    cv = C["paper"].copy()
    e = eout(P(t, T_CARD - 0.25, T_CARD + 0.6), 4)
    img, m = C["card_pola"]
    sprite(cv, img, m, W / 2 + 40, lerp(-1500, 1560, e), s=lerp(1.25, 1.0, e),
           ang=lerp(-18, -4, e) - 0.6 * max(0, t - T_CARD), sh=0.5)
    pill_text(cv, "التشخيص", "M", 64, W / 2, 230, INKT, WHITE, eout(P(t, T_CARD, T_CARD + 0.4)))
    return cv


def sc_treat(t):
    """'سوّت عمليات، وأخذت كيمياوي…' - two frames: the bedside round and the consultation"""
    cv = C["paper"].copy()
    p = P(t, T_TREAT - 0.3, T_PET + 0.3)
    gap = 26
    hh = (H - 3 * gap) // 2
    x, y = f.drift(t, 4)
    top = f.cam(f.G["doctors"], lerp(0.40, 0.56, ease(p)) + x, 0.48 + y, 1.06, out_w=W - 2 * gap, out_h=hh)
    bot = f.cam(C["clinic"], lerp(0.62, 0.46, ease(p)), 0.48, lerp(1.12, 1.04, ease(p)), out_w=W - 2 * gap,
                out_h=hh)
    k1 = eout(P(t, T_TREAT - 0.2, T_TREAT + 0.35), 3)
    tk = tw(idx("وأخذت"))
    k2 = eout(P(t, tk - 0.25, tk + 0.3), 3)
    m = rmask(W - 2 * gap, hh, 40)
    r1 = cv[gap:gap + hh, gap:W - gap]
    r1 += (top - r1) * (m * k1)[..., None]
    yb = 2 * gap + hh + int((1 - k2) * 200)
    r2 = cv[yb:yb + hh, gap:W - gap]
    hb = r2.shape[0]
    r2 += (bot[:hb] - r2) * (m[:hb] * k2)[..., None]
    return cv


def sc_pet(t):
    """'بس المرض رجعلها وزاد.' - the latest scan report; the camera moves down to its conclusion"""
    cv = C["dark"].copy()
    p = P(t, T_PET - 0.3, T_FILE + 0.3)
    img, m = C["pet_card"]
    k = eout(P(t, T_PET - 0.2, T_PET + 0.5), 3)
    s = lerp(1.05, 2.0, ease(p))
    fx, fy = lerp(0.50, 0.52, ease(p)), lerp(0.30, 0.57, ease(p))
    cx = W / 2 - (fx - 0.5) * 1500 * s
    cy = H * 0.44 - (fy - 0.5) * 2000 * s + (1 - k) * 500
    sprite(cv, img, m, cx, cy, s=s, ang=lerp(-3, 0, ease(p)), sh=0.6, alpha=k)
    pill_text(cv, "تقرير الفحص الأخير", "M", 64, W / 2, 230, CRIM, WHITE, k)
    return cv


def sc_file(t):
    """treatment not in Iraq; the Ministry file; a tear-off calendar counts four months; the stamp"""
    cv = C["paper"].copy()
    words, times = ws(I_ILAJ, I_IRAQ)
    words_pop(cv, words, times, t, "B", 150, W / 2, 330, [INKT, CRIM, INKT])
    tf = tw(I_MILF)
    k = eout(P(t, tf - 0.2, tf + 0.4), 4)
    if k > 0:
        pill_text(cv, "ملفها بوزارة الصحة", "S", 80, W / 2, 640 + (1 - k) * 40, INKT, WHITE, k)
    c0 = tw(idx("أكثر"))
    kc = eout(P(t, tf + 0.3, tf + 0.9), 4)
    if kc > 0:
        cx, cy = W / 2, 1720
        for n in (4, 3, 2, 1):                # 4 at the bottom, 1 on top; 1-3 tear away in turn
            s_img, s_m = C["sheets"][n - 1]
            tt = c0 + 0.05 + (n - 1) * 0.42
            q = P(t, tt, tt + 0.55) if n < 4 else 0.0
            if q >= 1:
                continue
            e = ein_(q)
            off = (4 - n) * 10
            sprite(cv, s_img, s_m, cx - 220 * e + off, cy + 900 * e * e + off, s=0.95,
                   ang=-24 * e, alpha=kc * (1 - q ** 3), sh=0.35 if n == 4 else 0.12)
        for j in range(6):
            f.disc(cv, cx - 300 + j * 120, cy - 470, 20, INKT, kc)
        f.static_text(cv, "أكثر من أربع أشهر", "S", 96, W / 2, 2340, INKT, eout(P(t, c0, c0 + 0.4)), sh=0)
    tn = tw(I_MUHAD)
    ks = P(t, tn - 0.08, tn + 0.22)
    if ks > 0:
        sprite(cv, None, C["stamp"], W / 2, 2880, s=lerp(1.6, 1.0, eout(ks, 3)), ang=-7,
               alpha=clamp(ks * 3) * 0.95, col=CRIM)
    return cv


def sc_turn(t):
    """'وهنا يجي دوركم…' - crimson, the words punch in"""
    cv = C["crim"].copy()
    words, times = ws(I_WAHNA, I_WAHNA + 2)
    words_pop(cv, words, times, t, "B", 240, W / 2, 1450, [WHITE, WHITE, INKT])
    return cv


DROP = [-6, 5, -3, 7, -2]


def sc_names(t):
    """the five named one by one: each print drops onto the stack; name and handle below"""
    cv = C["paper"].copy()
    pill_text(cv, "نناشد", "S", 74, W / 2, 210, CRIM, WHITE, 1.0)
    j = max([n for n in range(N) if t >= REV[n] - 0.12] or [0])
    for n in range(N):
        p = P(t, REV[n] - 0.12, REV[n] + 0.33)
        if p <= 0:
            continue
        e = eout(p, 4)
        img, m = C["pola"][n]
        sprite(cv, img, m, W / 2 + lerp(-900, 0, e), lerp(400, 1520, e), s=lerp(1.9, 1.55, e),
               ang=lerp(-30, DROP[n], e), sh=0.5, alpha=clamp(p * 4))
    k = eout(P(t, REV[j], REV[j] + 0.35), 4)
    f.static_text(cv, PEOPLE[j]["name"], "B", 150, W / 2, 2650 + (1 - k) * 40, INKT, k, sh=0)
    pill_text(cv, PEOPLE[j]["handle"], "M", 74, W / 2, 2920 + (1 - k) * 40, CRIM, WHITE, k)
    for i in range(N):
        f.disc(cv, W / 2 + (2 - i) * 70, 3420, 15 if i == j else 10, CRIM if i <= j else GREY,
               1.0 if i <= j else 0.5)
    return cv


TILES = [(160 + c * 210, 1250 + r * 350) for r in range(5) for c in range(9)]


def sc_reach(t):
    """'انتو صوتكم يوصل لناس احنا ما نوصلهم' - from the five, a wave lights up screen after screen"""
    cv = C["dark"].copy()
    t0 = T_REACH
    ay = 3240
    xs = [W / 2 + (2 - i) * 330 for i in range(N)]
    for (x, y) in TILES:
        dmin = min(math.hypot(x + 85 - xx, y + 150 - ay) for xx in xs)
        lit = eout(clamp((t - t0 - 0.2 - (dmin - 200) / 1400) / 0.35), 3)
        fill_rrect(cv, x, y, x + 170, y + 300, 26, WHITE, 0.08 + 0.06 * (1 - lit))
        if lit > 0:
            fill_rrect(cv, x + 6, y + 6, x + 164, y + 294, 22, CRIM, 0.95 * lit)
            f.disc(cv, x + 85, y + 120, 34, WHITE, 0.9 * lit)
            f.hline(cv, x + 40, x + 130, y + 210, WHITE, 0.7 * lit, th=10)
            f.hline(cv, x + 55, x + 115, y + 245, WHITE, 0.5 * lit, th=10)
    for i, x in enumerate(xs):
        k = eout(P(t, t0 - 0.2 + i * 0.06, t0 + 0.3 + i * 0.06), 4)
        avatar(cv, i, x, ay, 140, k, ring=WHITE, ring_a=0.8, ring_th=8)
    t_out = tw(I_KUL) - 0.45
    al = 1 - ease(P(t, t_out, t_out + 0.3))
    if al > 0:
        top = cv[:1220].copy()
        words, times = ws(I_INTU, I_NWSL)
        words_pop(cv, words, times, t, "B", 122, W / 2, 380, [CRIM if w == "صوتكم" else WHITE for w in words])
        cv[:1220] = top + (cv[:1220] - top) * al
    words, times = ws(I_KUL, I_QISSA)
    words_pop(cv, words, times, t, "B", 122, W / 2, 380, [CRIM if w in ACCENT else WHITE for w in words])
    return cv


def sc_hug(t):
    """'ستوري وحدة منكم…' - the hospital hug, framed as a story; it opens full for the last words"""
    cv = C["paper"].copy()
    tl = tw(I_LA)
    e = ease(P(t, tl - 0.55, tl + 0.05))
    k = eout(P(t, T_HUG - 0.1, T_HUG + 0.6), 3)
    x0, x1 = lerp(170, 0, e), lerp(W - 170, W, e)
    y0, y1 = lerp(330, 0, e) + (1 - k) * 900, lerp(H - 300, H, e) + (1 - k) * 900
    p = P(t, T_HUG, DUR)
    ph = f.cam(C["hug"], 0.46, lerp(0.42, 0.38, ease(p)), lerp(1.04, 1.14, ease(p)))
    ph *= f.G["SCRIM"]
    if e < 0.99:
        sm = cv2.GaussianBlur(f.rrect_mask(W, H, x0, y0 + 40, x1, y1 + 40, 64), (0, 0), 40)
        cv *= (1 - 0.35 * sm * (1 - e))[..., None]
    m = f.rrect_mask(W, H, x0, y0, x1, y1, lerp(64, 0, e))
    cv += (ph - cv) * (m * k)[..., None]
    if e < 0.99:
        segw = (x1 - x0 - 120 - (N - 1) * 14) / N
        for i in range(N):
            sx1 = x1 - 60 - i * (segw + 14)
            fl = clamp((t - (T_HUG + 0.25 + i * 0.6)) / 0.6)
            f.hline(cv, sx1 - segw, sx1, y0 + 56, WHITE, 0.35 * (1 - e) * k, th=9)
            if fl > 0:
                f.hline(cv, sx1 - segw * fl, sx1, y0 + 56, WHITE, 0.95 * (1 - e) * k, th=9)
            avatar(cv, i, sx1 - segw / 2, y0 + 150, 52, (1 - e) * k * (0.55 + 0.45 * (fl > 0)),
                   ring=CRIM, ring_a=0.95 if 0 < fl < 1 else 0.0, ring_th=6)
    kd = P(t, tl - 0.4, tl)
    gg = np.linspace(0, 1, H, dtype=np.float32)
    cv *= (1 - 0.5 * kd * np.clip(1 - np.abs(gg - 0.58) / 0.24, 0, 1) ** 1.2)[:, None, None]
    words, times = ws(I_LA, I_LA + 2)
    words = [w.rstrip(".") for w in words]
    words_pop(cv, words, times, t, "B", 200, W / 2, 2050, [WHITE, WHITE, CRIM])
    return cv


def sc_donate(t):
    """the donation details exactly as in the v9 film (kept in the private v9 script, not in this file)"""
    return f.sc_donate((t - T_DON) * 1.6 + f.VO_END)


SC = [(sc_hook, 0.0, T_SECS), (sc_secs, T_SECS, T_SELFIE), (sc_selfie, T_SELFIE, T_CARD),
      (sc_card, T_CARD, T_TREAT), (sc_treat, T_TREAT, T_PET), (sc_pet, T_PET, T_FILE),
      (sc_file, T_FILE, T_TURN), (sc_turn, T_TURN, T_NAMES), (sc_names, T_NAMES, T_REACH),
      (sc_reach, T_REACH, T_HUG), (sc_hug, T_HUG, T_DON), (sc_donate, T_DON, DUR)]
TR_ = [(0.28, "iris"), (0.30, "blinds"), (0.26, "pageup"), (0.28, "columns"), (0.28, "zoomblur"),
       (0.28, "diag"), (0.26, "iris"), (0.26, "pageup"), (0.30, "zoomblur"), (0.30, "columns"),
       (0.34, "blinds")]
CAPS = [(sc_selfie, I_HAY, I_SANA), (sc_card, I_ADHA, I_ATHM), (sc_treat, I_SAWWAT, I_KIMIA),
        (sc_pet, I_BAS, I_ZAD), (sc_hug, I_STORY, I_ILAJHA)]


def mix(kind, A, B, t, p):
    a, b = A(t), B(t)
    if kind == "iris":                         # B opens as a growing circle from the centre
        e = ease(p)
        r = e * math.hypot(W, H) * 0.85
        yy, xx = np.ogrid[0:H, 0:W]
        d = np.sqrt((xx - W / 2) ** 2 + (yy - H * 0.80) ** 2)
        m = np.clip((r - d) / 6 + 0.5, 0, 1).astype(np.float32)[..., None]
        a = cv2.warpAffine(a, cv2.getRotationMatrix2D((W / 2, H * 0.48), 0, 1 + 0.06 * e), (W, H),
                           borderMode=cv2.BORDER_REFLECT)
        return a * (1 - m) + b * m
    if kind == "blinds":                       # ten horizontal blinds turn over from A to B, top first
        n = 10
        bh = H / n
        yy = np.arange(H, dtype=np.float32)
        band = (yy % bh) / bh
        q = np.clip(p * 1.6 - np.floor(yy / bh) / n * 0.6, 0, 1)
        m = np.clip((q - band) * 40, 0, 1).astype(np.float32)[:, None, None]
        return a * (1 - m) + b * m
    if kind == "pageup":                       # B slides up as a sheet over A, which recedes
        e = ease(p)
        off = int((1 - e) * H)
        out = cv2.warpAffine(a, cv2.getRotationMatrix2D((W / 2, H / 2), 0, 1 - 0.06 * e), (W, H),
                             borderMode=cv2.BORDER_REFLECT) * (1 - 0.45 * e)
        if off < H:
            out[off:] = b[:H - off]
            sh0 = max(0, off - 120)
            if off > sh0:
                g = np.linspace(0, 1, off - sh0, dtype=np.float32)[:, None, None]
                out[sh0:off] *= 1 - 0.4 * g
        return out
    if kind == "columns":                      # three columns rise in turn (right first), revealing B
        out = a.copy()
        cw = W // 3
        for c in range(3):
            q = ease(clamp(p * 1.5 - (2 - c) * 0.25))
            off = int((1 - q) * H)
            x0, x1 = c * cw, W if c == 2 else (c + 1) * cw
            if off < H:
                out[off:, x0:x1] = b[off:, x0:x1]
        return out
    if kind == "zoomblur":
        e = ease(p)
        a2 = cv2.warpAffine(a, cv2.getRotationMatrix2D((W / 2, H / 2), 0, 1 + 0.35 * e), (W, H),
                            borderMode=cv2.BORDER_REFLECT)
        b2 = cv2.warpAffine(b, cv2.getRotationMatrix2D((W / 2, H / 2), 0, 1 + 0.25 * (1 - e)), (W, H),
                            borderMode=cv2.BORDER_REFLECT)
        bl = 1 + 26 * math.sin(math.pi * p)
        a2 = cv2.GaussianBlur(a2, (0, 0), bl)
        if p < 0.97:
            b2 = cv2.GaussianBlur(b2, (0, 0), bl)
        return a2 * (1 - e) + b2 * e
    if kind == "diag":                         # a crimson band sweeps diagonally, right to left
        e = ease(p)
        yy, xx = np.ogrid[0:H, 0:W]
        u = ((W - xx) + yy * 0.35) / (W + H * 0.35)
        edge = e * 1.3 - 0.15
        mb = np.clip((edge - u) * 40, 0, 1).astype(np.float32)[..., None]
        band = np.exp(-((u - edge + 0.06) / 0.05) ** 2).astype(np.float32)[..., None]
        out = a * (1 - mb) + b * mb
        return out + (CRIM - out) * band * math.sin(math.pi * p)
    w = ease(p)
    return a * (1 - w) + b * w


def render_raw(t):
    for i, (fn, s, e) in enumerate(SC):
        if s <= t < e or i == len(SC) - 1:
            break
    if i + 1 < len(SC):
        hd, kind = TR_[i]
        if hd > 0 and t >= e - hd:
            return mix(kind, fn, SC[i + 1][0], t, (t - (e - hd)) / (2 * hd))
    if i > 0:
        hd, kind = TR_[i - 1]
        if hd > 0 and t < s + hd:
            return mix(kind, SC[i - 1][0], fn, t, (t - (s - hd)) / (2 * hd))
    return fn(t)


def render(t, fi=0):
    load11()
    cv = render_raw(t).astype(np.float32)
    for fn, i0, i1 in CAPS:
        kcap(cv, t, i0, i1, dark=fn is sc_pet)
    sa = ease(P(t, T_SELFIE - 0.1, T_SELFIE + 0.4)) * (1 - ease(P(t, T_DON - 0.4, T_DON)))
    stopwatch(cv, t, sa)
    cv *= f.G["VIG"] * 0.5 + 0.5
    gr = cv2.resize(f.G["GRAIN"][fi % 6], (W, H), interpolation=cv2.INTER_LINEAR)
    lum = cv.mean(axis=2, keepdims=True) / 255
    cv += gr[..., None] * (0.3 + 0.9 * lum * (1 - lum))
    return np.clip(cv, 0, 255).astype(np.uint8)


def _frame(i):
    return render(i / FPS, i).tobytes()


def encode(path):
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", str(VOICE), "-map", "0:v", "-map", "1:a", "-af", "apad",
           "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-profile:v", "high",
           "-level", "5.2", "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
           "-t", f"{DUR:.3f}", "-movflags", "+faststart", str(path)]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    with Pool(4, initializer=load11) as pool:
        for b0 in range(0, NFR, 12):
            for buf in pool.map(_frame, range(b0, min(NFR, b0 + 12))):
                pr.stdin.write(buf)
            if b0 % 120 == 0:
                print("frame", b0, "/", NFR, flush=True)
    pr.stdin.close()
    if pr.wait() != 0:
        raise SystemExit("ffmpeg failed")
    print("->", path, flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    OUT.mkdir(parents=True, exist_ok=True)
    if "--stills" in a:
        d = OUT / "stills"
        d.mkdir(exist_ok=True)
        for p_ in d.glob("*.jpg"):
            p_.unlink()
        for tt in [float(x) for x in a[a.index("--stills") + 1].split(",")]:
            Image.fromarray(render(tt, int(tt * FPS))).resize((540, 960), Image.LANCZOS).save(
                d / f"t{tt:05.2f}.jpg", quality=90)
        print("stills ->", d)
    else:
        encode(OUT / "Ruqayya_v11_creators_4K_2160x3840.mp4")

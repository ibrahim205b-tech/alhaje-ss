"""Ruqayya v10 - appeal to public figures, cut to the user's final 40-second voice-over.

Opening: all seven figures on one board (each in their own real photo), a 40-second countdown that
runs through the whole film and lands on 0:00 with the last word. Then Ruqayya's story on her own photos
(no photo repeats), the reveal of each figure as they are named, the appeal, and the close.
It is an appeal, not an endorsement: the figures are addressed, never quoted or shown as supporters.
Audio: the user's voice-over only. Usage: python3 build/film10.py [--stills t1,t2,...]"""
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
OUT = ROOT / "output" / "v10"
VOICE = ROOT / "assets" / "v10" / "voice" / "final_voice.mp3"
GOLD = cb.GOLD
f.ROSE = GOLD                       # v10 accent: warm gold
IVORY, MUTED, INK2 = f.IVORY, f.MUTED, f.INK2
P, ease, eout, lerp, clamp = f.P, f.ease, f.eout, f.lerp, f.clamp

WORDS = [(w["w"], w["s"], w["e"]) for w in json.load(open(ROOT / "assets" / "v10" / "work" / "words.json"))]
T_ZERO = WORDS[-1][2]               # the countdown reaches 0:00 on the last word
T_DON = 40.3                        # after a short hold on 0:00, the donation details (silent)
DUR = 45.0
NFR = int(round(DUR * FPS))
ACCENT = {"أربعين", "سرطان", "العظم.", "وتقدّم.", "مو", "جواب.", "قصتها.", "وياها…"}


def idx(word, after=0):
    return next(i for i, w in enumerate(WORDS) if w[0] == word and i >= after)


def ws(i0, i1):
    return [WORDS[i][0] for i in range(i0, i1 + 1)], [WORDS[i][1] for i in range(i0, i1 + 1)]


def tw(i):
    return WORDS[i][1]


# phrase index ranges
I_HAY = idx("هاي")
I_SANA = idx("سنة.")
I_TAWAJ = idx("تواجه")
I_ATHM = idx("العظم.")
I_TAALAJ = idx("تعالجت")
I_TAQ = idx("وتقدّم.")
I_ILAJ = idx("علاجها")
I_IRAQ = idx("بالعراق…")
I_MILF = idx("وملفها")
I_JAWAB = idx("جواب.")
I_WAHNA = idx("وهنا")
I_MAALI = idx("معالي")
I_SAWT = idx("صوتكم")
I_SAWTNA = idx("صوتنا.")
I_NATLUB = idx("نطلب")
I_QISSA = idx("قصتها.")
I_MUSH = idx("مشاركة")
I_ILAJHA = idx("علاجها.")
I_LA = idx("لا", I_ILAJHA)

# the seven, in the order they are named (start of each name in the voice)
NAMED = [idx("معالي"), idx("الإعلامي"), idx("توفي"), idx("اللاعب"), idx("يوسف", idx("حسين…")),
         idx("هدى"), idx("خالد")]
REV = [tw(i) - 0.12 for i in NAMED] + [tw(I_SAWT) - 0.05]

# ----------------------------------------------------------------------------- scene times
T_SELFIE = tw(I_HAY) - 0.25
T_HAND = tw(I_TAWAJ) - 0.15
T_DOC = tw(I_TAALAJ) - 0.12
T_FILE = tw(I_ILAJ) - 0.15
T_TURN = tw(I_WAHNA) - 0.12
T_CIRCLE = REV[-1]
T_WRIST = tw(I_MUSH) - 0.2

# ----------------------------------------------------------------------------- assets
C = {}


def load10():
    f.load()
    if C:
        return
    P_ = cb.PEOPLE
    C["board_tiles"] = [cb.tile(*P_[0][:2], 780, 975)]
    cw = (W - 2 * 110 - 2 * 40) // 3
    ch = int(cw * 1.12)
    C["board_tiles"] += [cb.tile(s, b, cw, ch) for s, b, _, _ in P_[1:]]
    C["cw"], C["ch"] = cw, ch
    C["card"] = [cb.tile(s, b, 1240, 1550) for s, b, _, _ in P_]
    # blurred, darkened backdrops from the same photo
    C["bg"] = []
    for s, b, _, _ in P_:
        t = cb.tile(s, b, 540, 960)
        t = cv2.resize(t, (W, H), interpolation=cv2.INTER_CUBIC)
        t = cv2.GaussianBlur(t, (0, 0), 60)
        C["bg"].append(t * 0.30 + f.G["INKBG"] * 0.70)
    C["avatar"] = [cb.tile(s, b, 400, 400) for s, b, _, _ in P_]
    C["board_still"] = board(10.0)
    C["board_soft"] = cv2.GaussianBlur(C["board_still"], (0, 0), 28) * 0.38 + f.G["INKBG"] * 0.25


def put(cv, img, x0, y0, alpha=1.0, r=36, stroke=None, sa=0.0, sth=5):
    th, tw_ = img.shape[:2]
    x0, y0 = int(round(x0)), int(round(y0))
    Xa, Ya, Xb, Yb = max(0, x0), max(0, y0), min(W, x0 + tw_), min(H, y0 + th)
    if Xb <= Xa or Yb <= Ya or alpha <= 0:
        return
    m = f.rrect_mask(tw_, th, 0, 0, tw_, th, r)[Ya - y0:Yb - y0, Xa - x0:Xb - x0, None] * alpha
    cv[Ya:Yb, Xa:Xb] += (img[Ya - y0:Yb - y0, Xa - x0:Xb - x0] - cv[Ya:Yb, Xa:Xb]) * m
    if stroke is not None and sa > 0:
        f.rrect_stroke(cv, x0, y0, x0 + tw_, y0 + th, r, stroke, sa * alpha, th=sth)


# ----------------------------------------------------------------------------- countdown
def remaining(t):
    return max(0.0, 40.0 * (1 - t / T_ZERO))


def timer(cv, t, cx=300, cy=300, r=150, size=104, alpha=1.0):
    rem = remaining(t)
    sec = int(math.ceil(rem - 1e-6))
    f.ring(cv, cx, cy, r, IVORY, 0.25 * alpha, th=max(4, r / 25))
    frac = rem / 40.0
    if frac > 0.002:
        cb.arc(cv, cx, cy, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * frac, GOLD, alpha, max(10, r / 11))
    # tick: the digits breathe on each new second
    ph = (rem - math.floor(rem)) if rem > 0 else 0
    pop = 1 + 0.06 * (ph ** 6) if sec <= 5 else 1.0
    s = int(size * pop)
    f.ltr_text(cv, f"0:{sec:02d}", "S", s, cx, cy - s * 0.60, IVORY if sec > 5 else GOLD, alpha)


# ----------------------------------------------------------------------------- the board
def board(t):
    """opening board; t drives the staggered build"""
    cv = f.G["INKBG"].copy()
    R = W - 120
    k = eout(P(t, 0.0, 0.5), 3)
    f.hline(cv, R - 100 * k, R, 262, GOLD, k, th=6)
    f.static_text(cv, "رسالة من كربلاء", "M", 76, R - 140, 220, GOLD, k, align="right", sh=0)
    k = eout(P(t, 0.08, 0.6), 3)
    f.static_text(cv, "إلى أصوات تگدر", "S", 100, R, 320, IVORY, k, align="right", sh=0, rise=(1 - k) * 40)
    f.static_text(cv, "توصل قصة رقية", "S", 100, R, 450, IVORY, k, align="right", sh=0, rise=(1 - k) * 40)
    tw_, th_ = 780, 975
    x0, y0 = (W - tw_) // 2, 650
    k = eout(P(t, 0.0, 0.7), 4)
    put(cv, C["board_tiles"][0], x0, y0 + (1 - k) * 90, k, stroke=GOLD, sa=0.9)
    f.static_text(cv, cb.PEOPLE[0][3], "M", 64, W / 2, y0 + th_ + 40, GOLD, k, sh=0)
    f.static_text(cv, cb.PEOPLE[0][2], "B", 104, W / 2, y0 + th_ + 130, IVORY, k, sh=0)
    m, gp, cw, ch = 110, 40, C["cw"], C["ch"]
    top = y0 + th_ + 330
    for i, (src, box, name, role) in enumerate(cb.PEOPLE[1:]):
        row, col = divmod(i, 3)
        x = W - m - (col + 1) * cw - col * gp
        y = top + row * (ch + 200)
        s = 0.25 + i * 0.11
        k = eout(P(t, s, s + 0.6), 4)
        put(cv, C["board_tiles"][i + 1], x, y + (1 - k) * 90, k, r=30, stroke=IVORY, sa=0.28)
        f.static_text(cv, name, "S", 70, x + cw / 2, y + ch + 30, IVORY, k, sh=0)
        if role:
            f.static_text(cv, role, "M", 48, x + cw / 2, y + ch + 120, GOLD, k, sh=0)
    return cv


# ----------------------------------------------------------------------------- captions
CAP_RIGHT, CAP_TOP = W - 150, 3060


def caption(cv, t, i0, i1, y_top=CAP_TOP, size=108):
    words, times = ws(i0, i1)
    a, b = times[0], WORDS[i1][2]
    if t < a - 0.1 or t > b + 0.6:
        return
    al = P(t, a - 0.1, a + 0.15) * (1 - ease(P(t, b + 0.25, b + 0.55)))
    nl = len(f.layout(words, "M", size, 1700))
    f.dark_patch(cv, CAP_RIGHT - 1760, y_top - 20, CAP_RIGHT + 20, y_top + nl * int(size * 1.42) + 10,
                 0.62 * al, soft=110)
    cols = [GOLD if w in ACCENT else IVORY for w in words]
    h = f.text_block(cv, words, times, t, "M", size, CAP_RIGHT - 46, y_top, maxw=1700, cols=cols,
                     t_out=b + 0.25, sh=0.55)
    g = eout(P(t, a - 0.1, a + 0.35), 3)
    f.vline(cv, CAP_RIGHT, y_top - 8, y_top - 8 + (h - 30) * g, GOLD, al * 0.95, th=8)


# ----------------------------------------------------------------------------- scenes
def sc_board(t):
    cv = board(t)
    # "أربعين": the countdown flashes once
    ta = tw(idx("أربعين"))
    fl = math.exp(-((t - ta - 0.15) / 0.22) ** 2)
    if fl > 0.02:
        f.disc(cv, 300, 300, 150 + 40 * fl, GOLD, 0.18 * fl)
    return cv


def sc_selfie(t):
    p = P(t, T_SELFIE, T_HAND + 0.3)
    x, y = f.drift(t, 2)
    cv = f.cam(f.G["selfie"], 0.56 + x, lerp(0.55, 0.52, p) + y, lerp(1.50, 1.62, ease(p)))
    f.eyebrow(cv, t, "كربلاء · العراق", tw(idx("كربلاء،")) - 0.1, T_HAND + 0.2, y=560)
    return cv


def sc_hand(t):
    p = P(t, T_HAND - 0.3, T_DOC + 0.3)
    x, y = f.drift(t, 1)
    return f.cam(f.G["hand"], 0.47 + x, 0.42 + y, lerp(1.18, 1.08, eout(p, 2)))


def sc_doctors(t):
    p = P(t, T_DOC - 0.3, T_FILE + 0.3)
    x, y = f.drift(t, 4)
    return f.cam(f.G["doctors"], lerp(0.44, 0.56, ease(p)) + x, 0.50 + y, lerp(1.12, 1.04, eout(p, 2)))


def sc_file(t):
    cv = f.G["INKBG"].copy()
    # line 1: treatment is not available in Iraq
    words, times = ws(I_ILAJ, I_IRAQ)
    out = ease(P(t, tw(I_MILF) - 0.2, tw(I_MILF) + 0.25))
    f.text_block(cv, words, times, t, "B", 150, W / 2, 760 - out * 260, align="center",
                 cols=[GOLD if w in ACCENT else IVORY for w in words], sh=0, t_out=tw(I_MILF) - 0.1, fade_out=0.3)
    # the file panel
    tf = tw(I_MILF)
    k = ease(P(t, tf - 0.25, tf + 0.5))
    if k <= 0:
        return cv
    x0, y0, x1, y1 = 200, 950, W - 200, 2300
    f.rrect_stroke(cv, x0, y0, x1, y1, 46, IVORY, 0.42, th=4, progress=k)
    m = f.rrect_mask(W, H, x0, y0, x1, y1, 46)
    cv += (INK2 * 1.25 - cv) * (m * 0.55 * k)[..., None]
    k1 = eout(P(t, tf, tf + 0.5))
    f.static_text(cv, "ملفها الطبي", "M", 60, x1 - 110, y0 + 110, MUTED, k1, align="right", sh=0)
    tv = tw(idx("بوزارة"))
    k2 = eout(P(t, tv - 0.1, tv + 0.4))
    f.static_text(cv, "وزارة الصحة", "S", 118, x1 - 110, y0 + 210, IVORY, k2, align="right", sh=0, rise=(1 - k2) * 30)
    f.hline(cv, x0 + 110, x1 - 110, y0 + 470, IVORY, 0.18 * k1, th=3)
    c0 = tw(idx("أكثر"))
    kk = eout(P(t, c0 - 0.2, c0 + 0.3))
    if kk > 0:
        f.static_text(cv, "أكثر من", "M", 70, x1 - 110, y0 + 560, MUTED, kk, align="right", sh=0)
        n = max(1, min(4, int(clamp((t - c0) / 0.9) * 4) + 1))
        a, pad, adv, asc = f.glyph(str(n), "L", 400)
        f.blit(cv, a, int(x1 - 110 - adv - pad), int(y0 + 610 - pad), IVORY, kk)
        f.static_text(cv, "أشهر", "S", 120, x1 - 110 - adv - 60, y0 + 820, GOLD, kk, align="right", sh=0)
        segw = (x1 - x0 - 220 - 3 * 30) / 4
        for i in range(4):
            sx1 = x1 - 110 - i * (segw + 30)
            fill = clamp((t - (c0 + i * 0.22)) / 0.25)
            f.hline(cv, sx1 - segw, sx1, y0 + 1110, IVORY, 0.16, th=14)
            f.hline(cv, sx1 - segw * eout(fill), sx1, y0 + 1110, GOLD, 0.95 * (fill > 0), th=14)
    tb = tw(idx("بدون"))
    k3 = eout(P(t, tb - 0.1, tb + 0.45))
    if k3 > 0:
        f.static_text(cv, "الجواب", "M", 60, W - 310, y1 + 140, MUTED, k3, align="right", sh=0)
        f.static_text(cv, "بدون جواب", "S", 124, W - 310, y1 + 240, GOLD, k3, align="right", sh=0, rise=(1 - k3) * 30)
    return cv


def sc_turn(t):
    """'وهنا يجي دوركم…' - the board returns, softened, under the line"""
    cv = C["board_soft"].copy()
    words, times = ws(I_WAHNA, I_WAHNA + 2)
    f.text_block(cv, words, times, t, "B", 190, W / 2, 1650, align="center",
                 cols=[IVORY, IVORY, GOLD], sh=0.4)
    g = eout(P(t, times[2], times[2] + 0.6), 3)
    f.hline(cv, W / 2 - 300 * g, W / 2 + 300 * g, 2040, GOLD, 0.8, th=5)
    return cv


def sc_person(n):
    def fn(t):
        cv = C["bg"][n].copy()
        s = REV[n]
        p = P(t, s, REV[n + 1])
        tw_, th_ = 1240, 1550
        z = lerp(1.0, 1.035, p)
        img = C["card"][n]
        if abs(z - 1) > 1e-3:
            M = cv2.getRotationMatrix2D((tw_ / 2, th_ / 2), 0, z)
            img = cv2.warpAffine(img, M, (tw_, th_), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        x0, y0 = (W - tw_) // 2, 760
        # eyebrow: an appeal, addressed to them
        f.hline(cv, W / 2 - 70, W / 2 + 70, 520, GOLD, 0.9, th=5)
        f.static_text(cv, "نناشد", "M", 72, W / 2, 560, GOLD, 1.0, sh=0)
        put(cv, img, x0, y0, 1.0, r=44, stroke=GOLD if n == 0 else IVORY, sa=0.9 if n == 0 else 0.35, sth=6)
        _, _, name, role = cb.PEOPLE[n]
        k = eout(P(t, s + 0.05, s + 0.45), 4)
        if n == 0:
            f.static_text(cv, role, "M", 80, W / 2, y0 + th_ + 70, GOLD, k, sh=0, rise=(1 - k) * 30)
            f.static_text(cv, name, "B", 140, W / 2, y0 + th_ + 190, IVORY, k, sh=0, rise=(1 - k) * 40)
        else:
            f.static_text(cv, name, "B", 140, W / 2, y0 + th_ + 90, IVORY, k, sh=0, rise=(1 - k) * 40)
            if role:
                f.static_text(cv, role, "M", 80, W / 2, y0 + th_ + 290, GOLD, k, sh=0, rise=(1 - k) * 30)
        # progress dots: which of the seven
        for i in range(7):
            x = W / 2 + (3 - i) * 70
            f.disc(cv, x, 3330, 14 if i == n else 9, GOLD if i == n else IVORY, 1.0 if i <= n else 0.3)
        return cv
    return fn


def sc_circle(t):
    """the seven around her name; the appeal"""
    cv = f.G["INKBG"].copy()
    cx, cy, R = W / 2, 1450, 760
    k0 = eout(P(t, T_CIRCLE - 0.1, T_CIRCLE + 0.6))
    f.dashed_circle(cv, cx, cy, R, IVORY, 0.35, progress=k0)
    kk = eout(P(t, T_CIRCLE, T_CIRCLE + 0.6), 4)
    a, pad, adv, asc = f.glyph("رقية", "B", 300)
    f.blit(cv, a, int(cx - adv / 2 - pad), int(cy - 200 - pad + (1 - kk) * 60), GOLD, kk)
    f.static_text(cv, "بنت كربلاء · 21 سنة", "M", 72, cx, cy + 150, IVORY, kk * 0.85, sh=0)
    for i in range(7):
        ang = -math.pi / 2 + 2 * math.pi * i / 7
        s = T_CIRCLE + 0.1 + i * 0.09
        k = eout(P(t, s, s + 0.5), 4)
        if k <= 0:
            continue
        rr = 200
        x, y = cx + R * math.cos(ang), cy + R * math.sin(ang)
        x = lerp(cx, x, k)
        y = lerp(cy, y, k)
        put(cv, C["avatar"][i], x - rr, y - rr, k, r=rr, stroke=GOLD if i == 0 else IVORY,
            sa=0.9 if i == 0 else 0.5, sth=6)
        # a thin line from each to her
        if k > 0.9:
            for q in np.linspace(0.32, 0.72, 14):
                f.disc(cv, lerp(x, cx, q), lerp(y, cy, q), 3.5, IVORY, 0.35)
    return cv


def sc_wrist(t):
    p = P(t, T_WRIST - 0.3, DUR)
    x, y = f.drift(t, 5)
    cv = f.cam(f.G["wrist"], 0.40 + x, lerp(0.50, 0.45, ease(p)) + y, lerp(1.05, 1.18, ease(p)))
    # final words, large, after the caption
    tl = tw(I_LA)
    k = P(t, tl - 0.4, tl)
    g = np.linspace(0, 1, H, dtype=np.float32)
    cv *= (1 - 0.55 * k * np.clip(1 - np.abs(g - 0.62) / 0.22, 0, 1) ** 1.2)[:, None, None]
    words, times = ws(I_LA, I_LA + 2)
    words = [w.rstrip(".") for w in words]
    f.text_block(cv, words, times, t, "B", 190, W / 2, 2180, align="center", cols=[IVORY, IVORY, GOLD], sh=0.7)
    return cv


def sc_donate(t):
    """the donation details exactly as in the v9 film (kept in the private v9 script, not in this file)"""
    return f.sc_donate((t - T_DON) * 1.6 + f.VO_END)   # quicker build-in: all on screen by ~41.6 s


SC = [(sc_board, 0.0, T_SELFIE), (sc_selfie, T_SELFIE, T_HAND), (sc_hand, T_HAND, T_DOC),
      (sc_doctors, T_DOC, T_FILE), (sc_file, T_FILE, T_TURN), (sc_turn, T_TURN, REV[0])]
SC += [(sc_person(n), REV[n], REV[n + 1]) for n in range(7)]
SC += [(sc_circle, T_CIRCLE, T_WRIST), (sc_wrist, T_WRIST, T_DON), (sc_donate, T_DON, DUR)]
TR_ = [(0.30, "zoomthrough"), (0.22, "push"), (0.28, "focus"), (0.30, "toink"), (0.30, "dissolve"),
       (0.30, "dissolve")] + [(0.16, "slide")] * 6 + [(0.30, "dissolve"), (0.40, "dissolve"), (0.30, "dissolve")]
PHOTO = (sc_selfie, sc_hand, sc_doctors, sc_wrist)
CAPS = [(I_HAY, I_SANA), (I_TAWAJ, I_ATHM), (I_TAALAJ, I_TAQ), (I_SAWT, I_SAWTNA), (I_NATLUB, I_QISSA),
        (I_MUSH, I_ILAJHA)]


def mix(kind, A, B, t, p):
    if kind == "slide":                       # RTL: the next figure slides in from the left
        a, b = A(t), B(t)
        e = ease(p)
        off = int(e * W)
        out = np.empty_like(a)
        out[:, off:] = a[:, :W - off]
        out[:, :off] = b[:, W - off:]
        return cv2.blur(out, (int(3 + 60 * math.sin(math.pi * p)), 1))
    return f.mix(kind, A, B, t, p)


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
    load10()
    cv = render_raw(t).astype(np.float32)
    if any(s <= t < e and fn in PHOTO for fn, s, e in SC):
        cv *= f.G["SCRIM"]
    for i0, i1 in CAPS:
        caption(cv, t, i0, i1)
    # the countdown: corner badge, grows to centre-top for the last five seconds
    g = ease(P(t, T_WRIST - 0.1, T_WRIST + 0.5))
    if g > 0 and t < T_DON + 0.2:
        f.dark_patch(cv, W / 2 - 300, 640 - 300, W / 2 + 300, 640 + 300, 0.5 * g, soft=120)
    cx, cy, r = lerp(300, W / 2, g), lerp(300, 640, g), lerp(150, 270, g)
    ta = 1 - ease(P(t, T_DON - 0.3, T_DON + 0.2))
    if ta > 0:
        timer(cv, t, cx, cy, r, size=int(lerp(104, 190, g)), alpha=ta)
    cv *= f.G["VIG"]
    gr = cv2.resize(f.G["GRAIN"][fi % 6], (W, H), interpolation=cv2.INTER_LINEAR)
    lum = cv.mean(axis=2, keepdims=True) / 255
    cv += gr[..., None] * (0.35 + 1.1 * lum * (1 - lum))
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
    with Pool(4, initializer=load10) as pool:
        for b0 in range(0, NFR, 12):
            for buf in pool.map(_frame, range(b0, min(NFR, b0 + 12))):
                pr.stdin.write(buf)
            if b0 % 120 == 0:
                print("frame", b0, "/", NFR, flush=True)
    pr.stdin.close()
    if pr.wait() != 0:
        raise SystemExit("ffmpeg failed")
    print("->", path)


if __name__ == "__main__":
    a = sys.argv[1:]
    OUT.mkdir(parents=True, exist_ok=True)
    if "--stills" in a:
        d = OUT / "stills"
        d.mkdir(exist_ok=True)
        for tt in [float(x) for x in a[a.index("--stills") + 1].split(",")]:
            Image.fromarray(render(tt, int(tt * FPS))).resize((540, 960), Image.LANCZOS).save(
                d / f"t{tt:05.2f}.jpg", quality=90)
        print("stills ->", d)
    else:
        encode(OUT / "Ruqayya_v10_appeal_4K_2160x3840.mp4")

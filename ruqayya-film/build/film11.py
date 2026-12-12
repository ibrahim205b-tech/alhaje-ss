"""Ruqayya v11 - appeal to five content creators, cut to the 40-second voice-over (45 s with donation details).

A new edit, different from v10: a story-style progress bar runs the 40 seconds across the top; the five
creators are introduced as a line-up, then named one by one on a sliding carousel; a light editorial panel
carries the Ministry file; their reach is drawn as rings spreading from their avatars; the close frames her
last photo as a story. Her own photos only, each used once. Faces and documents are never altered.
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

W, H, FPS = f.W, f.H, 30
ROOT = f.ROOT
A11 = ROOT / "assets" / "v11"
OUT = ROOT / "output" / "v11"
VOICE = A11 / "voice" / "final_voice.wav"
EMBER = np.array((244, 146, 86), np.float32)
f.ROSE = EMBER                       # v11 accent: warm ember
IVORY, MUTED, INK2 = f.IVORY, f.MUTED, f.INK2
PAPER = np.array((244, 239, 230), np.float32)
INKT = np.array((24, 28, 40), np.float32)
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
I_ALAYH = idx("عليه.")
I_WAHNA = idx("وهنا")
I_INTU = idx("انتو")
I_NWSL = idx("نوصلهم.")
I_KUL = idx("كل")
I_QISSA = idx("قصتها.")
I_STORY = idx("ستوري")
I_ILAJHA = idx("علاجها.")
I_LA = idx("لا", I_ILAJHA)
NAMED = [idx("جنيد"), idx("غيم"), idx("حسين"), idx("جعفر"), idx("أحمد")]

T_SECS = tw(I_NATLUB) - 0.12
T_SELFIE = tw(I_HAY) - 0.25
T_HAND = tw(I_ADHA) - 0.15
T_CARD = tw(I_SAWWAT) - 0.15
T_DOC = tw(I_BAS) - 0.12
T_FILE = tw(I_ILAJ) - 0.22
T_TURN = tw(I_WAHNA) - 0.12
T_CAR = tw(NAMED[0]) - 0.18
T_REACH = tw(I_INTU) - 0.10
T_STORYSC = tw(I_STORY) - 0.18
REV = [tw(i) - 0.10 for i in NAMED]

# ----------------------------------------------------------------------------- assets
C = {}


def circle_mask(d, feather=2.0):
    yy, xx = np.mgrid[0:d, 0:d].astype(np.float32)
    r = np.sqrt((xx - d / 2 + 0.5) ** 2 + (yy - d / 2 + 0.5) ** 2)
    return np.clip((d / 2 - r) / feather, 0, 1)


def load11():
    f.load()
    if C:
        return
    av = []
    for fn in CROPS:
        im = cv2.cvtColor(cv2.imread(str(A11 / "people" / fn)), cv2.COLOR_BGR2RGB)
        h, w = im.shape[:2]
        # the profile circle sits centred in the crop; keep just inside its edge
        r = int(min(h, w) * 0.485)
        cx, cy = w // 2, h // 2
        im = im[cy - r:cy + r, cx - r:cx + r]
        big = cv2.resize(im, (1200, 1200), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
        bl = cv2.GaussianBlur(big, (0, 0), 2.0)
        big = np.clip(big * 1.3 - bl * 0.3, 0, 255)
        av.append(big)
    C["av"] = av
    C["avbg"] = []
    for im in av:
        b = cv2.resize(im, (W, W), interpolation=cv2.INTER_LINEAR)
        b = cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR)
        b = cv2.GaussianBlur(b, (0, 0), 70)
        C["avbg"].append(b * 0.26 + f.G["INKBG"] * 0.74)
    C["cache"] = {}


def avatar(cv, i, cx, cy, r, alpha=1.0, ring=None, ring_a=0.0, ring_th=8):
    """the creator's own profile picture in a circle"""
    if alpha <= 0 or r < 4:
        return
    d = int(round(2 * r))
    key = (i, d)
    if key not in C["cache"]:
        if len(C["cache"]) > 160:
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


def soft_shadow_disc(cv, cx, cy, r, alpha):
    f.disc(cv, cx, cy + r * 0.08, r * 1.08, np.zeros(3, np.float32), 0.45 * alpha, soft=r * 0.25)


def handle(cv, text, cx, y, size, col, alpha):
    f.ltr_text(cv, text, "M", size, cx, y, col, alpha)


# ----------------------------------------------------------------------------- the 40-second bar
def remaining(t):
    return max(0.0, 40.0 * (1 - t / T_ZERO))


def story_bar(cv, t, alpha):
    """a story-style progress bar across the top: forty seconds draining as she speaks"""
    if alpha <= 0:
        return
    x0, x1, y = 120, W - 120, 150
    f.hline(cv, x0, x1, y, IVORY, 0.22 * alpha, th=12)
    frac = remaining(t) / 40.0
    # RTL: the bar empties from the left toward the right
    f.hline(cv, x1 - (x1 - x0) * frac, x1, y, EMBER, 0.95 * alpha, th=12)
    sec = int(math.ceil(remaining(t) - 1e-6))
    f.ltr_text(cv, f"0:{sec:02d}", "S", 72, x0 + 90, y + 50, IVORY, alpha)
    f.static_text(cv, "ثانية تكفي", "M", 52, x1, y + 62, MUTED, alpha, align="right", sh=0)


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
    cols = [EMBER if w in ACCENT else IVORY for w in words]
    h = f.text_block(cv, words, times, t, "M", size, CAP_RIGHT - 46, y_top, maxw=1700, cols=cols,
                     t_out=b + 0.25, sh=0.55)
    g = eout(P(t, a - 0.1, a + 0.35), 3)
    f.vline(cv, CAP_RIGHT, y_top - 8, y_top - 8 + (h - 30) * g, EMBER, al * 0.95, th=8)


# ----------------------------------------------------------------------------- scenes
LINEUP = [(W / 2, 1420, 300)] + [(W / 2 + dx, 2150, 250) for dx in (510, -510)] + \
         [(W / 2 + dx, 2880, 250) for dx in (510, -510)]


def sc_hook(t):
    """'شوفوا هالوجوه زين… خمس أشخاص،' - the line-up of the five, each in their own photo"""
    cv = f.G["INKBG"].copy()
    words, times = ws(0, 2)
    f.text_block(cv, words, times, t, "B", 150, W / 2, 380, align="center", cols=[IVORY, IVORY, EMBER], sh=0)
    tk = tw(idx("خمس"))
    k5 = eout(P(t, tk - 0.1, tk + 0.4), 4)
    if k5 > 0:
        f.static_text(cv, "خمس أشخاص · صوت واحد لرقية", "M", 70, W / 2, 650, MUTED, k5, sh=0, rise=(1 - k5) * 20)
    for i, (cx, cy, r) in enumerate(LINEUP):
        s = 0.15 + i * 0.16
        k = eout(P(t, s, s + 0.55), 4)
        if k <= 0:
            continue
        rr = r * lerp(0.6, 1.0, k)
        soft_shadow_disc(cv, cx, cy + (1 - k) * 80, rr, k)
        avatar(cv, i, cx, cy + (1 - k) * 80, rr, k, ring=EMBER if i == 0 else IVORY, ring_a=0.9 if i == 0 else 0.35)
        f.static_text(cv, PEOPLE[i]["name"], "S", 64, cx, cy + r + 40, IVORY, k, sh=0)
        handle(cv, PEOPLE[i]["handle"], cx, cy + r + 140, 46, EMBER, k * 0.9)
    return cv


def sc_secs(t):
    """'نطلب منكم أربعين ثانية بس… يمكن تفرق بحياة بنية.' - the big forty, then it becomes the bar"""
    cv = f.G["INKBG"].copy()
    cx, cy, R = W / 2, 1500, 620
    ta = tw(I_ARB)
    k = eout(P(t, T_SECS - 0.05, T_SECS + 0.5), 3)
    f.ring(cv, cx, cy, R, IVORY, 0.18 * k, th=14)
    fill = eout(P(t, ta - 0.15, ta + 0.6), 3)
    if fill > 0:
        f.disc(cv, cx, cy, R * 0.98, EMBER, 0.07 * fill)
        import celebs10 as cb  # arc helper only
        cb.arc(cv, cx, cy, R, -math.pi / 2, -math.pi / 2 + 2 * math.pi * fill, EMBER, 1.0, 26)
    kn = eout(P(t, ta - 0.1, ta + 0.35), 4)
    if kn > 0:
        a, pad, adv, asc = f.glyph("40", "B", 560)
        f.blit(cv, a, int(cx - adv / 2 - pad), int(cy - 420 - pad + (1 - kn) * 60), IVORY, kn)
        f.static_text(cv, "ثانية", "S", 130, cx, cy + 170, EMBER, kn, sh=0)
    words, times = ws(I_NATLUB, I_NATLUB + 1)
    f.text_block(cv, words, times, t, "M", 100, W / 2, 560, align="center", sh=0, t_out=tw(I_YMKN) - 0.3)
    words, times = ws(I_YMKN, I_BNAYA)
    f.text_block(cv, words, times, t, "B", 128, W / 2, 2380, align="center",
                 cols=[IVORY, IVORY, IVORY, EMBER], sh=0)
    # the five, small, still watching
    for i in range(N):
        x = W / 2 + (2 - i) * 300
        avatar(cv, i, x, 3150, 110, k * 0.95, ring=IVORY, ring_a=0.35, ring_th=5)
    return cv


def sc_selfie(t):
    p = P(t, T_SELFIE, T_HAND + 0.3)
    x, y = f.drift(t, 2)
    cv = f.cam(f.G["selfie"], 0.56 + x, lerp(0.54, 0.50, p) + y, lerp(1.30, 1.42, ease(p)))
    # age block, top-right, on her own photo
    tA = tw(idx("واحد"))
    k = f.expo_out(P(t, tA - 0.1, tA + 0.5))
    out = ease(P(t, T_HAND - 0.3, T_HAND))
    if k > 0:
        f.dark_patch(cv, 1080, 340, W - 120, 1020, 0.5 * k * (1 - out))
        a, pad, adv, asc = f.glyph("21", "L", 520)
        x0, y0 = int(W - 170 - adv - pad), int(370 - pad + (1 - k) * 80)
        f.blit(cv, a, x0, y0, IVORY, k * (1 - out), clip=(330, 1020))
        f.static_text(cv, "سنة", "M", 100, W - 170 - adv - 40, 770, EMBER, k * (1 - out), align="right")
    f.eyebrow(cv, t, "كربلاء · العراق", tw(idx("كربلاء،")) - 0.1, T_HAND + 0.2, y=1120)
    return cv


def sc_hand(t):
    p = P(t, T_HAND - 0.3, T_CARD + 0.3)
    x, y = f.drift(t, 1)
    return f.cam(f.G["hand"], 0.47 + x, 0.42 + y, lerp(1.20, 1.10, eout(p, 2)))


def sc_card(t):
    """her chemotherapy record: a slow pan across the sheet, shown as it is"""
    p = ease(P(t, T_CARD - 0.3, T_DOC + 0.3))
    x, y = f.drift(t, 3, 0.6)
    cv = f.cam(f.G["card"], lerp(0.36, 0.60, p) + x, lerp(0.60, 0.40, p) + y, lerp(1.12, 1.24, p),
               rot=lerp(-0.5, 0.4, p))
    f.eyebrow(cv, t, "سجل العلاج الكيمياوي", T_CARD + 0.1, T_DOC + 0.2, y=360)
    return cv


def sc_doctors(t):
    p = P(t, T_DOC - 0.3, T_FILE + 0.3)
    x, y = f.drift(t, 4)
    return f.cam(f.G["doctors"], lerp(0.56, 0.44, ease(p)) + x, 0.50 + y, lerp(1.06, 1.14, eout(p, 2)))


def sc_file(t):
    """a light editorial page: treatment not in Iraq, the file at the Ministry, no answer"""
    cv = np.empty((H, W, 3), np.float32)
    g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    cv[:] = PAPER * (1 - 0.06 * g)
    words, times = ws(I_ILAJ, I_IRAQ)
    f.text_block(cv, words, times, t, "B", 138, W - 170, 470, align="right", maxw=1880,
                 cols=[INKT, EMBER, INKT], sh=0)
    tf = tw(I_MILF)
    k = eout(P(t, tf - 0.2, tf + 0.5), 4)
    f.hline(cv, W - 170 - 1820 * eout(P(t, tf - 0.25, tf + 0.6), 3), W - 170, 780, INKT, 0.85, th=6)
    if k > 0:
        f.static_text(cv, "ملفها الطبي", "M", 64, W - 170, 860, INKT * 0.6 + PAPER * 0.4, k, align="right", sh=0)
        tv = tw(idx("بوزارة"))
        k2 = eout(P(t, tv - 0.1, tv + 0.45), 4)
        f.static_text(cv, "بوزارة الصحة", "S", 140, W - 170, 960, INKT, k2, align="right", sh=0, rise=(1 - k2) * 30)
    c0 = tw(idx("أكثر"))
    kk = eout(P(t, c0 - 0.2, c0 + 0.35), 4)
    if kk > 0:
        f.static_text(cv, "صارله أكثر من", "M", 76, W - 170, 1330, INKT * 0.7 + PAPER * 0.3, kk, align="right", sh=0)
        n = max(1, min(4, int(clamp((t - c0) / 0.85) * 4) + 1))
        a, pad, adv, asc = f.glyph(str(n), "B", 620)
        f.blit(cv, a, int(W - 170 - adv - pad), int(1420 - pad), INKT, kk)
        f.static_text(cv, "أشهر", "S", 150, W - 170 - adv - 70, 1780, EMBER, kk, align="right", sh=0)
        # four month blocks, filling
        bw, gap, y0 = 380, 40, 2260
        for i in range(4):
            xr = W - 170 - i * (bw + gap)
            fl = clamp((t - (c0 + i * 0.22)) / 0.3)
            m = f.rrect_mask(W, H, xr - bw, y0, xr, y0 + 170, 26)
            cv += ((INKT * 0.10 + PAPER * 0.90) - cv) * (m * kk)[..., None]
            if fl > 0:
                m2 = f.rrect_mask(W, H, xr - bw * eout(fl), y0, xr, y0 + 170, 26)
                cv += (INKT - cv) * (m2 * kk)[..., None]
    tn = tw(I_MUHAD)
    k3 = f.expo_out(P(t, tn - 0.08, tn + 0.35))
    if k3 > 0:
        # the stamp: no reply
        s = lerp(1.25, 1.0, k3)
        cx, cy = W / 2 + 140, 2930
        bw2, bh2 = 1300 * s, 330 * s
        f.rrect_stroke(cv, cx - bw2 / 2, cy - bh2 / 2, cx + bw2 / 2, cy + bh2 / 2, 30, EMBER, k3, th=14)
        f.static_text(cv, "ومحد رد عليه", "B", int(150 * s), cx, cy - 115 * s, EMBER, k3, sh=0)
    return cv


def sc_turn(t):
    """'وهنا يجي دوركم…' - the five rush in on a dark ground"""
    cv = f.G["INKBG"].copy()
    words, times = ws(I_WAHNA, I_WAHNA + 2)
    f.text_block(cv, words, times, t, "B", 200, W / 2, 1150, align="center", cols=[IVORY, IVORY, EMBER], sh=0)
    td = times[2]
    g = eout(P(t, td, td + 0.5), 3)
    f.hline(cv, W / 2 - 320 * g, W / 2 + 320 * g, 1560, EMBER, 0.9, th=6)
    for i in range(N):
        s = T_TURN + 0.1 + i * 0.07
        k = eout(P(t, s, s + 0.45), 4)
        x = W / 2 + (2 - i) * 360
        avatar(cv, i, x + (1 - k) * (-600), 2150, 160, k, ring=IVORY, ring_a=0.4, ring_th=6)
    return cv


def car_pos(t):
    """continuous carousel index: steps to each creator as they are named"""
    a = 0.0
    for n in range(1, N):
        a += ease(P(t, REV[n] - 0.18, REV[n] + 0.22))
    return a


def sc_carousel(t):
    """the five named one by one: the named one comes to the centre, large, with name and handle"""
    a = car_pos(t)
    i0 = int(math.floor(a))
    fr = a - i0
    cv = C["avbg"][min(i0, N - 1)].copy()
    if fr > 0 and i0 + 1 < N:
        cv = cv * (1 - fr) + C["avbg"][i0 + 1] * fr
    f.hline(cv, W / 2 - 70, W / 2 + 70, 470, EMBER, 0.9, th=5)
    f.static_text(cv, "نناشد", "M", 76, W / 2, 510, EMBER, 1.0, sh=0)
    cy = 1500
    order = sorted(range(N), key=lambda i: -abs(i - a))
    for i in order:
        d = i - a                                   # >0: waiting on the left (RTL: next comes from the left)
        ad = abs(d)
        if ad > 2.2:
            continue
        x = W / 2 - d * 980
        r = lerp(560, 230, clamp(ad))
        al = clamp(1.6 - ad * 0.7)
        if ad < 0.5:
            soft_shadow_disc(cv, x, cy, r, al)
        avatar(cv, i, x, cy, r, al, ring=EMBER, ring_a=clamp(1 - ad * 2) * 0.95, ring_th=12)
    # name + handle of the nearest
    j = int(round(a))
    k = 1 - clamp(abs(a - j) * 3)
    s = REV[j]
    kin = eout(P(t, s - 0.05, s + 0.35), 4)
    al = min(k, kin) if j > 0 else min(1.0, kin)
    f.static_text(cv, PEOPLE[j]["name"], "B", 150, W / 2, 2200, IVORY, al, sh=0, rise=(1 - kin) * 40)
    handle(cv, PEOPLE[j]["handle"], W / 2, 2460, 84, EMBER, al)
    # step dots
    for i in range(N):
        x = W / 2 + (2 - i) * 80
        f.disc(cv, x, 3330, 16 if i == j else 10, EMBER if i == j else IVORY, 1.0 if i <= j else 0.3)
    return cv


# crowd dots for the reach scene
_rng = np.random.default_rng(11)
CROWD = []
while len(CROWD) < 230:
    x, y = _rng.uniform(140, W - 140), _rng.uniform(1250, 3550)
    if 2120 < y < 2680:
        continue
    CROWD.append((x, y))


def sc_reach(t):
    """'انتو صوتكم يوصل لناس احنا ما نوصلهم' - rings spread from their avatars and light up people"""
    cv = f.G["INKBG"].copy()
    ay = 2400
    xs = [W / 2 + (2 - i) * 380 for i in range(N)]
    t0 = T_REACH
    # rings
    for i, x in enumerate(xs):
        for q in range(3):
            ph = (t - t0 - i * 0.12 - q * 0.75)
            if ph < 0:
                continue
            ph = ph % 2.25
            rr = 140 + ph * 900
            f.ring(cv, x, ay, rr, EMBER, 0.32 * (1 - ph / 2.25) ** 1.5, th=5)
    # crowd: lit when the nearest wave has reached them
    for (x, y) in CROWD:
        dmin = min(math.hypot(x - xx, y - ay) for xx in xs)
        lit = clamp((t - t0 - (dmin - 140) / 900) / 0.4)
        f.disc(cv, x, y, 9, EMBER if lit > 0 else IVORY, 0.18 + 0.7 * lit)
    for i, x in enumerate(xs):
        k = eout(P(t, t0 - 0.2 + i * 0.05, t0 + 0.3 + i * 0.05), 4)
        avatar(cv, i, x, ay, 150, k, ring=IVORY, ring_a=0.5, ring_th=6)
    # the lines
    f.dark_patch(cv, 120, 300, W - 120, 1150, 0.55, soft=120)
    words, times = ws(I_INTU, I_NWSL)
    t_out = tw(I_KUL) - 0.5
    f.text_block(cv, words, times, t, "B", 132, W / 2, 380, align="center", maxw=1850,
                 cols=[EMBER if w in ("صوتكم",) else IVORY for w in words], sh=0, t_out=t_out)
    words, times = ws(I_KUL, I_QISSA)
    f.text_block(cv, words, times, t, "B", 132, W / 2, 380, align="center", maxw=1850,
                 cols=[EMBER if w in ACCENT else IVORY for w in words], sh=0)
    return cv


def sc_story(t):
    """'ستوري وحدة منكم…' - her last photo framed as a story, then it opens full and holds the plea"""
    cv = f.G["INKBG"].copy()
    tl = tw(I_LA)
    e = ease(P(t, tl - 0.55, tl + 0.05))
    x0, y0, x1, y1 = lerp(230, 0, e), lerp(330, 0, e), lerp(W - 230, W, e), lerp(H - 420, H, e)
    p = P(t, T_STORYSC, DUR)
    x, y = f.drift(t, 5)
    ph = f.cam(f.G["wrist"], 0.40 + x, lerp(0.50, 0.45, ease(p)) + y, lerp(1.05, 1.16, ease(p)))
    ph *= f.G["SCRIM"]
    m = f.rrect_mask(W, H, x0, y0, x1, y1, lerp(60, 0, e))
    cv += (ph - cv) * m[..., None]
    if e < 0.99:
        f.rrect_stroke(cv, x0, y0, x1, y1, 60, IVORY, 0.25 * (1 - e), th=4)
        # story segments along the top of the frame: one per creator, filling in turn
        segw = (x1 - x0 - 120 - (N - 1) * 16) / N
        for i in range(N):
            sx1 = x1 - 60 - i * (segw + 16)
            fl = clamp((t - (T_STORYSC + 0.2 + i * 0.55)) / 0.55)
            f.hline(cv, sx1 - segw, sx1, y0 + 60, IVORY, 0.35 * (1 - e), th=9)
            f.hline(cv, sx1 - segw * fl, sx1, y0 + 60, IVORY, 0.95 * (1 - e) * (fl > 0), th=9)
            avatar(cv, i, sx1 - segw / 2, y0 + 150, 50, (1 - e) * (0.5 + 0.5 * (fl > 0)), ring=EMBER,
                   ring_a=0.9 * (fl > 0 and fl < 1), ring_th=5)
    # the close
    k = P(t, tl - 0.4, tl)
    gg = np.linspace(0, 1, H, dtype=np.float32)
    cv *= (1 - 0.55 * k * np.clip(1 - np.abs(gg - 0.60) / 0.22, 0, 1) ** 1.2)[:, None, None]
    words, times = ws(I_LA, I_LA + 2)
    words = [w.rstrip(".") for w in words]
    f.text_block(cv, words, times, t, "B", 190, W / 2, 2120, align="center", cols=[IVORY, IVORY, EMBER], sh=0.7)
    return cv


def sc_donate(t):
    """the donation details exactly as in the v9 film (kept in the private v9 script, not in this file)"""
    return f.sc_donate((t - T_DON) * 1.6 + f.VO_END)


SC = [(sc_hook, 0.0, T_SECS), (sc_secs, T_SECS, T_SELFIE), (sc_selfie, T_SELFIE, T_HAND),
      (sc_hand, T_HAND, T_CARD), (sc_card, T_CARD, T_DOC), (sc_doctors, T_DOC, T_FILE),
      (sc_file, T_FILE, T_TURN), (sc_turn, T_TURN, T_CAR), (sc_carousel, T_CAR, T_REACH),
      (sc_reach, T_REACH, T_STORYSC), (sc_story, T_STORYSC, T_DON), (sc_donate, T_DON, DUR)]
TR_ = [(0.26, "push"), (0.30, "zoomthrough"), (0.22, "push"), (0.28, "focus"), (0.24, "flash"),
       (0.30, "wipe"), (0.30, "wipe"), (0.26, "dissolve"), (0.28, "dissolve"), (0.30, "dissolve"),
       (0.32, "dissolve")]
PHOTO = (sc_selfie, sc_hand, sc_card, sc_doctors)
CAPS = [(I_HAY, I_SANA), (I_ADHA, I_ATHM), (I_SAWWAT, I_KIMIA), (I_BAS, I_ZAD), (I_STORY, I_ILAJHA)]


def mix(kind, A, B, t, p):
    if kind == "flash":                       # a soft exposure bloom between two photographs
        a, b = A(t), B(t)
        w = ease(p)
        fl = math.sin(math.pi * p) ** 2
        out = a * (1 - w) + b * w
        return out + (255 - out) * 0.35 * fl
    if kind == "wipe":                        # RTL wipe with a soft ember edge
        a, b = A(t), B(t)
        e = ease(p)
        edge = W * (1 - e)
        xx = np.arange(W, dtype=np.float32)
        m = np.clip((xx - edge) / 90 + 0.5, 0, 1)[None, :, None]
        out = a * (1 - m) + b * m
        glow = np.exp(-((xx - edge) / 40) ** 2)[None, :, None] * math.sin(math.pi * p)
        return out + (EMBER - out) * 0.6 * glow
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
    load11()
    cv = render_raw(t).astype(np.float32)
    if any(s <= t < e and fn in PHOTO for fn, s, e in SC):
        cv *= f.G["SCRIM"]
    for i0, i1 in CAPS:
        caption(cv, t, i0, i1)
    # the 40-second bar: appears as the big forty hands over, leaves before the donation details
    ba = ease(P(t, T_SELFIE - 0.2, T_SELFIE + 0.4)) * (1 - ease(P(t, T_DON - 0.4, T_DON)))
    ba *= 1 - ease(P(t, T_FILE - 0.3, T_FILE + 0.05)) * (1 - ease(P(t, T_TURN - 0.05, T_TURN + 0.3)))
    if ba > 0:
        g = np.linspace(0, 1, 420, dtype=np.float32)
        cv[:420] *= (1 - 0.45 * ba * (1 - g) ** 1.5)[:, None, None]
        story_bar(cv, t, ba)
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
    with Pool(4, initializer=load11) as pool:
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
        encode(OUT / "Ruqayya_v11_creators_4K_2160x3840.mp4")

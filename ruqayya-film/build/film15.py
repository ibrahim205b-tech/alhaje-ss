"""v15: a text-only trial reel in Ruqayya's own words (no narration). A diary look: one solid
night-teal background, her photos in rounded panels with a slow push-in, every line typed out
with a blinking cursor, soft blur-dissolve and rise transitions, a countdown timer and progress
line for the full length. Donation details come from assets/v12/donate.json (gitignored).
Usage: python3 build/film15.py [--res 1080|2160] [--still t1,t2,...] [--out dir]"""
import argparse
import math
import subprocess
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

import film12 as f
import film14 as h

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output" / "v15"
FPS = 30
DUR = 34.0
CPS = 15.0                                   # typing speed, characters per second

BG = np.array([0.055, 0.098, 0.115], np.float32)
CARD = (0.085, 0.14, 0.16)
WHITE = (0.96, 0.96, 0.94)
ROSE = (0.95, 0.58, 0.62)
MUTED = (0.55, 0.63, 0.66)
DIM = (0.16, 0.23, 0.26)
P, eo, eio = f.P, f.eo, f.eio
M = h.M

# (text, start, y, size, font, colour) — every line typed right-to-left from x=990
LINES = [
    ("أني رقية لؤي…", 0.5, 1420, 96, "AX", WHITE),
    ("عمري 21 سنة… من كربلاء", 2.4, 1565, 62, "AB", ROSE),
    ("تقاريري الطبية تگول:", 5.9, 1420, 70, "AB", WHITE),
    ("علاجي برّا العراق", 7.4, 1565, 96, "AX", ROSE),
    ("صارلي 5 أشهر", 9.9, 1420, 100, "AX", WHITE),
    ("أنتظر وزارة الصحة…", 11.0, 1565, 68, "AB", MUTED),
    ("وماكو أي جواب.", 13.6, 960, 112, "AX", WHITE),
    ("كل يوم أگول…", 15.9, 1420, 84, "AX", WHITE),
    ("يمكن باچر يجي الرد", 17.0, 1565, 72, "AB", ROSE),
    ("ما أطلب شي كبير…", 19.5, 1420, 80, "AX", WHITE),
    ("بس أريد أتعالج", 20.8, 1565, 92, "AX", ROSE),
    ("إذا وصلك هالفيديو…", 22.9, 1340, 76, "AX", WHITE),
    ("لا تعبره", 24.2, 1470, 96, "AX", ROSE),
    ("شاركه… يمكن يوصل", 25.5, 1620, 64, "AB", WHITE),
    ("للي يگدر يساعدني", 26.5, 1730, 64, "AB", WHITE),
]
CUTS = [0.0, 5.6, 9.6, 13.3, 15.6, 19.2, 22.6, 27.9]
TR = 0.7


def fsize(s, k, size, maxw=900):
    w = f.twidth(s, k, size)
    return int(size * maxw / w) if w > maxw else size


def typed(cv, s, t0, y, size, k, col, t, x=990, cursor_until=None, al=1.0):
    """types s from t0; returns the time typing ends"""
    size = fsize(s, k, size)
    n = len(s)
    t1 = t0 + n / CPS
    if t < t0:
        return t1
    m = min(n, int((t - t0) * CPS) + 1)
    sub = s[:m]
    w = f.text(cv, sub, k, size, x, y, col, al, align="r")
    if cursor_until is None or t < cursor_until:
        blink = 1.0 if t < t1 else (1.0 if int((t - t1) * 2.2) % 2 == 0 else 0.0)
        f.box(cv, x - w - 18, y - size * 0.45, x - w - 12, y + size * 0.45, 2, ROSE, al * blink)
    return t1


def lines_in(cv, t, a, b, cut_end):
    idx = [i for i in range(a, b)]
    for j, i in enumerate(idx):
        s, t0, y, size, k, col = LINES[i]
        nxt = LINES[idx[j + 1]][1] if j + 1 < len(idx) else cut_end
        typed(cv, s, t0, y, size, k, col, t, cursor_until=nxt if j + 1 < len(idx) else None)


def frame(cv, x0, y0, x1, y1, al=0.5):
    f.frame_line(cv, x0, y0, x1, y1, 36, ROSE, al, th=2)


def push(t, c0, c1):
    return 1.08 - 0.07 * eo(P(t, c0 - TR / 2, c1 + TR / 2))


def blank():
    cv = np.empty((f.H, f.W, 3), np.float32)
    cv[:] = BG
    return cv


def label(cv, s):
    w = f.twidth(s, "AM", 30) + 60
    f.box(cv, 990 - w, 1180, 990, 1236, 28, CARD)
    f.text(cv, s, "AM", 30, 990 - w / 2, 1208, MUTED)


# ---------------------------------------------------------------- scenes
def s1(t):
    cv = blank()
    h.panel(cv, M["selfie"], 90, 160, 990, 1250, fy=0.45, z=push(t, CUTS[0], CUTS[1]), frame=0)
    frame(cv, 90, 160, 990, 1250)
    lines_in(cv, t, 0, 2, CUTS[1])
    return cv


def s2(t):
    cv = blank()
    rep = M["report_2026-09-21"]
    x0, y0, x1, y1 = 90, 160, 990, 1250
    pz = eio(P(t, 6.6, 7.6))
    s0, s1_ = 900 / 1200 * 1.05, 2.3
    s = s0 + (s1_ - s0) * pz
    fx, fy = 600 + (308 - 600) * pz, 760 + (645 - 760) * pz
    cx, cy = 540, 705
    K = f.K
    sub = np.empty((f.H, f.W, 3), np.float32)
    sub[:] = CARD
    f.affine(rep, fx, fy, s, 0, cx, cy, out=sub)
    hp = eio(P(t, 8.3, 8.9))
    if hp > 0:
        X1, X0 = cx + (382 - fx) * s, cx + (246 - fx) * s
        Y0, Y1 = cy + (618 - fy) * s, cy + (668 - fy) * s
        xr = X1 - (X1 - X0) * hp
        reg = sub[int(Y0 * K):int(Y1 * K), int(xr * K):int(X1 * K)]
        reg *= (0.55 + 0.45 * np.asarray((1.0, 0.72, 0.75), np.float32))
        f.box(sub, xr, Y1 + 4, X1, Y1 + 12, 4, ROSE, 1)
    w, hh = int((x1 - x0) * K), int((y1 - y0) * K)
    h.paste(cv, sub[int(y0 * K):int(y0 * K) + hh, int(x0 * K):int(x0 * K) + w], f.rrect(w, hh, int(36 * K)),
            int(x0 * K), int(y0 * K))
    frame(cv, x0, y0, x1, y1)
    lines_in(cv, t, 2, 4, CUTS[2])
    return cv


def s3(t):
    cv = blank()
    h.panel(cv, M["iv_hand"], 90, 160, 990, 1250, fy=0.45, z=push(t, CUTS[2], CUTS[3]), frame=0)
    frame(cv, 90, 160, 990, 1250)
    lines_in(cv, t, 4, 6, CUTS[3])
    return cv


def s4(t):
    cv = blank()
    s, t0, y, size, k, col = LINES[6]
    size = fsize(s, k, size)
    w = f.twidth(s, k, size)
    typed(cv, s, t0, y, size, k, col, t, x=540 + w / 2)
    p = eio(P(t, 14.8, 15.3))
    f.box(cv, 540 - 160 * p, 1060, 540 + 160 * p, 1064, 2, ROSE, 1)
    return cv


def s5(t):
    cv = blank()
    h.panel(cv, M["clinic"], 90, 160, 990, 1250, fy=0.5, fx=0.35, z=push(t, CUTS[4], CUTS[5]), frame=0)
    frame(cv, 90, 160, 990, 1250)
    lines_in(cv, t, 7, 9, CUTS[5])
    return cv


def s6(t):
    cv = blank()
    h.panel(cv, M["treatment_card"], 90, 160, 990, 1250, fy=0.5, z=push(t, CUTS[5], CUTS[6]), frame=0)
    frame(cv, 90, 160, 990, 1250)
    lines_in(cv, t, 9, 11, CUTS[6])
    return cv


def s7(t):
    cv = blank()
    h.panel(cv, M["doctors"], 90, 160, 990, 1180, fy=0.45, z=push(t, CUTS[6], CUTS[7]), frame=0)
    frame(cv, 90, 160, 990, 1180)
    lines_in(cv, t, 11, 15, CUTS[7])
    return cv


def s8(t):
    cv = blank()
    t0 = CUTS[7]
    d = M["donate"]
    s = "أني بعدني أنتظر"
    w = f.twidth(s, "AX", 104)
    typed(cv, s, t0 + 0.3, 330, 104, "AX", WHITE, t, x=540 + w / 2)
    f.text(cv, "رقية لؤي · 21 سنة · كربلاء", "AM", 40, 540, 470, MUTED, eo(P(t, t0 + 1.6, t0 + 2.1)))
    for k, key in enumerate(("wallet", "bank")):
        q = eo(P(t, t0 + 1.9 + k * 0.2, t0 + 2.5 + k * 0.2))
        if q <= 0:
            continue
        y = 600 + k * 360 + 40 * (1 - q)
        f.box(cv, 90, y, 990, y + 310, 34, CARD, q)
        f.frame_line(cv, 90, y, 990, y + 310, 34, ROSE, 0.5 * q, th=2)
        f.text(cv, d[key]["label"], "AB", 46, 930, y + 68, ROSE, q, align="r")
        f.text(cv, d[key]["number"], "PB", 88, 540, y + 168, WHITE, q)
        f.text(cv, d[key]["name"], "PM", 38, 540, y + 260, MUTED, q)
    q = eo(P(t, t0 + 2.6, t0 + 3.2))
    f.text(cv, d["site"], "PB", 48, 540, 1400, MUTED, q)
    f.box(cv, 440, 1490, 640, 1494, 2, ROSE, q)
    f.text(cv, "شاركوا الفيديو…", "AX", 76, 540, 1610, WHITE, eo(P(t, t0 + 3.0, t0 + 3.6)))
    f.text(cv, "يمكن يوصل للي يگدر يساعدها", "AB", 50, 540, 1730, ROSE, eo(P(t, t0 + 3.3, t0 + 3.9)))
    return cv


SCENES = [s1, s2, s3, s4, s5, s6, s7, s8]


# ---------------------------------------------------------------- transitions
def dissolve(a, b, p):
    e = eio(p)
    sp = math.sin(p * math.pi)
    k = int(18 * f.K * sp) * 2 + 1
    A_ = h.warp(a, 1 + 0.03 * e) if hasattr(h, "warp") else a
    B_ = h.warp(b, 1.03 - 0.03 * e)
    out = A_ * (1 - e) + B_ * e
    return cv2.GaussianBlur(out, (k, k), 0) if k > 3 else out


def rise(a, b, p):
    e = eio(p)
    H = f.H
    dy = int(140 * f.K * (1 - e))
    B_ = np.empty_like(b)
    B_[:] = BG
    B_[:H - dy] = b[dy:] if dy > 0 else b
    out = a * (1 - e) + B_ * e
    sp = math.sin(p * math.pi)
    k = int(14 * f.K * sp) * 2 + 1
    return cv2.GaussianBlur(out, (1, k), 0) if k > 3 else out


def render(t):
    h.load()
    idx = max(i for i, c in enumerate(CUTS) if t >= c)
    cv = None
    for i in range(1, len(CUTS)):
        c0 = CUTS[i]
        if c0 - TR / 2 <= t < c0 + TR / 2:
            p = (t - (c0 - TR / 2)) / TR
            a, b = SCENES[i - 1](t), SCENES[i](t)
            cv = dissolve(a, b, p) if i % 2 else rise(a, b, p)
            break
    if cv is None:
        cv = SCENES[idx](t)
    timer(cv, t)
    if t < 0.3:
        cv = BG + (cv - BG) * P(t, 0, 0.3)
    if t > DUR - 0.7:
        cv = BG + (cv - BG) * (1 - P(t, DUR - 0.7, DUR))
    return (np.clip(cv, 0, 1) * 255 + 0.5).astype(np.uint8)


def timer(cv, t):
    p = min(1, t / DUR)
    f.box(cv, 0, 0, 1080, 8, 0, DIM, 1)
    f.box(cv, 1080 - 1080 * p, 0, 1080, 8, 0, ROSE, 1)
    rem = max(0, math.ceil(DUR - t - 1e-6))
    f.box(cv, 452, 46, 628, 108, 31, CARD, 1)
    f.disc(cv, 488, 77, 8, ROSE, 0.45 + 0.55 * (int(t * 2) % 2 == 0))
    f.text(cv, f"00:{rem:02d}", "PB", 38, 556, 77, WHITE, 1)


def init(res):
    f.setres(res)
    h.load()
    M.setdefault("doctors", cv2.cvtColor(cv2.imread(str(h.A12 / "source" / "doctors.jpg")),
                                         cv2.COLOR_BGR2RGB).astype(np.float32) / 255)
    M.setdefault("treatment_card", cv2.cvtColor(cv2.imread(str(h.A12 / "source" / "treatment_card.jpg")),
                                                cv2.COLOR_BGR2RGB).astype(np.float32) / 255)


def frame_bytes(i):
    return render(i / FPS).tobytes()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--res", type=int, default=2160)
    ap.add_argument("--still", default="")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    init(a.res)
    OUT.mkdir(parents=True, exist_ok=True)
    if a.still:
        d = Path(a.out or "/tmp")
        d.mkdir(parents=True, exist_ok=True)
        for s in a.still.split(","):
            t = float(s)
            Image.fromarray(render(t)).resize((540, 960), Image.LANCZOS).save(d / f"s_{t:05.2f}.jpg", quality=88)
        return
    n = int(DUR * FPS)
    vid = OUT / f"_v15_silent_{a.res}.mp4"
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

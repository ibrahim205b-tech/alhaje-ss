"""v15 sound (no narration): a soft felt-piano and warm pad in A minor that lifts to C major on
the end card, a quiet key click for every typed character, and soft air on each transition.
Writes output/v15/mix_v15.wav (-14 LUFS)."""
import subprocess
from pathlib import Path

import numpy as np

import audio12 as a
import audio13 as b
import film15 as v

OUT = v.OUT
SR, DUR = 48000, v.DUR
N = int(SR * DUR)
t_all = np.arange(N) / SR
rng = np.random.default_rng(15)
a.N = b.N = N
a.SR = b.SR = SR


def hz(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def key():
    n = int(0.05 * SR)
    t = np.arange(n) / SR
    return (a.bp(rng.normal(0, 1, n), 1500, 7000) * np.exp(-t / 0.006)
            + 0.4 * np.sin(2 * np.pi * (900 + 300 * rng.random()) * t) * np.exp(-t / 0.01))


def music():
    prog = [(0.0, [57, 60, 64]), (v.CUTS[1], [53, 57, 60]), (v.CUTS[2], [48, 52, 55]), (v.CUTS[3], [55, 59, 62]),
            (v.CUTS[4], [57, 60, 64]), (v.CUTS[5], [53, 57, 60]), (v.CUTS[6], [55, 59, 62]),
            (v.CUTS[7], [48, 52, 55, 60]), (DUR, None)]
    pad = np.zeros((N, 2))
    pno = np.zeros((N, 2))
    for (s0, ch), (s1, _) in zip(prog[:-1], prog[1:]):
        pad += a.chord([hz(n) for n in ch], max(0, s0 - 0.3), min(DUR, s1 + 0.3), 0.7, 0.7, 0.04)
        a.place(pno, b.piano(hz(ch[0] - 12), 4.0, 0.9), s0, 0.5)
        tt, k = s0 + 0.2, 0
        while tt < s1 - 0.2:
            n = ch[(0, 1, 2, 1)[k % 4]] + 12
            a.place(pno, b.piano(hz(n), 2.6, 0.5), tt, 0.3, 0.3 * (k % 3 - 1))
            k += 1
            tt += 0.8
    shape = np.interp(t_all, [0, 1.5, v.CUTS[3] - 0.3, v.CUTS[3] + 0.4, v.CUTS[4], v.CUTS[7], v.CUTS[7] + 1.5,
                              DUR - 1.2, DUR], [0.4, 0.8, 0.8, 0.35, 0.8, 0.9, 1.0, 0.9, 0.0])
    return (pad * 0.5 + pno) * shape[:, None]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    fx = np.zeros((N, 2))
    lines = list(v.LINES) + [("أني بعدني أنتظر", v.CUTS[7] + 0.3, 0, 0, "", None)]
    for s, t0, *_ in lines:
        for i, ch in enumerate(s):
            if ch != " ":
                a.place(fx, key(), t0 + i / v.CPS, 0.10 * (0.7 + 0.6 * rng.random()), 0.3 * (rng.random() - 0.5))
    for c in v.CUTS[1:]:
        a.place(fx, a.whoosh(0.8, 0.6, 200, 2200), c - 0.5, 0.15)
    a.place(fx, a.impact(2.4, 0.8), v.CUTS[3] + 0.3, 0.25)       # وماكو أي جواب
    full = music() * 0.35 + fx
    full *= np.clip((DUR - t_all) / 1.0, 0, 1)[:, None]
    tmp = OUT / "mix_v15_pre.wav"
    rawp = OUT / "mix.raw"
    (full / max(np.abs(full).max(), 1e-9) * 0.7).astype(np.float32).tofile(rawp)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(rawp),
                    "-c:a", "pcm_s24le", str(tmp)], check=True)
    rawp.unlink()
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(tmp), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    I = float(r.stderr.rsplit("I:", 1)[1].split("LUFS")[0])
    g = -14.5 - I
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af",
                    f"volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled",
                    "-c:a", "pcm_s24le", str(OUT / "mix_v15.wav")], check=True)
    tmp.unlink()
    print("mix_v15.wav", f"gain {g:+.2f} dB")


if __name__ == "__main__":
    main()

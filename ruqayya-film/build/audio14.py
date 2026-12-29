"""v14 sound, all synthesised here: a warm string-like pad (D minor, lifting to F major at the
end card) with a soft felt-piano line, a slow low pulse under the five-month wait, smooth air
whooshes on every transition, a deep hit on 'وماكو أي جواب', shimmer pings on the ripples,
and risers into 'نحتاج وقفتچ' and the end card. The approved ElevenLabs narration (take 3)
is untouched; the music ducks under it. Writes output/v14/mix_v14.wav (-14 LUFS)."""
import subprocess
from pathlib import Path

import numpy as np

import audio12 as a
import audio13 as b
import film14 as v

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "assets" / "v14"
OUT = ROOT / "output" / "v14"
SR, DUR, VO = 48000, v.DUR, v.VO
N = int(SR * DUR)
t_all = np.arange(N) / SR
rng = np.random.default_rng(14)
a.N = b.N = N
a.SR = b.SR = SR
a.t_all = t_all
T = v.T


def place(buf, sig, t0, gain=1.0, pan=0.0):
    a.place(buf, sig, t0, gain, pan)


def hz(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def ping(fq, dur=1.6):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * fq * t) + 0.3 * np.sin(2 * np.pi * fq * 2.01 * t)) * np.exp(-t / 0.45) * \
        (1 - np.exp(-t / 0.003))


def music():
    prog = [  # (start, midi chord)
        (0.0, [50, 57, 62, 65]),        # Dm
        (v.C2, [46, 53, 58, 62]),       # Bb
        (v.C3, [50, 57, 62, 65]),       # Dm  (the wait)
        (v.C4, [43, 55, 58, 62]),       # Gm  (alone)
        (v.C5, [41, 53, 57, 60, 65]),   # F   (we need you)
        (v.C6, [48, 55, 60, 64]),       # C
        (v.C7, [46, 53, 58, 62, 65]),   # Bb
        (v.C8, [41, 53, 57, 60, 65, 69]),  # F   (end card)
        (DUR, None),
    ]
    pad = np.zeros((N, 2))
    pno = np.zeros((N, 2))
    for (s0, ch), (s1, _) in zip(prog[:-1], prog[1:]):
        pad += a.chord([hz(n) for n in ch], max(0, s0 - 0.3), min(DUR, s1 + 0.3), 0.6, 0.6, 0.04)
        place(pno, b.piano(hz(ch[0] - 12), 4.5, 0.9), s0, 0.5)
        tt, k = s0 + 0.15, 0
        pat = [1, 2, 3, 2]
        while tt < s1 - 0.2:
            n = ch[pat[k % 4] % len(ch)] + 12
            place(pno, b.piano(hz(n), 2.6, 0.5), tt, 0.28, 0.35 * (k % 3 - 1))
            k += 1
            tt += 0.9
    shape = np.interp(t_all, [0, 1.2, v.C3, v.C4, v.C5 - 0.4, v.C5 + 0.3, v.C7, v.C8, v.C8 + 2, DUR - 1.5, DUR],
                      [0.25, 0.6, 0.65, 0.7, 0.45, 0.9, 0.95, 0.85, 1.0, 0.8, 0.0])
    pulse = np.zeros((N, 2))
    for bt in np.arange(v.C3 + 0.1, v.C4 - 0.2, 0.95):
        place(pulse, a.impact(0.6, 0.1), bt, 0.3)
    return (pad * 0.55 + pno + pulse) * shape[:, None]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    raw = OUT / "vo.raw"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(A / "voice" / "approved.mp3"), "-ac", "2",
                    "-ar", str(SR), "-f", "f32le", str(raw)], check=True)
    vv = np.fromfile(raw, np.float32).astype(np.float64).reshape(-1, 2)
    raw.unlink()
    voice = np.zeros((N, 2))
    i = int(VO * SR)
    n = min(len(vv), N - i)
    voice[i:i + n] = vv[:n]

    fx = np.zeros((N, 2))
    place(fx, a.riser(0.9, 300, 3000), 0.0, 0.08)
    for k, c in enumerate([v.C1, v.C2, v.C3, v.C4, v.C5, v.C6, v.C7, v.C8]):
        place(fx, a.whoosh(0.7, 0.62, 200, 2600), c - 0.43, 0.28, 0.5 if k % 2 else -0.5)
    place(fx, a.impact(1.4, 0.35), T(6.56), 0.18)               # 21
    place(fx, a.impact(3.0, 1.0), T(15.04), 0.5)                # وماكو أي جواب
    for k in range(5):                                          # the five month segments
        place(fx, ping(hz(74 + (0, 2, 5, 7, 9)[k]), 1.2), T(11.04) + k * 0.46, 0.05)
    place(fx, a.riser(1.3, 400, 5000), v.C5 - 1.2, 0.10)
    place(fx, a.impact(2.2, 0.7), v.C5, 0.22)
    for k in range(6):                                          # ripples
        place(fx, ping(hz(81 + (0, 3, 5, 7, 10, 12)[k])), T(24.48) + k * 0.42, 0.05, 0.4 * (k % 2 * 2 - 1))
    place(fx, a.impact(1.8, 0.5), T(28.9) + 0.5, 0.2)          # panels meet
    place(fx, a.riser(1.4, 400, 6000), v.C8 - 1.3, 0.10)
    place(fx, a.impact(2.6, 0.8), v.C8, 0.28)

    mus = music()
    env = np.convolve(np.abs(voice[:, 0]), np.ones(int(0.08 * SR)) / int(0.08 * SR), mode="same")
    env /= env.max() + 1e-9
    mus *= (1 - 0.5 * np.clip(env * 4, 0, 1))[:, None]
    full = voice + mus * 0.10 + fx * 0.3
    full *= np.clip((DUR - t_all) / 1.0, 0, 1)[:, None]
    tmp = OUT / "mix_v14_pre.wav"
    rawp = OUT / "mix.raw"
    (full / max(np.abs(full).max(), 1e-9) * 0.7).astype(np.float32).tofile(rawp)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(rawp),
                    "-c:a", "pcm_s24le", str(tmp)], check=True)
    rawp.unlink()
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(tmp), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    I = float(r.stderr.rsplit("I:", 1)[1].split("LUFS")[0])
    g = -13.8 - I
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af",
                    f"volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled",
                    "-c:a", "pcm_s24le", str(OUT / "mix_v14.wav")], check=True)
    tmp.unlink()
    print("mix_v14.wav", f"gain {g:+.2f} dB")


if __name__ == "__main__":
    main()

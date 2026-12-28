"""v13 sound, all synthesised here: a soft felt-piano arpeggio (A minor, lifting when the
door opens), a quiet clock tick on every second of the countdown, rubber-stamp thuds,
pen scratches, paper whooshes on the transitions, door knocks, and a low impact on
'وماكو أي جواب'. The approved ElevenLabs narration is untouched; music ducks under it.
Writes output/v13/mix_v13.wav (45 s, -14 LUFS, peak <= -1.4 dBFS)."""
import subprocess
from pathlib import Path

import numpy as np

import audio12 as a

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "assets" / "v13"
OUT = ROOT / "output" / "v13"
SR, DUR, VO = 48000, 45.0, 0.6
N = int(SR * DUR)
t_all = np.arange(N) / SR
rng = np.random.default_rng(13)
a.N = N
a.SR = SR


def T(x):
    return x + VO


def place(buf, sig, t0, gain=1.0, pan=0.0):
    a.place(buf, sig, t0, gain, pan)


def piano(fq, dur=2.6, vel=1.0):
    t = np.arange(int(dur * SR)) / SR
    s = np.zeros_like(t)
    for h, g in ((1, 1.0), (2, 0.45), (3, 0.2), (4, 0.1), (5, 0.05)):
        s += g * np.sin(2 * np.pi * fq * h * (1 + 0.0004 * h * h) * t) * np.exp(-t * (1.4 + 0.9 * h))
    att = 1 - np.exp(-t / 0.004)
    ham = a.lp(rng.normal(0, 1, len(t)), 2500) * np.exp(-t / 0.01) * 0.05
    return (s * att + ham) * vel


def note(n):  # midi -> Hz
    return 440.0 * 2 ** ((n - 69) / 12)


def piano_track():
    out = np.zeros((N, 2))
    beat = 0.6
    prog = [  # (start, chord midi notes)
        (0.0, [57, 60, 64, 69]),   # Am
        (4.8, [53, 57, 60, 65]),   # F
        (9.6, [48, 52, 55, 60]),   # C
        (14.4, [55, 59, 62, 67]),  # G
        (19.2, [57, 60, 64, 69]),  # Am
        (24.0, [53, 57, 60, 65]),  # F
        (T(28.0), [48, 55, 60, 64, 67]),  # C (door opens)
        (33.4, [55, 59, 62, 67]),  # G
        (38.2, [53, 57, 60, 65, 69]),  # F
        (DUR, None),
    ]
    for (s0, ch), (s1, _) in zip(prog[:-1], prog[1:]):
        place(out, piano(note(ch[0] - 12), 4.5, 0.9), s0, 0.6)
        k = 0
        tt = s0
        pat = [0, 1, 2, 3, 2, 1] if len(ch) == 4 else [0, 1, 2, 3, 4, 3]
        while tt < s1 - 0.05:
            n = ch[pat[k % len(pat)]] + (12 if k % 6 == 3 else 0)
            place(out, piano(note(n), 2.4, 0.55 + 0.1 * (k % 2)), tt, 0.35, 0.3 * ((k % 3) - 1))
            k += 1
            tt += beat
    shape = np.interp(t_all, [0, 1.5, 20.6, 25.3, 27.5, 28.6, 33, 38.9, 43.5, DUR],
                      [0.4, 0.75, 0.75, 0.55, 0.35, 0.95, 1.0, 0.9, 0.8, 0.0])
    return out * shape[:, None]


def knock():
    t = np.arange(int(0.12 * SR)) / SR
    s = np.sin(2 * np.pi * 180 * t) * np.exp(-t / 0.018) + a.bp(rng.normal(0, 1, len(t)), 300, 2500) * np.exp(-t / 0.01)
    out = np.zeros(int(0.3 * SR))
    out[:len(s)] += s
    out[int(0.13 * SR):int(0.13 * SR) + len(s)] += s * 0.8
    return out


def stamp_snd():
    return a.impact(0.6, 0.08) * 0.9 + np.concatenate([a.bp(rng.normal(0, 1, int(0.05 * SR)), 800, 6000)
                                                       * np.exp(-np.arange(int(0.05 * SR)) / SR / 0.01),
                                                       np.zeros(int(0.55 * SR))])


def scratch(dur=0.6):
    n = int(dur * SR)
    t = np.arange(n) / SR
    am = 0.6 + 0.4 * np.sin(2 * np.pi * 9 * t) ** 2
    return a.bp(rng.normal(0, 1, n), 2500, 9000) * am * np.minimum(1, t / 0.03) * np.minimum(1, (dur - t) / 0.08)


def creak(dur=0.7):
    t = np.arange(int(dur * SR)) / SR
    f = 220 + 120 * np.sin(2 * np.pi * 1.3 * t)
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.2
    return a.bp(s, 300, 3000) * np.sin(np.pi * t / dur)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    raw = A / "work" / "vo48s.raw"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(A / "voice" / "take1.mp3"), "-ac", "2",
                    "-ar", str(SR), "-f", "f32le", str(raw)], check=True)
    v = np.fromfile(raw, np.float32).astype(np.float64).reshape(-1, 2)
    voice = np.zeros((N, 2))
    i = int(VO * SR)
    n = min(len(v), N - i)
    voice[i:i + n] = v[:n]

    fx = np.zeros((N, 2))
    for s_ in range(int(DUR)):                                   # countdown tick
        place(fx, a.tick(3000, 0.006, 0.04), s_ + 0.0, 0.05, 0.6)
    place(fx, stamp_snd(), 0.55, 0.45)                           # عاجل
    place(fx, a.whoosh(0.6, 0.7, 300, 3500), T(3.3), 0.25)       # envelope slides away
    place(fx, scratch(0.6), T(5.7), 0.15)
    cuts = [T(6.42), T(10.26), T(13.9), T(16.8), T(20.55), T(25.25), T(28.1), T(30.3), T(33.95), T(38.9)]
    for k, c in enumerate(cuts):
        place(fx, a.whoosh(0.55, 0.6, 250 + 80 * k % 300, 5000), c - 0.32, 0.3, 0.4 if k % 2 else -0.4)
    place(fx, stamp_snd(), T(12.15), 0.55)                       # كربلاء
    place(fx, a.impact(1.6, 0.4), T(15.44), 0.3)                 # 21
    place(fx, scratch(0.75), T(19.36), 0.2)
    place(fx, scratch(0.6), T(19.9), 0.15)
    for m in (20.67, 21.2, 21.75, 22.4, 23.04):                  # month crosses
        place(fx, scratch(0.3), T(m), 0.16)
    place(fx, stamp_snd(), T(24.7), 0.7)                         # لا جواب
    place(fx, a.impact(2.8, 0.9), T(24.7), 0.45)
    for d in (25.4, 25.76, 26.1, 26.45):                         # knocks
        place(fx, knock(), T(d) - 0.02, 0.5, (d - 25.9) * 1.5)
    place(fx, creak(0.7), T(28.0), 0.12)
    place(fx, a.riser(1.0, 400, 6000), T(27.6), 0.1)
    place(fx, a.impact(2.2, 0.6), T(37.4), 0.3)                  # لا تخلّونها
    place(fx, scratch(0.6), T(38.3), 0.12)
    place(fx, stamp_snd(), T(38.9) + 1.25, 0.4)                  # end card stamp

    mus = piano_track()
    env = np.convolve(np.abs(voice[:, 0]), np.ones(int(0.08 * SR)) / int(0.08 * SR), mode="same")
    env /= env.max() + 1e-9
    mus *= (1 - 0.5 * np.clip(env * 4, 0, 1))[:, None]
    full = voice + mus * 0.09 + fx * 0.3
    full *= np.clip((DUR - t_all) / 1.2, 0, 1)[:, None]
    tmp = OUT / "mix_v13_pre.wav"
    a.OUT = OUT
    rawp = OUT / "mix.raw"
    (full / max(np.abs(full).max(), 1e-9) * 0.7).astype(np.float32).tofile(rawp)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(rawp),
                    "-c:a", "pcm_s24le", str(tmp)], check=True)
    rawp.unlink()
    # loudness: measured gain then a limiter, as for v12
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(tmp), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True)
    I = float(r.stderr.rsplit("I:", 1)[1].split("LUFS")[0])
    g = -13.8 - I
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af",
                    f"volume={g:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled",
                    "-c:a", "pcm_s24le", str(OUT / "mix_v13.wav")], check=True)
    tmp.unlink()
    print("mix_v13.wav", f"gain {g:+.2f} dB")


if __name__ == "__main__":
    main()

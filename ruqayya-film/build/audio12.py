"""v12 sound design, all synthesised here (no stock): a dark low drone that opens into a
warm chord for the door and the call to share, blips as each name lights up, glitch
bursts on the hard cuts, whooshes on the whip cuts, a clock tick under 'وكل يوم يعبر',
low impacts on 'ماكو أي جواب' and 'لا تخلّونها وحدها'. The ElevenLabs narration is untouched
and dominant; the music ducks under it. Writes output/v12/mix_v12.wav (49.5 s)."""
import json
import subprocess
from pathlib import Path

import numpy as np
from scipy.signal import lfilter

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "assets" / "v12"
OUT = ROOT / "output" / "v12"
SR, DUR, VO = 48000, 49.5, 0.5
N = int(SR * DUR)
t_all = np.arange(N) / SR
rng = np.random.default_rng(12)


def T(x):
    return x + VO


def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = lfilter([1 - a], [1, -a], x)
    return lfilter([1 - a], [1, -a], y[::-1])[::-1]


def bp(x, lo, hi):
    return lp(x, hi) - lp(x, lo)


def place(buf, sig, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR)
    if i < 0:
        sig, i = sig[-i:], 0
    n = min(len(sig), N - i)
    if n <= 0:
        return
    l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    buf[i:i + n, 0] += sig[:n] * gain * l * 1.414
    buf[i:i + n, 1] += sig[:n] * gain * r * 1.414


def impact(dur=3.0, dec=0.9):
    t = np.arange(int(dur * SR)) / SR
    f = 30 + 44 * np.exp(-t / 0.18)
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = (1 - np.exp(-t / 0.005)) * np.exp(-t / dec)
    s = np.sin(ph) * env
    s += lp(rng.normal(0, 1, len(t)), 320) * np.exp(-t / 0.3) * 0.9
    s += lp(rng.normal(0, 1, len(t)), 1800) * np.exp(-t / 0.05) * 0.4
    return s


def whoosh(dur=0.5, peak=0.7, lo=300, hi=4200):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = bp(rng.normal(0, 1, n), lo, hi)
    env = np.where(t < dur * peak, (t / (dur * peak)) ** 2.2, np.exp(-(t - dur * peak) / (dur * 0.15)))
    return y * env


def glitch(dur=0.28):
    n = int(dur * SR)
    t = np.arange(n) / SR
    sq = np.sign(np.sin(2 * np.pi * (180 + 900 * rng.random()) * t)) * 0.4
    nz = bp(rng.normal(0, 1, n), 1200, 9000)
    gate = (np.floor(t * 46) % 2 == 0).astype(float)
    hold = np.repeat(rng.normal(0, 1, n // 400 + 1), 400)[:n]
    return (sq * gate + nz * 0.8 + hold * 0.3) * np.exp(-t / (dur * 0.55))


def tick(f=2400, dec=0.012, dur=0.08):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * f * t) + 0.5 * bp(rng.normal(0, 1, len(t)), 2000, 8000)) * np.exp(-t / dec)


def blip(f=880, dur=0.18):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * (1 - np.exp(-t / 0.003)) * np.exp(-t / 0.05)


def riser(dur=1.4, lo=500, hi=6000):
    n = int(dur * SR)
    t = np.arange(n) / SR
    return bp(rng.normal(0, 1, n), lo, hi) * (t / dur) ** 3


def crt_on(dur=0.45):
    t = np.arange(int(dur * SR)) / SR
    f = 15000 - 6000 * t / dur
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.15 * np.exp(-t / 0.3)
            + bp(rng.normal(0, 1, len(t)), 200, 3000) * np.exp(-t / 0.06))


def chord(freqs, s0, s1, fin=1.2, fout=1.0, lfo=0.05):
    out = np.zeros((N, 2))
    i0, i1 = int(s0 * SR), min(N, int(s1 * SR))
    t = np.arange(i1 - i0) / SR
    fade = np.minimum(1, t / fin) * np.minimum(1, t[::-1] / fout)
    for k, f in enumerate(freqs):
        for det, pan in ((-0.25, -0.6), (0.25, 0.6)):
            m = 0.65 + 0.35 * np.sin(2 * np.pi * (lfo + 0.013 * k) * t + k)
            s = (np.sin(2 * np.pi * (f + det) * t + k) + 0.18 * np.sin(4 * np.pi * (f + det) * t)) * m / (1 + 0.5 * k)
            out[i0:i1, 0] += s * fade * np.sqrt(0.5 * (1 - pan))
            out[i0:i1, 1] += s * fade * np.sqrt(0.5 * (1 + pan))
    return out


def music():
    Dm = [36.71, 73.42, 110.0, 146.83, 174.61]
    Bb = [58.27, 116.54, 146.83, 174.61, 233.08]
    F = [43.65, 87.31, 130.81, 174.61, 220.0, 261.63]
    m = chord(Dm, 0.0, T(23.6), 1.5, 0.6) * 0.8
    m += chord(Bb, T(23.4), T(36.9), 0.5, 0.6)
    m += chord(F, T(38.6), DUR, 1.2, 1.8) * 1.15
    pulse = np.zeros((N, 2))                      # slow low pulse through the waiting section
    for b in np.arange(T(23.5), T(36.8), 0.857):
        place(pulse, impact(0.7, 0.12), b, 0.35)
    shape = np.interp(t_all, [0, 1, 8.5, 12, 23.5, 31, 36.8, 37.6, 39, 43, 45.2, 48.5, DUR],
                      [0.3, 0.55, 0.65, 0.55, 0.8, 0.95, 0.5, 0.15, 0.9, 1.0, 0.75, 0.6, 0.0])
    return (m + pulse) * shape[:, None]


def loud(sig, path):
    raw = OUT / (path.stem + ".raw")
    (sig / max(np.abs(sig).max(), 1e-9) * 0.89).astype(np.float32).tofile(raw)
    src = ["-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(raw)]
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *src, "-af",
                        "loudnorm=I=-14:TP=-1.5:LRA=20:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    js = json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
    gain = -14.0 - float(js["input_i"])
    peak = float(js["input_tp"]) + gain
    if peak > -1.0:
        gain -= peak + 1.0
    subprocess.run(["ffmpeg", "-v", "error", "-y", *src, "-af", f"volume={gain:.3f}dB", "-t", f"{DUR:.3f}",
                    "-c:a", "pcm_s24le", str(path)], check=True)
    raw.unlink()
    print(path.name, f"gain {gain:+.2f} dB")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    raw = A / "work" / "vo48s.raw"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(A / "voice" / "appeal_take1.mp3"), "-ac", "2",
                    "-ar", str(SR), "-f", "f32le", str(raw)], check=True)
    v = np.fromfile(raw, np.float32).astype(np.float64).reshape(-1, 2)
    voice = np.zeros((N, 2))
    i = int(VO * SR)
    n = min(len(v), N - i)
    voice[i:i + n] = v[:n]

    fx = np.zeros((N, 2))
    place(fx, impact(2.5, 0.6), 0.0, 0.5)
    for k, x in enumerate((0.08, 1.28, 2.64, 3.92, 4.96, 6.08)):          # names light up
        place(fx, blip(660 + 110 * k), T(x), 0.22, 0.4 if k % 2 == 0 else -0.4)
        place(fx, crt_on(0.3), T(x), 0.12)
    place(fx, whoosh(0.6), T(7.2) - 0.45, 0.25)
    place(fx, impact(2.2, 0.5), T(7.72), 0.45)                             # إلكم
    place(fx, glitch(), T(8.45) - 0.1, 0.3)                                # cut to appeal
    place(fx, riser(1.6), T(10.5) - 0.7, 0.12)
    place(fx, crt_on(0.5), T(11.5), 0.3)                                   # CRT to selfie
    place(fx, impact(2.0, 0.6), T(14.4), 0.3)                              # 21
    place(fx, whoosh(0.45, 0.6, 400, 5000), T(15.88) - 0.3, 0.3, -0.5)    # whip
    place(fx, whoosh(0.4, 0.6, 500, 6000), T(18.0) - 0.25, 0.22, 0.5)     # slice
    for j in range(3):                                                     # papers land
        place(fx, whoosh(0.35, 0.8, 800, 7000), T(18.95) + j * 0.12, 0.15, (j - 1) * 0.5)
        place(fx, impact(0.4, 0.05), T(19.45) + j * 0.12, 0.18)
    place(fx, riser(0.9, 1500, 8000), T(22.38) - 0.4, 0.1)                 # highlighter
    place(fx, whoosh(0.45, 0.6, 300, 4000), T(23.48) - 0.3, 0.3)          # vertical whip
    for x in (23.52, 24.3, 25.1, 26.0, 26.48):                             # month ticks
        place(fx, blip(1320, 0.12), T(x), 0.14)
    place(fx, glitch(0.4), T(29.84) - 0.03, 0.35)
    place(fx, impact(3.0, 0.9), T(29.84), 0.6)                             # ماكو أي جواب
    for b in np.arange(T(31.04), T(33.5), 0.5):                            # clock ticks
        place(fx, tick(), b, 0.16, 0.2)
    place(fx, glitch(0.25), T(33.52) - 0.1, 0.25)
    place(fx, riser(1.0), T(34.4) - 1.0, 0.1)
    place(fx, impact(1.6, 0.35), T(37.2), 0.5)                             # door closes
    place(fx, riser(1.2, 300, 5000), T(38.5) - 0.6, 0.18)                  # door opens
    place(fx, whoosh(1.0, 0.5, 200, 3000), T(38.6), 0.2)
    place(fx, impact(2.5, 0.8), T(39.28), 0.4)                             # انشروا
    place(fx, impact(3.0, 1.0), T(43.16), 0.55)                            # لا تخلّونها
    place(fx, whoosh(0.6), T(44.7) - 0.4, 0.2)

    mus = music()
    env = np.convolve(np.abs(voice[:, 0]), np.ones(int(0.08 * SR)) / int(0.08 * SR), mode="same")
    env /= env.max() + 1e-9
    mus *= (1 - 0.55 * np.clip(env * 4, 0, 1))[:, None]
    full = voice + mus * 0.05 + fx * 0.28
    fade = (np.clip((DUR - t_all) / 1.2, 0, 1))[:, None]
    loud(full * fade, OUT / "mix_v12.wav")


if __name__ == "__main__":
    main()

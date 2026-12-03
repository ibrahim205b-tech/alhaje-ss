"""v7 sound design (all synthesised here, no stock): heartbeat, restrained low impacts,
air whooshes, a quiet ambient pad that ducks under the voice, a soft shimmer for the
door of light. Voice = approved Gemini (Aoede) take, pauses tightened + 1.059x tempo.
Writes mix_full.wav (voice + sound design) and mix_voice.wav (voice only), 40.000 s."""
import subprocess
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
A7 = ROOT / "assets" / "v7"
SR = 48000
DUR = 40.0
N = int(SR * DUR)
V0 = 1.05
rng = np.random.default_rng(3)
t_all = np.arange(N) / SR


def lp(x, fc):
    """one-pole low-pass (forward+backward for zero phase)"""
    a = np.exp(-2 * np.pi * fc / SR)
    from scipy.signal import lfilter
    y = lfilter([1 - a], [1, -a], x)
    return lfilter([1 - a], [1, -a], y[::-1])[::-1]


def bp(x, lo, hi):
    return lp(x, hi) - lp(x, lo)


import json as _json
_AN = np.array(_json.load(open(A7 / "timemap.json")))


def nt(t_old):
    """original visual timeline -> new voice timeline"""
    return float(np.interp(t_old, _AN[:, 1], _AN[:, 0]))


def place(buf, sig, t0, gain=1.0, pan=0.0):
    t0 = nt(t0)
    i = int(t0 * SR)
    if i >= N:
        return
    n = min(len(sig), N - i)
    l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    buf[i:i + n, 0] += sig[:n] * gain * l * 1.414
    buf[i:i + n, 1] += sig[:n] * gain * r * 1.414


def thump(f0=58, f1=40, dec=0.11, dur=0.45):
    t = np.arange(int(dur * SR)) / SR
    f = f1 + (f0 - f1) * np.exp(-t / 0.05)
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = (1 - np.exp(-t / 0.004)) * np.exp(-t / dec)
    s = np.sin(ph) * env + 0.35 * np.sin(2 * ph) * env * np.exp(-t / 0.04)
    s += lp(rng.normal(0, 1, len(t)), 180) * env * 0.6
    return s


def heartbeat():
    a = thump()
    b = thump(52, 38, 0.13) * 0.72
    out = np.zeros(int(0.9 * SR))
    out[:len(a)] += a
    out[int(0.29 * SR):int(0.29 * SR) + len(b)] += b
    return out


def impact(dur=3.2):
    t = np.arange(int(dur * SR)) / SR
    f = 30 + 42 * np.exp(-t / 0.18)
    ph = 2 * np.pi * np.cumsum(f) / SR
    env = (1 - np.exp(-t / 0.006)) * np.exp(-t / 0.9)
    s = np.sin(ph) * env
    nz = lp(rng.normal(0, 1, len(t)), 320) * np.exp(-t / 0.35) * 0.9
    tail = lp(rng.normal(0, 1, len(t)), 900) * np.exp(-t / 1.4) * 0.05
    return s + nz + tail


def whoosh(dur=0.7, peak=0.6, lo=300, hi=3200):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = rng.normal(0, 1, n)
    y = bp(x, lo, hi)
    env = np.where(t < dur * peak, (t / (dur * peak)) ** 2.2, np.exp(-(t - dur * peak) / (dur * 0.18)))
    return y * env


def riser(dur=1.4):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = bp(rng.normal(0, 1, n), 500, 5000)
    return y * (t / dur) ** 3


def pad_track():
    """slow ambient bed: D-minor colour, lifting to F-major at the door of light"""
    out = np.zeros((N, 2))
    sec = [  # (start, end, freqs, level)
        (nt(2.3), nt(31.6), [73.42, 110.0, 146.83, 174.61, 220.0], 1.0),
        (nt(31.0), 40.0, [87.31, 130.81, 174.61, 220.0, 261.63, 349.23], 1.0),
    ]
    for s0, s1, fr, lv in sec:
        i0, i1 = int(s0 * SR), int(s1 * SR)
        t = np.arange(i1 - i0) / SR
        fade = np.minimum(1, t / 1.6) * np.minimum(1, (t[::-1]) / 1.4)
        for k, f in enumerate(fr):
            for det, pan in ((-0.22, -0.6), (0.22, 0.6)):
                lfo = 0.6 + 0.4 * np.sin(2 * np.pi * (0.05 + 0.013 * k) * t + k)
                s = np.sin(2 * np.pi * (f + det) * t + k * 1.3) * lfo / (1 + k * 0.55)
                out[i0:i1, 0] += s * fade * np.sqrt(0.5 * (1 - pan))
                out[i0:i1, 1] += s * fade * np.sqrt(0.5 * (1 + pan))
    # dynamic shape: swell at "يا أهل النخوة" and the door, settle at the end
    shape = np.interp(t_all, [nt(x) for x in [0, 2.3, 8, 14.6, 15.8, 24.0, 25.0, 31.0, 33.0, 35.3, 38.5, 40.0]],
                      [0, 0.55, 0.65, 0.75, 0.45, 0.8, 1.0, 0.75, 1.1, 1.0, 0.85, 0.0])
    out *= shape[:, None]
    # shimmer for the light
    i0 = int(nt(32.7) * SR)
    t = np.arange(N - i0) / SR
    sh = sum(np.sin(2 * np.pi * f * t + p) for f, p in ((1046.5, 0), (1318.5, 1), (1568.0, 2))) / 3
    sh *= np.minimum(1, t / 1.2) * np.exp(-t / 3.0) * (0.6 + 0.4 * np.sin(2 * np.pi * 5.2 * t))
    out[i0:, 0] += sh * 0.10
    out[i0:, 1] += sh * 0.10
    return out


def main():
    # the user's Gemini clip, untouched except for tightened silences (no stretch, no pitch change)
    v = np.fromfile(A7 / "voice_nostretch.raw", np.float32).astype(np.float64).reshape(-1, 2)
    voice = np.zeros((N, 2))
    i = int(V0 * SR)
    n = min(len(v), N - i)
    voice[i:i + n] = v[:n]

    fx = np.zeros((N, 2))
    hb = heartbeat()
    for t0, g in ((0.0, 1.0), (0.98, 0.55), (14.62, 0.8)):
        place(fx, hb, t0, g)
    for t0, g in ((2.40, 0.85), (14.76, 0.55), (17.97, 0.45), (24.06, 0.75), (35.28, 0.5)):
        place(fx, impact(), t0, g)
    place(fx, riser(1.3), 1.12, 0.10)
    place(fx, riser(1.0), 23.06, 0.08)
    for t0, g, pan in ((3.62, 0.22, -0.4), (8.02, 0.16, 0.5), (10.30, 0.20, 0.7), (11.90, 0.10, -0.3),
                       (12.75, 0.16, 0.2), (15.82, 0.14, -0.5), (17.25, 0.20, 0.3), (19.05, 0.10, 0.0),
                       (24.95, 0.12, -0.2), (27.10, 0.22, 0.0), (31.08, 0.12, 0.3), (34.95, 0.24, 0.0)):
        place(fx, whoosh(), t0 - 0.42, g, pan)
    pad = pad_track()

    # side-chain: duck pad (not the hits) under the voice
    env = np.abs(voice[:, 0])
    k = int(0.08 * SR)
    env = np.convolve(env, np.ones(k) / k, mode="same")
    env = env / (env.max() + 1e-9)
    duck = 1 - 0.55 * np.clip(env * 4, 0, 1)
    pad *= duck[:, None]

    pad *= 0.045
    fx *= 0.32
    full = voice + pad + fx
    # gentle tail fade on everything in the last 0.35 s (voice is already finished)
    fade = np.clip((DUR - t_all) / 0.35, 0, 1)[:, None]
    full *= fade
    for name, sig in (("mix_full_pre", full), ("mix_voice_pre", voice * fade)):
        pk = np.abs(sig).max()
        (sig / max(pk, 1e-9) * 0.89).astype(np.float32).tofile(A7 / f"{name}.raw")
        src = ["-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", str(A7 / f"{name}.raw")]
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *src, "-af",
                            "loudnorm=I=-14:TP=-1.5:LRA=20:print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True)
        js = _json.loads(r.stderr[r.stderr.rindex("{"):r.stderr.rindex("}") + 1])
        gain = -14.0 - float(js["input_i"])
        peak = float(js["input_tp"]) + gain
        if peak > -1.0:                                   # never clip: lower gain instead of limiting
            gain -= peak + 1.0
        subprocess.run(["ffmpeg", "-v", "error", "-y", *src, "-af", f"volume={gain:.3f}dB", "-t", f"{DUR:.3f}",
                        "-c:a", "pcm_s24le", str(A7 / (name.replace("_pre", "") + ".wav"))], check=True)
    print("audio ok")


if __name__ == "__main__":
    main()

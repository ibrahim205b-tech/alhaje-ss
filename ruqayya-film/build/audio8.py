"""v8 documentary sound: the original narration untouched and dominant, a soft room tone,
a restrained pad (D-minor colour, opening to F-major with the tree at 31.87), two quiet
low impacts (the turn "لكن المرض رجع" and the hug), air only on the two light-leak cuts,
and a faint riser into the end card. All synthesised here, no stock.
Writes output/v8/mix_v8.wav (full) and output/v8/mix_v8_voice.wav (voice only), 40.000 s."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio7 as a7  # noqa: E402  (reuse the synthesis voices; their own timemap is NOT used here)

ROOT = Path(__file__).resolve().parent.parent
A7 = ROOT / "assets" / "v7"
OUT = ROOT / "output" / "v8"
SR, DUR, V0 = 48000, 40.0, 1.05
N = int(SR * DUR)
t_all = np.arange(N) / SR
rng = np.random.default_rng(8)


def place(buf, sig, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR)
    n = min(len(sig), N - i)
    l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    buf[i:i + n, 0] += sig[:n] * gain * l * 1.414
    buf[i:i + n, 1] += sig[:n] * gain * r * 1.414


def pad_track():
    out = np.zeros((N, 2))
    for s0, s1, fr in ((0.0, 32.4, [73.42, 110.0, 146.83, 174.61, 220.0]),
                       (31.6, DUR, [87.31, 130.81, 174.61, 220.0, 261.63])):
        i0, i1 = int(s0 * SR), int(s1 * SR)
        t = np.arange(i1 - i0) / SR
        fade = np.minimum(1, t / 1.4) * np.minimum(1, t[::-1] / 0.9)
        for k, f in enumerate(fr):
            for det, pan in ((-0.2, -0.55), (0.2, 0.55)):
                lfo = 0.65 + 0.35 * np.sin(2 * np.pi * (0.045 + 0.011 * k) * t + k)
                s = np.sin(2 * np.pi * (f + det) * t + k * 1.3) * lfo / (1 + k * 0.6)
                out[i0:i1, 0] += s * fade * np.sqrt(0.5 * (1 - pan))
                out[i0:i1, 1] += s * fade * np.sqrt(0.5 * (1 + pan))
    shape = np.interp(t_all, [0, 0.6, 8, 14.6, 15.2, 21.4, 23.5, 27.8, 31.9, 34, 38.2, 40],
                      [0.25, 0.5, 0.6, 0.7, 0.4, 0.55, 0.85, 0.7, 0.9, 1.0, 0.8, 0.0])
    return out * shape[:, None]


def room_tone():
    x = np.stack([a7.lp(rng.normal(0, 1, N), 700), a7.lp(rng.normal(0, 1, N), 700)], 1)
    return x / np.abs(x).max()


def loud(sig, path):
    pk = np.abs(sig).max()
    raw = OUT / (path.stem + ".raw")
    (sig / max(pk, 1e-9) * 0.89).astype(np.float32).tofile(raw)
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
    v = np.fromfile(A7 / "voice_nostretch.raw", np.float32).astype(np.float64).reshape(-1, 2)
    voice = np.zeros((N, 2))
    i = int(V0 * SR)
    n = min(len(v), N - i)
    voice[i:i + n] = v[:n]

    fx = np.zeros((N, 2))
    place(fx, a7.heartbeat(), 0.0, 0.55)                    # one soft beat under the first frame
    place(fx, a7.impact(), 14.80, 0.55)                      # "لكن المرض رجع"
    place(fx, a7.impact(), 21.50, 0.38)                      # the hug
    place(fx, a7.whoosh(0.8, 0.6, 250, 2600), 2.26 - 0.48, 0.12, -0.3)   # light-leak cuts only
    place(fx, a7.whoosh(0.9, 0.6, 250, 2600), 31.87 - 0.54, 0.12, 0.3)
    place(fx, a7.riser(1.2), 34.8, 0.06)

    pad = pad_track()
    env = np.convolve(np.abs(voice[:, 0]), np.ones(int(0.08 * SR)) / int(0.08 * SR), mode="same")
    env /= env.max() + 1e-9
    pad *= (1 - 0.6 * np.clip(env * 4, 0, 1))[:, None]

    full = voice + pad * 0.038 + fx * 0.30 + room_tone() * 0.004
    fade = (np.clip((DUR - t_all) / 0.55, 0, 1) * np.clip(t_all / 0.02, 0, 1))[:, None]
    loud(full * fade, OUT / "mix_v8.wav")
    loud(voice * fade, OUT / "mix_v8_voice.wav")


if __name__ == "__main__":
    main()

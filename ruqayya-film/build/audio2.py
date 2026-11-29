"""Sound for film v2 — the user's own voice-over is the MASTER track.

The voice file is placed unmodified (no cuts, no tempo, no EQ). Everything
else — score, ambience, timeline — is built around its measured timing.
Word timings come from a word-level transcription of that file.
"""
import json
import subprocess
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parent.parent
AUD = ROOT / "assets" / "audio"
WORK = AUD / "work2"
WORK.mkdir(parents=True, exist_ok=True)
SR = 48000
OFF = 4.30          # a Quranic verse (on screen, silent) opens the film; the voice follows
END_HOLD = 5.4      # the donation screen stays up after the last word
rng = np.random.default_rng(11)

# ---- voice-over timing (seconds in the voice file) -------------------------
SENT = [  # id, start, end, text (display)
    ("S1", 0.30, 6.40, "هل فكّرتَ يوماً أنّ صدقةً صغيرةً منك قد تُحدث تغييراً عظيماً في حياة إنسانٍ آخر؟"),
    ("S2", 7.20, 16.30, "فالصدقة ليست مجرّد مالٍ يُعطى، بل رحمةٌ تُخفّف ألماً، وأملٌ يعيد للحياة معناها، وأجرٌ يرجوه الإنسان من الله."),
    ("S3", 17.20, 26.40, "واليوم هناك فتاةٌ تُدعى رقية، تواجه مرضاً صعباً، وتحتاج إلى فرصةٍ للعلاج، وإلى قلوبٍ تمتدّ إليها بالعطاء."),
    ("S4", 27.40, 34.30, "لا تستصغر ما تقدّمه، فربما كان عطاؤك سبباً في إنقاذ حياة، وإعادة الأمل إلى قلبٍ أنهكه المرض."),
    ("S5", 35.10, 38.90, "ساهموا في علاج رقية، وكونوا جزءاً من رحلتها نحو الأمل."),
    ("S6", 39.40, 42.60, "أرقام التبرع أمامكم، ولا تنسوها من دعائكم."),
]
# phrase-level beats (file seconds): kinetic lines + lower-third captions
BEATS = [
    # id, start, end, text, kind  (kind: K = large kinetic line, C = caption, H = handled by end screen)
    ("b1", 0.30, 3.00, "أنّ صدقةً صغيرةً منك", "K"),
    ("b2", 3.30, 6.40, "قد تُحدث تغييراً عظيماً", "K"),
    ("b3", 7.20, 9.80, "فالصدقة ليست مجرّد مالٍ يُعطى", "K"),
    ("b4", 10.00, 11.80, "بل رحمةٌ تُخفّف ألماً", "K"),
    ("b5", 12.00, 14.00, "وأملٌ يعيد للحياة معناها", "K"),
    ("b6", 14.30, 16.30, "وأجرٌ يرجوه الإنسان من الله", "K"),
    ("c1", 17.20, 19.80, "واليوم هناك فتاةٌ تُدعى رقية،", "C"),
    ("c2", 20.20, 21.60, "تواجه مرضاً صعباً،", "C"),
    ("c3", 21.80, 23.90, "وتحتاج إلى فرصةٍ للعلاج،", "C"),
    ("c4", 24.00, 26.40, "وإلى قلوبٍ تمتدّ إليها بالعطاء.", "C"),
    ("b7", 27.40, 28.70, "لا تستصغر ما تقدّمه", "K"),
    ("c5", 29.20, 31.80, "فربما كان عطاؤك سبباً في إنقاذ حياة،", "C"),
    ("c6", 31.90, 34.30, "وإعادة الأمل إلى قلبٍ أنهكه المرض.", "C"),
    ("c7", 35.10, 36.70, "ساهموا في علاج رقية،", "C"),
    ("b8", 36.80, 38.90, "وكونوا جزءاً من رحلتها نحو الأمل", "K"),
    ("h1", 39.40, 42.60, "أرقام التبرع أمامكم، ولا تنسوها من دعائكم.", "H"),
]
WORDS = {  # anchors the picture cuts on (file seconds)
    "hal": 0.30, "sadaqa": 1.30, "azima": 4.40, "rahma": 10.20, "amal": 12.00, "ajr": 14.30,
    "alyawm": 17.20, "ruqayya": 19.30, "tuwajih": 20.20, "tahtaj": 21.80, "qulub": 24.40,
    "la_tastasghir": 27.40, "faruba": 29.20, "inqath": 30.80, "iada": 31.90, "anhakahu": 33.40,
    "sahimu": 35.10, "kunu": 36.80, "arqam": 39.40, "la_tansawha": 41.10, "end": 42.60,
}

src = AUD / "vo_master_user.mp3"
vo_wav = WORK / "vo_master_48k.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-ar", "48000", "-ac", "2",
                "-c:a", "pcm_f32le", str(vo_wav)], check=True)
sr, v = wavfile.read(vo_wav)
v = v.astype(np.float32)
VO_DUR = len(v) / SR
TOTAL = OFF + VO_DUR + END_HOLD
N = int(TOTAL * SR) + SR
vo = np.zeros((N, 2), np.float32)
i0 = int(OFF * SR)
vo[i0:i0 + len(v)] = v

T = lambda s: round(s + OFF, 3)
timeline = {
    "offset": OFF, "total": round(TOTAL, 3), "vo_end": T(VO_DUR),
    "sentences": [{"id": a, "start": T(b), "end": T(c), "text": d} for a, b, c, d in SENT],
    "beats": [{"id": a, "start": T(b), "end": T(c), "text": d, "kind": k} for a, b, c, d, k in BEATS],
    "anchors": {k: T(s) for k, s in WORDS.items()},
}
(AUD / "timeline2.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=1))
an = timeline["anchors"]
print(f"film {TOTAL:.2f}s · voice {OFF:.2f}–{OFF + VO_DUR:.2f}s")


# ---- instruments (same synthesis as film v1) -------------------------------
def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def lp(x, fc, o=2):
    return signal.sosfilt(signal.butter(o, fc, "low", fs=SR, output="sos"), x, axis=0)


def hp(x, fc, o=2):
    return signal.sosfilt(signal.butter(o, fc, "high", fs=SR, output="sos"), x, axis=0)


def bp(x, lo, hi, o=2):
    return signal.sosfilt(signal.butter(o, [lo, hi], "band", fs=SR, output="sos"), x, axis=0)


def pan(x, p):
    a = (p + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1)


def felt_piano(m, vel=0.5, dur=3.0, tail=4.0):
    f0 = mtof(m)
    L = int((dur + tail) * SR)
    tt = np.arange(L) / SR
    y = np.zeros(L)
    base = np.interp(m, [36, 60, 84], [9.0, 5.5, 2.2])
    for n in range(1, 11):
        fn = n * f0 * np.sqrt(1 + 0.00035 * n * n)
        if fn > 7000:
            break
        y += (1 / n ** 1.45) * (0.55 + 0.45 * vel) ** (n * 0.35) * np.exp(-6.9 * tt / (base / (1 + 0.55 * (n - 1)))) \
            * np.sin(2 * np.pi * fn * tt + rng.uniform(0, 6.28))
    y *= np.minimum(1, tt / 0.007) * np.where(tt < dur, 1.0, np.exp(-(tt - dur) / 0.35))
    h = int(0.03 * SR)
    y[:h] += 0.03 * lp(rng.standard_normal(h) * np.exp(-np.arange(h) / (0.004 * SR)), 1800)
    return (vel * 0.32 * lp(y, 2600 + 1800 * vel)).astype(np.float32)


def strings(m, dur, vel=0.5, attack=1.8, release=2.2, bright=1800):
    L = int((dur + release) * SR)
    tt = np.arange(L) / SR
    out = np.zeros((L, 2))
    for k in range(6):
        vib = 1 + (2 ** (5.5 / 1200) - 1) * np.sin(2 * np.pi * (4.8 + 0.3 * k) * tt + k) * np.minimum(1, tt / 1.5)
        f = mtof(m) * 2 ** ((k - 2.5) * 3.2 / 1200) * vib
        ph = np.cumsum(f) / SR + rng.uniform()
        out += pan(2 * (ph % 1.0) - 1, -0.7 + 1.4 * k / 5)
    out = hp(lp(out, bright, 4), 90)
    env = np.minimum(1, tt / attack) ** 1.6 * np.where(tt < dur, 1.0, np.exp(-(tt - dur) / (release / 3)))
    return (vel * 0.05 * out * env[:, None]).astype(np.float32)


def pulse(vel=0.5):
    L = int(0.9 * SR)
    tt = np.arange(L) / SR
    y = np.sin(2 * np.pi * np.cumsum(46 + 30 * np.exp(-tt / 0.03)) / SR) * np.exp(-tt / 0.22)
    return (vel * 0.5 * y).astype(np.float32)


def add(buf, x, t0, g=1.0, p=0.0):
    i = int(t0 * SR)
    if i >= len(buf):
        return
    if x.ndim == 1:
        x = pan(x, p)
    n = min(len(x), len(buf) - i)
    buf[i:i + n] += g * x[:n]


L_ = int(3.4 * SR)
tt = np.arange(L_) / SR
IR = lp(rng.standard_normal((L_, 2)) * np.exp(-6.9 * tt / 3.4)[:, None], 5500)
IR[:int(0.025 * SR)] = 0
IR /= np.sqrt((IR ** 2).sum(0))


def reverb(x, wet):
    w = np.stack([signal.fftconvolve(x[:, c], IR[:, c])[:len(x)] for c in (0, 1)], 1)
    return (1 - wet) * x + wet * w * 1.2


CH = {"Fmaj9": (41, [57, 60, 64, 67, 72]), "Bbmaj7": (34, [53, 57, 62, 65, 69]), "Dm9": (38, [57, 62, 64, 65, 69]),
      "C": (36, [55, 60, 64, 67, 72]), "Gm": (43, [55, 58, 62, 67, 70]), "A": (45, [57, 61, 64, 69, 73]),
      "F": (41, [57, 60, 65, 69, 72]), "C/E": (40, [55, 60, 64, 67, 72]), "Fadd9": (41, [60, 65, 67, 69, 72])}
piano = np.zeros((N, 2), np.float32)
strs = np.zeros((N, 2), np.float32)
low = np.zeros((N, 2), np.float32)


def arp(ch, t0, length, vel=0.42, step=0.46, pattern=(0, 2, 4, 3), bass=True):
    b, up = CH[ch]
    if bass:
        add(piano, felt_piano(b, vel * 0.95, length + 0.6), t0, 1.0, -0.25)
    k, t = 0, t0 + 0.02
    while t < t0 + length - 0.15:
        add(piano, felt_piano(up[pattern[k % len(pattern)]], vel * (0.85 + 0.15 * rng.random()), step * 2.2), t, 1.0,
            0.25 * np.sin(k))
        k += 1
        t += step * (1 + 0.04 * rng.standard_normal())


def pad(ch, t0, length, vel=0.5, octave=0, attack=1.8, bright=1700):
    b, up = CH[ch]
    for n in (b + 12, up[0] + octave, up[2] + octave, up[3] + octave):
        add(strs, strings(n, length, vel, attack=attack, bright=bright), t0)


S = {s["id"]: s for s in timeline["sentences"]}
# 1. Charity (S1–S2): warm, open — F major colours
# verse: a held low tone and two distant piano notes
add(strs, strings(41, OFF + 0.8, 0.30, attack=2.0, release=2.0, bright=800), 0.1)
add(piano, felt_piano(72, 0.30, 2.5, 5), 0.7, 1.6, 0.3)
add(piano, felt_piano(69, 0.26, 2.5, 5), 2.2, 1.6, -0.2)
t0, t1 = OFF - 0.3, S["S3"]["start"] - 0.4
seq = ["Fmaj9", "Bbmaj7", "Dm9", "C", "Fmaj9", "Bbmaj7"]
span = (t1 - t0) / len(seq)
for i, ch in enumerate(seq):
    arp(ch, t0 + i * span, span, vel=0.36 + 0.02 * i, step=0.5)
pad("Fmaj9", S["S2"]["start"] - 0.6, t1 - S["S2"]["start"] + 0.6, 0.35, attack=2.5, bright=1600)
# 2. Ruqayya (S3): D minor, sparser, colder
t0, t1 = S["S3"]["start"] - 0.4, S["S4"]["start"] - 0.3
span = (t1 - t0) / 4
for i, ch in enumerate(["Dm9", "Bbmaj7", "Gm", "Dm9"]):
    arp(ch, t0 + i * span, span, vel=0.33, step=0.62, pattern=(4, 2, 3, 1), bass=(i % 2 == 0))
pad("Dm9", t0 + 0.5, t1 - t0, 0.38, attack=2.5, bright=1100)
# 3. The ask (S4): strings rise, pulse, tension Gm → A
t0, t1 = S["S4"]["start"] - 0.3, S["S4"]["end"] + 0.3
pad("Gm", t0, (t1 - t0) * 0.55, 0.6, attack=1.2, bright=2000)
pad("A", t0 + (t1 - t0) * 0.5, (t1 - t0) * 0.5, 0.7, attack=1.0, bright=2400)
for k in np.arange(t0 + 0.2, t1 - 0.2, 0.86):
    add(low, pulse(0.45), k)
# 4. Hope (S5): F major opens
t0, t1 = S["S5"]["start"] - 0.25, S["S6"]["start"] - 0.2
span = (t1 - t0) / 2
for i, ch in enumerate(["F", "C/E"]):
    arp(ch, t0 + i * span, span, vel=0.46, step=0.40, pattern=(0, 2, 4, 3, 2, 1))
    pad(ch, t0 + i * span, span + 0.4, 0.5, attack=1.0, bright=2600)
# 5. Donation screen (S6 → end): resolve on Bbmaj7 → Fadd9, long and calm
t0 = S["S6"]["start"] - 0.2
arp("Bbmaj7", t0, 2.6, vel=0.40, step=0.5)
add(piano, felt_piano(41, 0.42, 4.0, 7), t0 + 2.6, 1.0, -0.3)
for j, n in enumerate([60, 65, 67, 72]):
    add(piano, felt_piano(n, 0.34, 4.0, 7), t0 + 2.6 + 0.12 * j, 0.9, 0.1 * j)
pad("Fadd9", t0 + 2.2, TOTAL - t0 - 2.6, 0.45, octave=12, attack=1.0, bright=2600)

music = reverb(piano, 0.38) + reverb(strs, 0.45) + low * 0.7
music = music - 0.5 * bp(music, 1400, 4200)          # room for consonants
fe = int((TOTAL - 0.15) * SR)
music[fe - int(1.6 * SR):fe] *= np.linspace(1, 0, int(1.6 * SR))[:, None]
music[fe:] = 0

# ---- sound design (subtle) --------------------------------------------------
sfx = np.zeros((N, 2), np.float32)


def noise(sec):
    return rng.standard_normal(int(sec * SR)).astype(np.float32)


sfx += lp(np.stack([noise(N / SR), noise(N / SR)], 1)[:N], 500) * 0.005          # room
sh_t = an["azima"] - 0.4                                                           # light bloom shimmer
add(sfx, lp(noise(2.0), 120) * np.exp(-np.linspace(0, 5, int(2.0 * SR))) * 0.25, OFF - 0.35)  # soft low hit as the voice enters
sh = bp(noise(1.6), 3000, 11000) * np.sin(np.linspace(0, np.pi, int(1.6 * SR))) ** 2
add(sfx, sh * 0.02, sh_t, p=0.0)
hs, he = S["S3"]["start"] + 2.8, S["S4"]["end"]                                   # hospital air
hn = int((he - hs) * SR)
th = np.arange(hn) / SR
air = bp(np.stack([noise(he - hs), noise(he - hs)], 1)[:hn], 150, 1200) * 0.006
hum = (np.sin(2 * np.pi * 100 * th) + 0.4 * np.sin(2 * np.pi * 200 * th)) * 0.0016
env = np.minimum(1, np.minimum(th / 0.8, (he - hs - th) / 0.8))
add(sfx, (air + hum[:, None]) * env[:, None], hs)
for k in ("ruqayya", "tuwajih", "tahtaj", "qulub", "faruba", "iada", "sahimu"):   # soft air on cuts
    x = bp(noise(0.5), 300, 3000)
    add(sfx, x * np.sin(np.linspace(0, np.pi, len(x))) ** 2 * 0.025, an[k] - 0.3)

# ---- mix: strong duck under the voice, master -------------------------------
e = np.convolve(np.abs(vo[:, 0]), np.ones(int(0.08 * SR)) / int(0.08 * SR), "same")
e /= e.max() + 1e-9
dec = 48
ed = e[::dec]
g = np.zeros_like(ed)
a1, r1 = np.exp(-dec / (0.03 * SR)), np.exp(-dec / (0.45 * SR))
cur = 0.0
for i, x in enumerate(ed):
    cur = a1 * cur + (1 - a1) * x if x > cur else r1 * cur + (1 - r1) * x
    g[i] = cur
duck = 1 - 0.75 * np.clip(np.repeat(g, dec)[:N] * 3, 0, 1)
mix = vo + music * 0.40 * duck[:, None] + sfx
mix = hp(mix, 25).astype(np.float32)[: int(TOTAL * SR)]
for nm, x in (("stem_voice", vo), ("stem_music", music * 0.40 * duck[:, None]), ("stem_sfx", sfx)):
    wavfile.write(WORK / f"{nm}.wav", SR, x[: int(TOTAL * SR)].astype(np.float32))
pre = WORK / "mix_pre.wav"
wavfile.write(pre, SR, (mix / np.abs(mix).max() * 0.8).astype(np.float32))
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(pre), "-af", "loudnorm=I=-14:TP=-1.0:LRA=9:print_format=json",
                    "-f", "null", "-"], capture_output=True, text=True).stderr
js = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(pre), "-af",
                f"loudnorm=I=-14:TP=-1.0:LRA=9:measured_I={js['input_i']}:measured_TP={js['input_tp']}:"
                f"measured_LRA={js['input_lra']}:measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true,"
                "aresample=48000", "-c:a", "pcm_s24le", str(AUD / "final_mix2.wav")], check=True)
print("mix ->", AUD / "final_mix2.wav")

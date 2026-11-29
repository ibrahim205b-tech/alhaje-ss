"""Arabic typography showcase — rendered with the exact pipeline the film uses
(Pillow + libraqm/HarfBuzz shaping, the font files in assets/fonts).

    python3 build/type_showcase.py  ->  output/typography/*.png + .pdf
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
FD = ROOT / "assets" / "fonts"
PH = ROOT / "assets" / "photos"
OUT = ROOT / "output" / "typography"
OUT.mkdir(parents=True, exist_ok=True)

NAVY_C = np.array([22, 46, 88], np.float32)
NAVY_E = np.array([6, 12, 26], np.float32)
GOLD = (214, 186, 128)
WHITE = (247, 244, 238)
MUTED = (160, 170, 190)
LBL = "IBMPlexSansArabic"   # labels

P1, P2, P3, P4 = "الصدقة حياة وأمل", "رحمةٌ تُخفّف ألماً", "رقية تستحق فرصة للحياة", "كونوا سبباً في إعادة الأمل"

# name, family/style, source, shaping, mobile, cinematic, recommended use, weights, (headline w, body w)
FONTS = [
    ("Markazi Text", "Editorial Naskh (transitional) · variable 400–700", "Google Fonts · OFL", 5, 4, 5,
     "Emotional statements · cinematic headlines", [("Regular", "MarkaziText-VF.ttf", 400), ("Medium", "MarkaziText-VF.ttf", 500),
                                                    ("SemiBold", "MarkaziText-VF.ttf", 600), ("Bold", "MarkaziText-VF.ttf", 700)], (3, 1)),
    ("IBM Plex Sans Arabic", "Humanist sans · 5 static weights", "Google Fonts · OFL", 5, 5, 4,
     "Subtitles · information · appeal screen", [("Light", "IBMPlexSansArabic-Light.ttf", None), ("Regular", "IBMPlexSansArabic-Regular.ttf", None),
                                                 ("Medium", "IBMPlexSansArabic-Medium.ttf", None), ("SemiBold", "IBMPlexSansArabic-SemiBold.ttf", None),
                                                 ("Bold", "IBMPlexSansArabic-Bold.ttf", None)], (4, 2)),
    ("Noto Naskh Arabic", "Text Naskh · variable 400–700", "Google Fonts · OFL", 5, 4, 4,
     "Emotional sentences · long subtitles", [("Regular", "NotoNaskhArabic.ttf", 400), ("Medium", "NotoNaskhArabic.ttf", 500),
                                              ("SemiBold", "NotoNaskhArabic.ttf", 600), ("Bold", "NotoNaskhArabic.ttf", 700)], (3, 1)),
    ("Amiri", "Classical Naskh (Bulaq style) · Regular, Bold", "Google Fonts · OFL", 5, 3, 4,
     "Quranic verse · quotations", [("Regular", "Amiri-Regular.ttf", None), ("Bold", "Amiri-Bold.ttf", None)], (1, 0)),
    ("El Messiri", "Modern display Naskh · variable 400–700", "Google Fonts · OFL", 4, 4, 4,
     "Headlines · title cards", [("Regular", "ElMessiri-VF.ttf", 400), ("Medium", "ElMessiri-VF.ttf", 500),
                                 ("SemiBold", "ElMessiri-VF.ttf", 600), ("Bold", "ElMessiri-VF.ttf", 700)], (3, 1)),
    ("Alexandria", "Geometric display sans · variable 100–900", "Google Fonts · OFL", 4, 4, 4,
     "Modern headlines · numbers", [("Light", "Alexandria-VF.ttf", 300), ("Regular", "Alexandria-VF.ttf", 400),
                                    ("Medium", "Alexandria-VF.ttf", 500), ("SemiBold", "Alexandria-VF.ttf", 600),
                                    ("Bold", "Alexandria-VF.ttf", 700)], (3, 1)),
    ("Readex Pro", "Readability sans · variable 160–700", "Google Fonts · OFL", 5, 5, 3,
     "Subtitles · small text", [("Light", "ReadexPro-VF.ttf", 300), ("Regular", "ReadexPro-VF.ttf", 400),
                                ("Medium", "ReadexPro-VF.ttf", 500), ("SemiBold", "ReadexPro-VF.ttf", 600),
                                ("Bold", "ReadexPro-VF.ttf", 700)], (3, 2)),
    ("Noto Sans Arabic", "UI sans · variable 100–900", "Google Fonts · OFL", 5, 5, 3,
     "Subtitles · captions", [("Light", "NotoSansArabic-VF.ttf", 300), ("Regular", "NotoSansArabic-VF.ttf", 400),
                              ("Medium", "NotoSansArabic-VF.ttf", 500), ("SemiBold", "NotoSansArabic-VF.ttf", 600),
                              ("Bold", "NotoSansArabic-VF.ttf", 700)], (4, 2)),
    ("Noto Kufi Arabic", "Kufi sans · variable 100–900", "Google Fonts · OFL", 5, 4, 3,
     "Labels · numbers · short titles", [("Light", "NotoKufiArabic.ttf", 300), ("Regular", "NotoKufiArabic.ttf", 400),
                                         ("Medium", "NotoKufiArabic.ttf", 500), ("SemiBold", "NotoKufiArabic.ttf", 600),
                                         ("Bold", "NotoKufiArabic.ttf", 700)], (4, 1)),
    ("Tajawal", "Low-contrast sans · 7 static weights", "Google Fonts · OFL", 4, 4, 3,
     "Small text (Arabic-Indic digits read poorly)", [("Light", "Tajawal-Light.ttf", None), ("Regular", "Tajawal-Regular.ttf", None),
                                                      ("Medium", "Tajawal-Medium.ttf", None), ("Bold", "Tajawal-Bold.ttf", None),
                                                      ("ExtraBold", "Tajawal-ExtraBold.ttf", None)], (3, 2)),
    ("Almarai", "Sans · 4 static weights", "Google Fonts · OFL", 4, 5, 3,
     "Subtitles · UI text", [("Light", "Almarai-Light.ttf", None), ("Regular", "Almarai-Regular.ttf", None),
                             ("Bold", "Almarai-Bold.ttf", None), ("ExtraBold", "Almarai-ExtraBold.ttf", None)], (2, 1)),
    ("Cairo", "Contemporary Kufi sans · variable 200–1000", "Google Fonts · OFL", 4, 4, 2,
     "UI text — overused in social templates", [("Light", "Cairo.ttf", 300), ("Regular", "Cairo.ttf", 400),
                                                ("SemiBold", "Cairo.ttf", 600), ("Bold", "Cairo.ttf", 700),
                                                ("Black", "Cairo.ttf", 900)], (3, 1)),
    ("Reem Kufi", "Fatimid-style Kufi display · variable 400–700", "Google Fonts · OFL", 4, 3, 3,
     "Short titles only", [("Regular", "ReemKufi.ttf", 400), ("Medium", "ReemKufi.ttf", 500),
                           ("SemiBold", "ReemKufi.ttf", 600), ("Bold", "ReemKufi.ttf", 700)], (3, 0)),
    ("Aref Ruqaa", "Ruqʿa calligraphy · Regular", "Google Fonts · OFL", 4, 3, 4,
     "Her name / signature only", [("Regular", "ArefRuqaa-Regular.ttf", None)], (0, 0)),
    ("Changa", "Condensed display sans · variable 200–800", "Google Fonts · OFL", 4, 3, 2,
     "Not recommended (sport/tech tone)", [("Light", "Changa-VF.ttf", 300), ("Regular", "Changa-VF.ttf", 400),
                                           ("SemiBold", "Changa-VF.ttf", 600), ("Bold", "Changa-VF.ttf", 700)], (3, 1)),
    ("Lalezar", "Heavy display · Regular", "Google Fonts · OFL", 4, 3, 1,
     "Not recommended (playful tone)", [("Regular", "Lalezar-Regular.ttf", None)], (0, 0)),
]

UNAVAILABLE = [
    ("DIN Next Arabic", "Commercial — Monotype. License required."),
    ("GE SS Two", "Commercial. Widely shared unlicensed copies exist — do not use them."),
    ("29LT Bukra", "Commercial — 29Letters (29LT). License required."),
    ("TheSans Arabic", "Commercial — LucasFonts. License required."),
    ("Frutiger Arabic", "Commercial — Linotype / Monotype. License required."),
]


# ---------------------------------------------------------------------------
_fc = {}


def F(file, size, wght=None):
    key = (file, size, wght)
    if key not in _fc:
        f = ImageFont.truetype(str(FD / file), size, layout_engine=ImageFont.Layout.RAQM)
        if wght is not None:
            try:
                axes = f.get_variation_axes()
                vals = []
                for a in axes:
                    nm = a["name"].decode() if isinstance(a["name"], bytes) else str(a["name"])
                    if nm.lower().startswith(("weight", "wght")):
                        vals.append(wght)
                    else:
                        vals.append(a.get("default", a["minimum"]) if "default" in a else a["maximum"])
                f.set_variation_by_axes(vals)
            except Exception as e:   # static font
                pass
        _fc[key] = f
    return _fc[key]


def lbl(w="Regular", size=34):
    return F(f"{LBL}-{w}.ttf", size)


def navy(w, h, cy=0.45):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((x - w / 2) / (w * 0.8)) ** 2 + ((y - h * cy) / (h * 0.7)) ** 2)
    k = np.clip(d, 0, 1)[..., None] ** 1.25
    a = NAVY_C * (1 - k) + NAVY_E * k + np.random.default_rng(2).normal(0, 2.0, (h, w, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")


def txt(img, xy, s, font, fill, anchor="r", rtl=True, shadow=0.0, sb=8):
    d = ImageDraw.Draw(img)
    kw = dict(direction="rtl", language="ar") if rtl else {}
    l, t, r, b = d.textbbox((0, 0), s, font=font, **kw)
    w, h = r - l, b - t
    x, y = xy
    x0 = {"r": x - w, "c": x - w / 2, "l": x}[anchor] - l
    y0 = y - t
    if shadow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((x0, y0 + 3), s, font=font, fill=(0, 0, 0, int(255 * shadow)), **kw)
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(sb)))
    d.text((x0, y0), s, font=font, fill=fill + (255,) if len(fill) == 3 else fill, **kw)
    return w, h


def hline(img, x0, x1, y, col=GOLD, a=110, wdt=2):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).line((x0, y, x1, y), fill=col + (a,), width=wdt)
    img.alpha_composite(lay)


def stars(n):
    return "●" * n + "○" * (5 - n)


def photo_bg(name, w, h, bright, blur=0):
    im = ImageOps.fit(Image.open(PH / name).convert("RGB"), (w, h), Image.LANCZOS)
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    im = Image.blend(Image.new("RGB", (w, h), (0, 0, 0)), im, bright)
    return im.convert("RGBA")


# ---------------------------------------------------------------------------
# the four in-context mockups (rendered at real 1080x1920 phone size)
# ---------------------------------------------------------------------------
def mock_headline(fn):
    _, _, _, _, _, _, _, ws, (hw, bw) = fn
    im = navy(1080, 1920)
    _, f, wv = ws[hw]
    hline(im, 470, 610, 760, a=150)
    txt(im, (540, 820), P1, F(f, 132, wv), WHITE, "c", shadow=0.4)
    txt(im, (540, 1040), "فيلمٌ قصير عن رقية", lbl("Light", 40), MUTED, "c")
    return im


def mock_emotional(fn):
    _, _, _, _, _, _, _, ws, (hw, bw) = fn
    im = photo_bg("door.png", 1080, 1920, 0.38, 6)
    _, f, wv = ws[bw]
    txt(im, (540, 860), P2, F(f, 104, wv), WHITE, "c", shadow=0.6, sb=12)
    return im


def mock_subtitle(fn):
    _, _, _, _, _, _, _, ws, (hw, bw) = fn
    im = photo_bg("corridor.png", 1080, 1920, 0.72)
    grad = Image.new("L", (1, 1920))
    for yy in range(1920):
        grad.putpixel((0, yy), int(255 * max(0, (yy - 1100) / 820) ** 1.4 * 0.75))
    sh = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    sh.putalpha(grad.resize((1080, 1920)))
    im.alpha_composite(sh)
    _, f, wv = ws[min(len(ws) - 1, max(bw, 1 if len(ws) > 2 else bw))]
    txt(im, (540, 1400), P3, F(f, 64, wv), WHITE, "c", shadow=0.85, sb=6)
    return im


def mock_appeal(fn):
    _, _, _, _, _, _, _, ws, (hw, bw) = fn
    im = navy(1080, 1920, 0.4)
    _, f, wv = ws[hw]
    txt(im, (540, 560), "رقية", F("ArefRuqaa-Regular.ttf", 150), GOLD, "c", shadow=0.3)
    txt(im, (540, 830), P4, F(f, 86, wv), WHITE, "c", shadow=0.4)
    d = ImageDraw.Draw(im)
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle((260, 1050, 820, 1150), 50, fill=GOLD + (30,), outline=GOLD + (170,), width=3)
    im.alpha_composite(lay)
    txt(im, (540, 1078), "roqayya.pages.dev", lbl("SemiBold", 44), WHITE, "c", rtl=False)
    _, fb, wb = ws[bw]
    txt(im, (540, 1230), "شارِك القصة، فقد تصل إلى من يستطيع المساعدة", F(fb, 40, wb), MUTED, "c")
    return im


def phone(im, w):
    h = int(w * 16 / 9)
    sm = im.resize((w, h), Image.LANCZOS)
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=255)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(sm, (0, 0), m)
    ImageDraw.Draw(out).rounded_rectangle((0, 0, w - 1, h - 1), 26, outline=(255, 255, 255, 40), width=2)
    return out


# ---------------------------------------------------------------------------
# per-font detail sheet
# ---------------------------------------------------------------------------
def sheet(i, fn):
    name, fam, src, s_sh, s_mob, s_cin, use, ws, (hw, bw) = fn
    W, H = 2160, 2420
    im = navy(W, H, 0.3)
    M = 110
    # header (LTR info block on the left, number on the right)
    txt(im, (M, 95), f"{i:02d}", lbl("Light", 46), GOLD, "l", rtl=False)
    txt(im, (M + 110, 80), name, lbl("SemiBold", 76), WHITE, "l", rtl=False)
    txt(im, (M + 112, 185), fam, lbl("Regular", 36), MUTED, "l", rtl=False)
    txt(im, (M + 112, 238), f"Available locally ✓  ·  usable in the film ✓  ·  {src}", lbl("Regular", 32), GOLD, "l", rtl=False)
    # scores (right)
    rx = W - M
    for k, (lab, v) in enumerate((("Arabic shaping", s_sh), ("Mobile readability", s_mob), ("Cinematic suitability", s_cin))):
        y = 92 + k * 58
        dd = ImageDraw.Draw(im)
        for j in range(5):
            cx = rx - 14 - j * 38
            box = (cx - 13, y + 8, cx + 13, y + 34)
            if 5 - j <= v:
                dd.ellipse(box, fill=GOLD + (255,))
            else:
                dd.ellipse(box, outline=GOLD + (150,), width=3)
        txt(im, (rx - 200, y + 2), lab, lbl("Regular", 32), MUTED, "r", rtl=False)
    txt(im, (rx, 270), f"Best for:  {use}", lbl("Medium", 34), WHITE, "r", rtl=False)
    hline(im, M, W - M, 345, a=90)

    # four phrases, at four sizes / weights
    y = 390
    hwn, hf, hwv = ws[hw]
    bwn, bf, bwv = ws[bw]
    rows = [(P1, hf, hwv, 132, f"{hwn} · 132"), (P2, bf, bwv, 108, f"{bwn} · 108"),
            (P3, hf, hwv, 92, f"{hwn} · 92"), (P4, bf, bwv, 76, f"{bwn} · 76")]
    for s, f, wv, sz, tag in rows:
        _, h = txt(im, (W - M, y), s, F(f, sz, wv), WHITE, "r")
        txt(im, (M, y + 10), tag, lbl("Light", 28), MUTED, "l", rtl=False)
        y += int(sz * 1.75)
    hline(im, M, W - M, y + 5, a=60)
    # weight ramp
    y += 40
    txt(im, (M, y + 8), "Weights", lbl("Regular", 30), MUTED, "l", rtl=False)
    x = W - M
    for wn, f, wv in ws:
        w, _ = txt(im, (x, y), "رقية", F(f, 84, wv), WHITE, "r")
        txt(im, (x - w / 2, y + 140), wn, lbl("Light", 26), MUTED, "c", rtl=False)
        x -= max(w, 150) + 70
    y += 220
    hline(im, M, W - M, y, a=60)
    # in-context mockups
    y += 40
    labels = ["1 · Cinematic headline", "2 · Emotional sentence", "3 · Subtitle on footage", "4 · Appeal screen"]
    mocks = [mock_headline(fn), mock_emotional(fn), mock_subtitle(fn), mock_appeal(fn)]
    pw = 455
    gap = (W - 2 * M - 4 * pw) / 3
    for k, (m, lb) in enumerate(zip(mocks, labels)):
        x0 = int(W - M - pw - k * (pw + gap))
        im.alpha_composite(phone(m, pw), (x0, int(y)))
        txt(im, (x0 + pw / 2, y + pw * 16 / 9 + 22), lb, lbl("Regular", 28), MUTED, "c", rtl=False)
    return im.convert("RGB")


# ---------------------------------------------------------------------------
# overview board
# ---------------------------------------------------------------------------
def overview():
    W = 2160
    rowh = 250
    H = 560 + rowh * len(FONTS) + 120 + 110 * len(UNAVAILABLE) + 140
    im = navy(W, H, 0.15)
    M = 110
    txt(im, (W / 2, 90), "Arabic Typography Showcase", lbl("SemiBold", 70), WHITE, "c", rtl=False)
    txt(im, (W / 2, 190), "Rendered with the film's own pipeline (libraqm shaping) · every font verified on this machine",
        lbl("Light", 34), MUTED, "c", rtl=False)
    txt(im, (W / 2, 260), "مقارنة الخطوط العربية — فيلم رقية", lbl("Medium", 46), GOLD, "c")
    hline(im, M, W - M, 360, a=110)
    txt(im, (M, 400), "Font · shaping / mobile / cinematic", lbl("Regular", 28), MUTED, "l", rtl=False)
    txt(im, (W - M, 400), "رقية تستحق فرصة للحياة", lbl("Regular", 28), MUTED, "r")
    y = 470
    for i, fn in enumerate(FONTS, 1):
        name, fam, src, s1, s2, s3, use, ws, (hw, bw) = fn
        wn, f, wv = ws[hw]
        txt(im, (M, y + 20), f"{i:02d}  {name}", lbl("SemiBold", 40), WHITE, "l", rtl=False)
        txt(im, (M + 72, y + 80), f"{s1} / {s2} / {s3}   ·   {use}", lbl("Light", 28), MUTED, "l", rtl=False)
        txt(im, (M + 72, y + 124), f"{wn} shown  ·  local ✓", lbl("Light", 26), GOLD, "l", rtl=False)
        txt(im, (W - M, y), P3, F(f, 100, wv), WHITE, "r")
        y += rowh
        hline(im, M, W - M, y - 30, a=35)
    y += 30
    txt(im, (M, y), "Requested but NOT available here (commercial licenses)", lbl("SemiBold", 40), GOLD, "l", rtl=False)
    y += 90
    for n, why in UNAVAILABLE:
        txt(im, (M, y), f"×  {n}", lbl("Medium", 36), WHITE, "l", rtl=False)
        txt(im, (M + 520, y + 4), why, lbl("Light", 32), MUTED, "l", rtl=False)
        y += 110
    return im.convert("RGB")


# ---------------------------------------------------------------------------
# recommended system
# ---------------------------------------------------------------------------
def recommendation():
    W, H = 2160, 2200
    im = navy(W, H, 0.35)
    M = 110
    txt(im, (W / 2, 90), "Recommended typography system", lbl("SemiBold", 66), WHITE, "c", rtl=False)
    txt(im, (W / 2, 185), "Markazi Text (emotion)  +  IBM Plex Sans Arabic (information)  +  Aref Ruqaa (her name only)",
        lbl("Light", 34), MUTED, "c", rtl=False)
    hline(im, M, W - M, 270, a=110)
    specs = [
        ("Headline", "Markazi Text SemiBold · 120–150 px · tracking 0 · line-height 1.25 · white #F7F4EE"),
        ("Emotional sentence", "Markazi Text Medium · 96–110 px · centred · soft shadow"),
        ("Subtitle", "IBM Plex Sans Arabic SemiBold · 60–64 px · white, 85% shadow · max 2 lines · lower third"),
        ("Appeal / data", "IBM Plex Sans Arabic Medium · 40–48 px · link in SemiBold"),
        ("Her name", "Aref Ruqaa · gold #D6BA80 · once at the start, once at the end"),
        ("Quranic verse", "Amiri Regular, fully vocalised — never Amiri Quran (mark placement errors seen)"),
        ("Gold", "Hairlines (2 px, 45–60% opacity), her name, the link outline — never on body text"),
        ("Animation", "Fade + 8 px blur-in + 20 px rise over 0.6 s (ease-out); hold ≥ 1.6 s; fade out 0.4 s"),
    ]
    y = 320
    for k, v in specs:
        txt(im, (M, y), k, lbl("SemiBold", 36), GOLD, "l", rtl=False)
        txt(im, (M + 430, y + 2), v, lbl("Regular", 34), WHITE, "l", rtl=False)
        y += 78
    y += 40
    fn = FONTS[0]
    pw = 600
    gap = (W - 2 * M - 3 * pw) / 2
    # three combined mockups
    def combo1():
        m = navy(1080, 1920)
        hline(m, 470, 610, 700, a=150)
        txt(m, (540, 760), P1, F("MarkaziText-VF.ttf", 140, 600), WHITE, "c", shadow=0.4)
        txt(m, (540, 1000), P2, F("MarkaziText-VF.ttf", 96, 500), MUTED, "c")
        return m

    def combo2():
        m = photo_bg("corridor.png", 1080, 1920, 0.7)
        sh = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
        g = Image.linear_gradient("L").resize((1080, 1920))
        sh.putalpha(g.point(lambda v: int(max(0, v - 120) * 1.4)))
        m.alpha_composite(sh)
        txt(m, (540, 1390), P3, F("IBMPlexSansArabic-SemiBold.ttf", 64), WHITE, "c", shadow=0.85, sb=6)
        return m

    def combo3():
        m = navy(1080, 1920, 0.4)
        txt(m, (540, 520), "رقية", F("ArefRuqaa-Regular.ttf", 160), GOLD, "c", shadow=0.3)
        txt(m, (540, 800), P4, F("MarkaziText-VF.ttf", 100, 600), WHITE, "c", shadow=0.4)
        lay = Image.new("RGBA", m.size, (0, 0, 0, 0))
        ImageDraw.Draw(lay).rounded_rectangle((260, 1040, 820, 1140), 50, fill=GOLD + (30,), outline=GOLD + (170,), width=3)
        m.alpha_composite(lay)
        txt(m, (540, 1068), "roqayya.pages.dev", F("IBMPlexSansArabic-SemiBold.ttf", 44), WHITE, "c", rtl=False)
        txt(m, (540, 1220), "شارِك القصة، فقد تصل إلى من يستطيع المساعدة", F("IBMPlexSansArabic-Regular.ttf", 40), MUTED, "c")
        return m

    for k, (mk, lb) in enumerate(((combo1, "Headline + emotion"), (combo2, "Subtitle on footage"), (combo3, "Appeal screen"))):
        x0 = int(W - M - pw - k * (pw + gap))
        im.alpha_composite(phone(mk(), pw), (x0, int(y)))
        txt(im, (x0 + pw / 2, y + pw * 16 / 9 + 24), lb, lbl("Regular", 30), MUTED, "c", rtl=False)
    return im.convert("RGB")


if __name__ == "__main__":
    pages = [overview()]
    pages[0].save(OUT / "00_overview.png")
    rec = recommendation()
    rec.save(OUT / "01_recommendation.png")
    pages.append(rec)
    for i, fn in enumerate(FONTS, 1):
        s = sheet(i, fn)
        s.save(OUT / f"{i + 1:02d}_{fn[0].replace(' ', '')}.png")
        pages.append(s)
        print("  sheet", fn[0])
    pdf = [p.resize((p.width // 2, p.height // 2), Image.LANCZOS) for p in pages]
    pdf[0].save(OUT / "Ruqayya_Arabic_Typography_Showcase.pdf", save_all=True, append_images=pdf[1:], resolution=144)
    print("->", OUT)

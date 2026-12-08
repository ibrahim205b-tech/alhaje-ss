"""Story image: react to Ruqayya's story with an emoji (or a dot) so it reaches more people.
v9 identity (Midnight & Ivory, Alexandria, rose). Only the user's photo and the user's three emojis."""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import film9 as f  # noqa: E402

W, H = f.W, f.H
EMO = f.ROOT / "assets" / "emoji"


def paste_rgba(cv, path, cx, cy, size):
    im = Image.open(path).convert("RGBA")
    s = size / max(im.size)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    rgb, al = a[..., :3], a[..., 3:] / 255
    x0, y0 = int(cx - im.width / 2), int(cy - im.height / 2)
    reg = cv[y0:y0 + im.height, x0:x0 + im.width]
    reg += (rgb - reg) * al


GOLD = np.array((236, 192, 118), np.float32)
PLEX = {"L": "IBMPlexSansArabic-Light.ttf", "R": "IBMPlexSansArabic-Regular.ttf",
        "M": "IBMPlexSansArabic-Medium.ttf", "S": "IBMPlexSansArabic-SemiBold.ttf", "B": "IBMPlexSansArabic-Bold.ttf"}


def plex_font(k, size):
    from PIL import ImageFont
    return ImageFont.truetype(str(f.FONTS / PLEX[k]), size, layout_engine=ImageFont.Layout.RAQM)


def main():
    f.font = plex_font                       # this image: IBM Plex Sans Arabic
    f.glyph.cache_clear()
    f.ROSE = GOLD                            # this image: warm gold accent instead of rose
    f.load()
    # Ruqayya fills the upper half, untouched by the text block
    cv = f.cam(f.G["selfie"], 0.56, 0.56, 1.62)
    g = np.linspace(0, 1, H, dtype=np.float32)
    k = np.clip((g - 0.47) / 0.14, 0, 1) ** 1.2
    cv = cv * (1 - 0.96 * k)[:, None, None] + f.G["INKBG"] * (0.96 * k)[:, None, None]
    cv *= (1 - 0.30 * np.clip(1 - g / 0.10, 0, 1) ** 2)[:, None, None]
    R = W - 160

    y = 2060
    f.hline(cv, R - 110, R, y + 40, f.ROSE, 1.0, th=6)
    f.static_text(cv, "ستوري رقية", "M", 76, R - 150, y, f.ROSE, 1.0, align="right", sh=0.5)
    f.static_text(cv, "تفاعلك يوصّل صوتها", "B", 170, R, y + 140, f.IVORY, 1.0, align="right", sh=0.6)
    f.static_text(cv, "ردّ على الستوري بإيموجي، أو حتى بنقطة", "M", 80, R, y + 410, f.IVORY, 0.95,
                  align="right", sh=0)

    # reaction row (RTL): the user's three emojis, then the dot
    cy, r, gap = 2900, 190, 56
    xs = [R - r - i * (2 * r + gap) for i in range(4)]
    for i, x in enumerate(xs):
        m = f.rrect_mask(W, H, x - r, cy - r, x + r, cy + r, r)
        cv += (f.INK2 * 1.5 - cv) * (m * 0.95)[..., None]
        f.ring(cv, x, cy, r, f.ROSE if i == 3 else f.IVORY, 0.9 if i == 3 else 0.35, th=5)
    for x, name in zip(xs, ("hearteyes", "fire", "cry")):
        paste_rgba(cv, EMO / f"{name}.png", x, cy, 270)
    f.disc(cv, xs[3], cy, 32, f.IVORY, 1.0)
    f.static_text(cv, "نقطة", "M", 56, xs[3], cy + r + 36, f.ROSE, 1.0, sh=0)

    f.static_text(cv, "كل تفاعل يخلّي قصتها توصل لناس أكثر", "M", 70, W / 2, 3300, f.MUTED, 1.0, sh=0)
    f.static_text(cv, "لا تعبر الستوري بدون تفاعل", "S", 110, W / 2, 3480, f.IVORY, 1.0, sh=0)

    rng = np.random.default_rng(6)
    cv += cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7)[..., None] * 2.6
    out = np.clip(cv, 0, 255).astype(np.uint8)
    o = f.OUT / "poster5"
    o.mkdir(parents=True, exist_ok=True)
    Image.fromarray(out).save(o / "Ruqayya_react_story_2160x3840.png", optimize=True)
    Image.fromarray(out).resize((1080, 1920), Image.LANCZOS).save(o / "Ruqayya_react_story_1080x1920.jpg", quality=94)
    print("react ok")


if __name__ == "__main__":
    main()

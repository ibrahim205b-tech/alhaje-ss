"""Cover for the v11 video (five creators), in the film's paper & crimson design.
Her own photo (selfie) in the arch window, the five creators' prints fanned below, the 40-second promise.
Usage: python3 build/cover11.py"""
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import film11 as v  # noqa: E402

f = v.f
W, H = v.W, v.H
CRIM, INKT, WHITE = v.CRIM, v.INKT, v.WHITE


def cover():
    v.load11()
    cv = v.C["paper"].copy()
    # top line: the appeal
    v.pill_text(cv, "رسالة من كربلاء", "S", 70, W / 2, 150, INKT, WHITE)
    # the arch with her photo
    ww, hh = 1500, 1840
    X0, Y0 = (W - ww) // 2, 1010
    a, pad, adv, asc = f.glyph("رقية", "B", 560)
    f.blit(cv, a, int(W / 2 - adv / 2 - pad), int(300 - pad), INKT)
    ph = f.cam(f.G["selfie"], 0.56, 0.50, 1.02, out_w=ww, out_h=hh)
    m = np.maximum(f.rrect_mask(ww, hh, 0, 0, ww, hh * 0.7, ww / 2), f.rrect_mask(ww, hh, 0, hh * 0.3, ww, hh, 40))
    g = np.linspace(0, 1, hh, dtype=np.float32)
    ph *= (1 - 0.55 * np.clip((g - 0.55) / 0.45, 0, 1) ** 1.4)[:, None, None]
    reg = cv[Y0:Y0 + hh, X0:X0 + ww]
    reg += (ph - reg) * m[..., None]
    # the 40-second badge
    bx, by, r = X0 + ww - 60, Y0 + 330, 250
    f.disc(cv, bx, by + 18, r * 1.04, np.zeros(3, np.float32), 0.25, soft=40)
    f.disc(cv, bx, by, r, CRIM, 1.0)
    f.ltr_text(cv, "40", "B", 230, bx, by - 205, WHITE)
    f.static_text(cv, "ثانية", "S", 78, bx, by + 50, WHITE, sh=0)
    v.pill_text(cv, "كربلاء · 21 سنة", "S", 66, X0 + 330, Y0 + 1000, INKT, WHITE)
    # message over the lower photo
    f.static_text(cv, "ممكن تغيّر حياتها", "B", 128, W / 2, Y0 + 1260, WHITE, sh=0.6)
    # five prints fanned along the bottom of the arch
    fan = [(-640, 150, -14), (-320, 45, -7), (0, 0, 0), (320, 45, 7), (640, 150, 14)]
    for j in [0, 4, 1, 3, 2]:
        dx, dy, ang = fan[j]
        img, mm = v.C["pola"][v.FAN_WHO[j]]
        v.sprite(cv, img, mm, W / 2 + dx, 3020 + dy, s=0.68, ang=ang, sh=0.45)
    v.pill_text(cv, "نناشد خمس أصوات تگدر توصل قصتها", "S", 70, W / 2, 3400, CRIM, WHITE)
    names = "  ·  ".join(p["name"].split()[0] for p in v.PEOPLE)
    f.static_text(cv, names, "M", 60, W / 2, 3565, INKT, 0.85, sh=0)
    f.static_text(cv, "لا تخلّونها وحدها · شاهد للنهاية", "M", 56, W / 2, 3680, CRIM, 0.95, sh=0)
    cv *= f.G["VIG"] * 0.5 + 0.5
    return np.clip(cv, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    out = v.OUT
    out.mkdir(parents=True, exist_ok=True)
    im = Image.fromarray(cover())
    im.save(out / "Ruqayya_v11_COVER_2160x3840.png")
    im.resize((1080, 1920), Image.LANCZOS).save(out / "Ruqayya_v11_COVER_1080x1920.jpg", quality=95)
    print("ok")

"""Story image: followers mention Ahmed Husam under Ruqayya's video (crimson/night design, new layout).
Usage: python3 build/tagahmed11.py"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import film11 as v  # noqa: E402
from tagpost11 import dashed_box, card_shadow  # noqa: E402

f = v.f
W, H = v.W, v.H
CRIM, INKT, WHITE, GREY = v.CRIM, v.INKT, v.WHITE, v.GREY
ROSE = (255, 196, 204)
AHMED = 4
HANDLE = "@ahmedhusam2022"


def background():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = (yy / H)[..., None]
    top = np.array([150, 18, 38], np.float32)
    bot = np.array([22, 8, 14], np.float32)
    cv = top * (1 - t) ** 1.3 + bot * (1 - (1 - t) ** 1.3)
    # soft glow behind the portrait
    rr = np.sqrt((xx - W / 2) ** 2 + (yy - 1330) ** 2) / 1100
    cv += (np.array([90, 20, 30], np.float32) * np.clip(1 - rr, 0, 1)[..., None] ** 2)
    cv += np.random.default_rng(7).normal(0, 2.2, (H, W, 1)).astype(np.float32)
    return cv


def story():
    v.load11()
    cv = background()
    v.pill_text(cv, "نداء لأحمد حسام", "S", 66, W / 2, 210, WHITE, CRIM)
    f.static_text(cv, "منشنوا أحمد", "B", 170, W / 2, 380, WHITE, sh=0)
    f.static_text(cv, "تحت فيديو رقية", "B", 130, W / 2, 610, ROSE, sh=0)
    # portrait with pulse rings
    cx, cy, r = W / 2, 1330, 400
    for k, a in ((1, 0.30), (2, 0.18), (3, 0.09)):
        f.ring(cv, cx, cy, r + 70 * k, ROSE, a, th=6)
    f.disc(cv, cx, cy, r + 26, WHITE, 1.0)
    v.avatar(cv, AHMED, cx, cy, r, 1.0)
    # handle pill overlapping the portrait base
    v.pill_text(cv, HANDLE, "B", 92, W / 2, cy + r - 40, CRIM, WHITE, padx=0.7)
    f.static_text(cv, "صوته يوصل لناس هواية…", "M", 76, W / 2, 1930, WHITE, sh=0)
    f.static_text(cv, "ومنشنكم ممكن يخلّيه يشوف قصة رقية", "M", 76, W / 2, 2040, WHITE, sh=0)
    # mock comment card (generic, no platform branding)
    x0, x1, y0, y1 = 170, W - 170, 2230, 2620
    card_shadow(cv, x0, y0, x1, y1, 56, a=0.35)
    v.fill_rrect(cv, x0, y0, x1, y1, 56, WHITE, 1.0)
    f.static_text(cv, "انسخ واكتب بالتعليق:", "M", 56, x1 - 70, y0 + 50, GREY, align="right", sh=0)
    f.disc(cv, x1 - 130, y0 + 245, 62, (225, 220, 214), 1.0)
    f.disc(cv, x1 - 130, y0 + 228, 24, (190, 184, 178), 1.0)
    a, pad, adv, asc = f.glyph(HANDLE, "B", 70)
    hx1 = x1 - 230
    f.blit(cv, a, int(hx1 - adv - pad), int(y0 + 165 - pad), CRIM)
    f.static_text(cv, "شوف قصة رقية وساعدنا نوصّل صوتها", "S", 66, hx1, y0 + 270, INKT, align="right", sh=0)
    # link frame
    v.pill_text(cv, "رابط الفيديو هنا ↓", "S", 60, W / 2, 2730, WHITE, CRIM)
    bx0, by0, bx1, by1 = W / 2 - 760, 2880, W / 2 + 760, 3160
    v.fill_rrect(cv, bx0, by0, bx1, by1, 44, WHITE, 0.10)
    dashed_box(cv, bx0, by0, bx1, by1, ROSE)
    f.static_text(cv, "كل منشن يقرّبها خطوة", "M", 70, W / 2, 3230, WHITE, sh=0)
    f.static_text(cv, "لا تخلّونها وحدها", "B", 96, W / 2, 3330, ROSE, sh=0)
    return np.clip(cv, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    out = v.OUT
    im = Image.fromarray(story())
    im.save(out / "Ruqayya_v11_tag_ahmed_2160x3840.png")
    im.resize((1080, 1920), Image.LANCZOS).save(out / "Ruqayya_v11_tag_ahmed_1080x1920.jpg", quality=95)
    print("ok")

"""v9 cover - same identity as the film (Midnight & Ivory, Alexandria, rose accent).
Uses only the user's own photo (her wrist after treatment); nothing generated or retouched."""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import film9 as f  # noqa: E402

W, H = f.W, f.H


def main():
    f.load()
    cv = f.cam(f.G["wrist"], 0.42, 0.40, 1.10)
    g = np.linspace(0, 1, H, dtype=np.float32)
    # ink rises from the bottom for the title; a light veil at the top
    bot = np.clip((g - 0.48) / 0.40, 0, 1) ** 1.25
    cv = cv * (1 - 0.88 * bot)[:, None, None] + f.INK * (0.88 * bot)[:, None, None]
    cv *= (1 - 0.35 * np.clip(1 - g / 0.18, 0, 1) ** 2)[:, None, None]
    cv *= f.G["VIG"]
    # label
    y = 2560
    f.hline(cv, W - 150 - 120, W - 150, y + 40, f.ROSE, 1.0, th=6)
    f.static_text(cv, "استغاثة إنسانية", "M", 84, W - 150 - 160, y, f.ROSE, 1.0, align="right", sh=0.4)
    # title
    f.static_text(cv, "رقية تستحق", "B", 236, W - 150, y + 190, f.IVORY, 1.0, align="right", sh=0.6)
    f.static_text(cv, "فرصة للحياة", "L", 236, W - 150, y + 190 + 300, f.IVORY, 1.0, align="right", sh=0.6)
    f.vline(cv, W - 100, y + 230, y + 720, f.ROSE, 1.0, th=10)
    f.static_text(cv, "كربلاء · العراق", "M", 66, W - 150, y + 900, f.MUTED, 1.0, align="right", sh=0)
    rng = np.random.default_rng(1)
    cv += cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.7)[..., None] * 3.0
    out = np.clip(cv, 0, 255).astype(np.uint8)
    f.OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(out).save(f.OUT / "RUQAYYA_COVER.png", optimize=True)
    Image.fromarray(out).resize((1080, 1920), Image.LANCZOS).save(f.OUT / "RUQAYYA_COVER_1080x1920.jpg", quality=94)
    print("cover ok")


if __name__ == "__main__":
    main()

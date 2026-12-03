"""v7 prep: person segmentation (MediaPipe selfie-multiclass) -> fg RGBA + inpainted bg plate."""
import sys
from pathlib import Path
import cv2, numpy as np
import mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
ROOT = Path(__file__).resolve().parent.parent
PH = ROOT / "assets" / "photos"; OUT = ROOT / "assets" / "v7"; OUT.mkdir(exist_ok=True)
model = sys.argv[1]
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=mpt.BaseOptions(model_asset_path=model), output_confidence_masks=True))
for name in ["selfie", "hug", "doctor"]:
    bgr = cv2.imread(str(PH / f"{name}.png"))
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    r = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
    bgc = r.confidence_masks[0].numpy_view()
    fg = np.clip(1.0 - bgc, 0, 1)
    fg = cv2.GaussianBlur(fg, (0, 0), 1.2)
    a = (fg * 255).astype(np.uint8)
    cv2.imwrite(str(OUT / f"{name}_fg.png"), np.dstack([bgr, a]))
    hole = (cv2.dilate((fg > 0.25).astype(np.uint8), np.ones((25, 25), np.uint8)) * 255)
    plate = cv2.inpaint(bgr, hole, 12, cv2.INPAINT_TELEA)
    cv2.imwrite(str(OUT / f"{name}_bg.png"), plate)
    print(name, rgb.shape, "fg%", round(float(fg.mean()) * 100, 1))

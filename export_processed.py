"""
Export post-processed LFW images (downscaled to 50x37 + CLAHE) to a sibling
tree at data/lfw_processed/<person>/, and remove original folders of people
who don't pass the min_faces_per_person filter.

One-off utility. Matches the preprocessing in src/dataset.py:load_dataset() but
processes files directly (bypassing fetch_lfw_people, which shuffles images
via RandomState(42) and would break filename <-> image mapping).
"""

import shutil
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from src.dataset import _apply_clahe

MIN_FACES = 70
# sklearn.datasets.fetch_lfw_people default slice_ = (slice(70,195), slice(78,172))
# PIL crop takes (left, upper, right, lower):
CROP_BOX = (78, 70, 172, 195)
# resize=0.4 -> (int(0.4*94), int(0.4*125)) = (37, 50); PIL resize takes (w, h):
RESIZE_WH = (37, 50)

LFW_ROOT = Path("data/lfw_home/lfw_funneled")
OUT_ROOT = Path("data/lfw_processed")


def process_image(jpg_path: Path) -> np.ndarray:
    """Crop, downscale, grayscale - same as sklearn's _load_imgs, returns float in [0, 255]."""
    img = Image.open(jpg_path).crop(CROP_BOX).resize(RESIZE_WH)
    face = np.asarray(img, dtype=np.float32) / 255.0
    face = face.mean(axis=2)  # grayscale in [0, 1]
    return face * 255.0


def main():
    if OUT_ROOT.exists():
        shutil.rmtree(OUT_ROOT)
    OUT_ROOT.mkdir(parents=True, exist_ok=True)

    removed = 0
    for person_dir in sorted(LFW_ROOT.iterdir()):
        if not person_dir.is_dir():
            continue
        files = sorted(person_dir.glob("*.jpg"))
        if len(files) < MIN_FACES:
            shutil.rmtree(person_dir)
            removed += 1
            continue

        pre_clahe = np.stack([process_image(f) for f in files])  # (N, 50, 37)
        processed = _apply_clahe(pre_clahe).astype(np.uint8)

        out_folder = OUT_ROOT / person_dir.name
        out_folder.mkdir(parents=True, exist_ok=True)
        for img, f in zip(processed, files):
            cv2.imwrite(str(out_folder / f"{f.stem}.bmp"), img)

        print(f"  {person_dir.name}: {len(files)} images -> {out_folder}")

    print(f"\nRemoved {removed} unused person folders from {LFW_ROOT}")


if __name__ == "__main__":
    main()

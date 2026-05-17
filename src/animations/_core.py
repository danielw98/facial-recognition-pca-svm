"""
Shared constants, helpers, and render runner for all Manim animation scenes.
"""

import os
import shutil
from pathlib import Path

from manim import *
import numpy as np

# Set MANIM_DEV=1 for fast low-quality renders (854x480 15fps) during development.
# Production builds (train.py / build.py) leave this unset -> high_quality.
DEV_QUALITY = os.environ.get("MANIM_DEV", "0") == "1"

OUT_DIR = Path("web/static/generated/animations")

# Colors (white background palette)
BG      = WHITE
C_GRID  = ManimColor("#94a3b8")
C_AXIS  = ManimColor("#334155")
C_V1    = ManimColor("#dc2626")
C_V2    = ManimColor("#2563eb")
C_TEAL  = ManimColor("#0d9488")
C_INK   = ManimColor("#1e293b")
C_MUTED = ManimColor("#64748b")
C_GREEN = ManimColor("#16a34a")


def _m3(M2):
    out = np.eye(3)
    out[:2, :2] = M2
    return out


def _gray_rgb(arr_f):
    u = (np.clip(arr_f, 0, 1) * 255).astype(np.uint8)
    return np.stack([u, u, u], axis=-1)


def _color_rgb(arr_f):
    return (np.clip(arr_f, 0, 1) * 255).astype(np.uint8)


def render_scene(SceneClass, outname):
    # Short path avoids Windows MAX_PATH issues with Manim's nested media dirs
    tmp = Path("C:/tmp/manim_tmp")
    tmp.mkdir(parents=True, exist_ok=True)

    quality = "low_quality" if DEV_QUALITY else "high_quality"
    with tempconfig({
        "quality":       quality,
        "output_file":   outname,
        "media_dir":     str(tmp),
        "write_to_movie": True,
    }):
        scene = SceneClass()
        scene.render()

    rendered = list(tmp.rglob("*.mp4"))
    if not rendered:
        raise RuntimeError(f"No MP4 found in {tmp} after rendering {outname}")
    dest = OUT_DIR / f"{outname}.mp4"
    dest.unlink(missing_ok=True)
    shutil.move(str(rendered[0]), str(dest))
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"  Saved {dest}")

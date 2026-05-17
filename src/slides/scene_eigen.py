"""
EigenfacesScene - 4x8 grid of the first 32 PCA eigenvectors.

Slides:
  1  title + grid fade-in
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from manim import *
from manim_slides import Slide
import numpy as np
from src.animations._core import BG, C_INK, C_MUTED


class EigenfacesScene(Slide):
    """~13s. First 32 eigenvectors displayed in a 4x8 grid."""

    def construct(self):
        self.camera.background_color = BG

        try:
            import joblib
        except ImportError as e:
            raise RuntimeError(str(e)) from e

        model_path = Path("models/pca_svm_model.pkl")
        if not model_path.exists():
            raise FileNotFoundError(f"Model not found: {model_path}")
        pipeline = joblib.load(str(model_path))
        pca      = pipeline.named_steps["pca"]
        comps    = pca.components_

        def comp_to_rgb(vec):
            face = vec.reshape(50, 37).astype(float)
            vmin, vmax = face.min(), face.max()
            if vmax > vmin:
                face = (face - vmin) / (vmax - vmin)
            u8 = (face * 255).astype(np.uint8)
            return np.stack([u8, u8, u8], axis=-1)

        N_SHOW = 32
        ROWS, COLS = 4, 8
        FACE_H = 1.45

        title = Text("Eigenfaces  (first 32)", font_size=52, color=C_INK)
        title.to_edge(UP, buff=0.3)
        sub = Text("PCA eigenvectors reshaped to 50 x 37 px",
                   font_size=30, color=C_MUTED)
        sub.next_to(title, DOWN, buff=0.1)
        self.play(FadeIn(title), FadeIn(sub), run_time=0.7)

        imgs = Group()
        for i in range(N_SHOW):
            im = ImageMobject(comp_to_rgb(comps[i]))
            im.set_height(FACE_H)
            imgs.add(im)

        imgs.arrange_in_grid(rows=ROWS, cols=COLS, buff=0.12)
        imgs.move_to(DOWN * 0.25)

        self.play(
            LaggedStart(*[FadeIn(im) for im in imgs], lag_ratio=0.07,
                        run_time=4.5),
        )
        self.wait(4.0)

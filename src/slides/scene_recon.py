"""
ReconstructionScene - progressive face reconstruction from k eigenfaces.

Slides:
  1  intro (mean face, k=0, original side-by-side)
  2  k steps animation (k=1..150)
  3  final comparison label
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from manim import *
from manim_slides import Slide
import numpy as np
from src.animations._core import BG, C_INK, C_MUTED, _gray_rgb


class ReconstructionScene(Slide):
    """~22s. Face reconstructed from k=0..150 eigenfaces shown with original."""

    def construct(self):
        self.camera.background_color = BG

        try:
            import joblib
            from src.model import reconstruct_from_pca
            from src.dataset import load_dataset, DATA_HOME
        except ImportError as e:
            raise RuntimeError(f"Cannot import project modules: {e}. "
                               "Run from project root.") from e

        model_path = Path("models/pca_svm_model.pkl")
        if not model_path.exists():
            raise RuntimeError("Model not found. Run python train.py first.")

        model = joblib.load(str(model_path))
        pca   = model.named_steps["pca"]

        _, X_test, _, y_test, target_names, image_shape = load_dataset(
            data_home=DATA_HOME, equalize=True
        )

        bush_cls  = list(target_names).index("George W Bush")
        bush_idxs = np.where(y_test == bush_cls)[0]
        face_flat = X_test[bush_idxs[len(bush_idxs) // 2]]

        k_steps = [0, 1, 2, 4, 6, 10, 15, 22, 35, 50, 75, 100, 130, 150]

        def rec_arr(k):
            if k == 0:
                return pca.mean_.reshape(image_shape)
            return reconstruct_from_pca(model, face_flat[np.newaxis], k, image_shape)[0]

        recs     = {k: _gray_rgb(rec_arr(k)) for k in k_steps}
        orig_rgb = _gray_rgb(face_flat.reshape(image_shape))

        IMG_H   = 3.8
        LEFT_X  = -3.0
        RIGHT_X =  3.0

        def make_img(arr, x_offset):
            img = ImageMobject(arr)
            img.set_height(IMG_H)
            img.move_to(RIGHT * x_offset)
            return img

        cur_img  = make_img(recs[0], LEFT_X)
        orig_img = make_img(orig_rgb, RIGHT_X)

        title    = Text("Progressive Reconstruction from Eigenfaces",
                        font_size=44, color=C_INK).to_edge(UP, buff=0.25)
        orig_lbl = Text("Original", font_size=36, color=C_MUTED)
        orig_lbl.next_to(orig_img, DOWN, buff=0.18)

        k_lbl   = MathTex(r"k = 0", font_size=54, color=C_INK)
        k_lbl.next_to(cur_img, UP, buff=0.18)
        mse_lbl = Text("mean face", font_size=32, color=C_MUTED)
        mse_lbl.next_to(cur_img, DOWN, buff=0.18)

        # ── Slide 1: intro ───────────────────────────────────────────────────
        self.play(Write(title), run_time=0.8)
        self.play(
            FadeIn(cur_img), FadeIn(orig_img),
            FadeIn(orig_lbl), FadeIn(k_lbl), FadeIn(mse_lbl),
            run_time=1.0,
        )
        self.wait(0.8)
        self.next_slide()

        # ── Slide 2: k steps ─────────────────────────────────────────────────
        for k in k_steps[1:]:
            new_img  = make_img(recs[k], LEFT_X)
            new_klbl = MathTex(f"k = {k}", font_size=54, color=C_INK)
            new_klbl.next_to(new_img, UP, buff=0.18)

            rec_f   = recs[k].mean(axis=-1).astype(np.float32) / 255.0
            orig_f  = orig_rgb.mean(axis=-1).astype(np.float32) / 255.0
            mse     = float(np.mean((rec_f - orig_f) ** 2))
            new_mse = Text(f"MSE = {mse:.4f}", font_size=32, color=C_MUTED)
            new_mse.next_to(new_img, DOWN, buff=0.18)

            rt = 0.35 if k < 25 else 0.65

            self.play(
                FadeOut(cur_img,  run_time=rt * 0.4),
                FadeIn(new_img,   run_time=rt * 0.6),
                Transform(k_lbl,  new_klbl),
                Transform(mse_lbl, new_mse),
                run_time=rt,
                rate_func=smooth,
            )
            cur_img = new_img

        self.wait(1.0)
        self.next_slide()

        # ── Slide 3: final label ─────────────────────────────────────────────
        final_lbl = Text("k = 150  vs  original", font_size=40, color=C_INK)
        final_lbl.to_edge(DOWN, buff=0.3)
        self.play(FadeIn(final_lbl), run_time=0.6)
        self.wait(2.5)

from manim import *
import numpy as np
import sys as _sys; from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).parent.parent.parent))
from src.animations._core import BG, C_INK, C_MUTED, _color_rgb


class PreprocessingScene(Scene):
    """
    ~28s. Shows each preprocessing step as an ImageMobject transition,
    ending with a pixel-grid flatten animation (horizontal row).

    Stages:
      1  LFW color original
      2  Grayscale conversion
      3  Downscale to 50x37
      4  CLAHE normalization
      5  Flatten: image moves up, pixel grid flies into horizontal row
    """

    def construct(self):
        self.camera.background_color = BG

        try:
            from sklearn.datasets import fetch_lfw_people
            import cv2
            from src.dataset import _apply_clahe, DATA_HOME
        except ImportError as e:
            raise RuntimeError(str(e)) from e

        lfw_hi = fetch_lfw_people(
            min_faces_per_person=70, resize=1.0,
            color=True, data_home=DATA_HOME,
        )
        bush_cls  = list(lfw_hi.target_names).index("George W Bush")
        bush_idxs = np.where(lfw_hi.target == bush_cls)[0]
        face_color_f = lfw_hi.images[bush_idxs[10]]
        H_hi, W_hi   = face_color_f.shape[:2]

        color_arr  = _color_rgb(face_color_f)
        gray_arr   = color_arr.mean(axis=-1).astype(np.uint8)
        gray_rgb   = np.stack([gray_arr, gray_arr, gray_arr], axis=-1)
        small_gray = cv2.resize(gray_arr, (37, 50))
        small_rgb  = np.stack([small_gray, small_gray, small_gray], axis=-1)
        clahe_arr  = _apply_clahe(small_gray[np.newaxis].astype(np.float32))
        clahe_u8   = np.clip(clahe_arr[0], 0, 255).astype(np.uint8)
        clahe_rgb  = np.stack([clahe_u8, clahe_u8, clahe_u8], axis=-1)

        IMG_H = 4.0

        def make_img(arr):
            img = ImageMobject(arr)
            img.set_height(IMG_H)
            img.move_to(ORIGIN)
            return img

        def stage_label(text, sub=None):
            t = Text(text, font_size=46, color=C_INK).to_edge(UP, buff=0.25)
            if sub:
                s = Text(sub, font_size=32, color=C_MUTED)
                s.next_to(t, DOWN, buff=0.1)
                return VGroup(t, s)
            return t

        # ── Stage 1: color image (0-2.5s) ────────────────────────────────
        self.next_section("color", skip_animations=False)
        img = make_img(color_arr)
        lbl = stage_label("LFW: original color image",
                           f"{W_hi} x {H_hi} px, RGB")
        self.play(FadeIn(img), Write(lbl), run_time=1.0)
        self.wait(1.5)

        # ── Stage 2: grayscale (2.5-5.2s) ────────────────────────────────
        self.next_section("gray", skip_animations=False)
        new_img = make_img(gray_rgb)
        new_lbl = stage_label("Grayscale conversion",
                               f"{W_hi} x {H_hi} px, 1 channel")
        self.play(
            FadeOut(img), FadeIn(new_img),
            ReplacementTransform(lbl, new_lbl),
            run_time=1.2,
        )
        img, lbl = new_img, new_lbl
        self.wait(1.5)

        # ── Stage 3: downscale (5.2-7.9s) ────────────────────────────────
        self.next_section("downscale", skip_animations=False)
        new_img = make_img(small_rgb)
        new_lbl = stage_label("Downscale  50 x 37 px",
                               "resize factor 0.4 (sklearn default)")
        self.play(
            FadeOut(img), FadeIn(new_img),
            ReplacementTransform(lbl, new_lbl),
            run_time=1.2,
        )
        img, lbl = new_img, new_lbl
        self.wait(1.5)

        # ── Stage 4: CLAHE (7.9-10.6s) ───────────────────────────────────
        self.next_section("clahe", skip_animations=False)
        new_img = make_img(clahe_rgb)
        new_lbl = stage_label("CLAHE normalization",
                               "clipLimit=2.0, tileGridSize=(4,4)")
        self.play(
            FadeOut(img), FadeIn(new_img),
            ReplacementTransform(lbl, new_lbl),
            run_time=1.2,
        )
        img, lbl = new_img, new_lbl
        self.wait(1.5)

        # ── Stage 5: flatten (10.6-17.9s) ────────────────────────────────
        self.next_section("flatten", skip_animations=False)
        # Image shrinks up; 10x7 pixel grid appears, then flies to horizontal row.
        new_lbl = stage_label("Flatten to 1D vector",
                               "50 x 37 = 1850 features")
        self.play(
            ReplacementTransform(lbl, new_lbl),
            img.animate.scale(0.75).move_to(UP * 1.2),  # scale + move: 0.8s
            run_time=0.8,
        )
        self.wait(0.4)

        GRID_C, GRID_R = 10, 7   # representative grid: 70 squares total
        SQ = 0.26                 # square side in Manim units
        GRID_CENTER = np.array([0.0, 1.2, 0.0])
        OFFSET = GRID_CENTER + np.array([-(GRID_C - 1) * SQ / 2,
                                          (GRID_R - 1) * SQ / 2, 0.0])

        pixels = VGroup()
        for r in range(GRID_R):
            for c in range(GRID_C):
                py = int(r * 50 / GRID_R)
                px = int(c * 37 / GRID_C)
                bval = int(clahe_u8[py, px])
                hex_c = f"#{bval:02x}{bval:02x}{bval:02x}"
                sq = Square(side_length=SQ, fill_color=hex_c, fill_opacity=1.0,
                             stroke_color=WHITE, stroke_width=0.6)
                sq.move_to(OFFSET + np.array([c * SQ, -r * SQ, 0.0]))
                pixels.add(sq)

        self.play(FadeOut(img), FadeIn(pixels), run_time=0.6)
        self.wait(0.3)

        ROW_Y     = -2.3    # y-position of the horizontal row
        ROW_TOTAL = 9.5     # total row width in Manim units
        N_VIS     = len(pixels)  # 70
        STEP      = ROW_TOTAL / N_VIS
        target_w  = STEP * 0.88  # leave a small gap between pixels

        targets = [
            np.array([-ROW_TOTAL / 2 + (i + 0.5) * STEP, ROW_Y, 0.0])
            for i in range(N_VIS)
        ]

        # Pixel wave: lag_ratio=0.04 creates a left-to-right sweep over run_time=2.8s
        self.play(
            LaggedStart(
                *[pixels[i].animate.move_to(targets[i]).set_width(target_w)
                  for i in range(N_VIS)],
                lag_ratio=0.04,
            ),
            run_time=2.8,
            rate_func=smooth,
        )

        brace = Brace(pixels, direction=DOWN, color=C_MUTED)
        vec_label = MathTex(
            r"\mathbf{x} \in \mathbb{R}^{1850}",
            font_size=44, color=C_INK,
        ).next_to(pixels, RIGHT, buff=0.25)

        self.play(GrowFromCenter(brace), Write(vec_label), run_time=1.0)
        self.wait(2.5)

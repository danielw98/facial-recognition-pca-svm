"""
Slide 02 - Problema (preprocessing pipeline).

Pipeline-ul: imagine color → grayscale → downscale 50x37 → CLAHE → flatten la
vector R^1850. Port complet din src/animations/scene_preproc.py, adaptat pentru
paleta Palette si chrome BasicSlide.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from typing import cast

import numpy as np
from manim import (
    ImageMobject, Text, Tex, MathTex, Matrix, Square, Line, VGroup,
    FadeIn, FadeOut, Write, Transform, ReplacementTransform,
    Succession, AnimationGroup,
    DOWN, LEFT, RIGHT,
)
from src.slides._core import SceneSlide
from src.slides._theme import Palette, Fonts, Sizes, Layout
from src.slides._tex_helpers import tex_safe


class S02Problema(SceneSlide):
    SECTION     = "I  ·  Problema"
    WITH_FOOTER = True

    def construct_content(self):
        # manim-slides issue #540: large single-slide concats blow up av's
        # mux step on Windows. Skipping reverse-video generation halves the
        # I/O the library does on each slide and avoids leaving the output
        # container in a half-baked state across slides. Pair this with the
        # Succession-collapsed add_pixel below (one play() per pixel instead
        # of two) to keep the vectorization sequence as a single user-step.
        self.skip_reversing = True

        # ── 1. Load source data ─────────────────────────────────────────────
        try:
            from sklearn.datasets import fetch_lfw_people
            from sklearn.utils import Bunch
            import cv2
            from src.dataset import _apply_clahe, DATA_HOME
        except ImportError as e:
            raise RuntimeError(str(e)) from e

        # cast to Bunch: the overloaded return is Bunch when return_X_y=False
        # (the default), but pyright cannot pick the right overload here.
        lfw_hi = cast(Bunch, fetch_lfw_people(
            min_faces_per_person=70, resize=1.0,
            color=True, data_home=DATA_HOME,
        ))
        bush_cls     = list(lfw_hi.target_names).index("George W Bush")
        bush_idxs    = np.where(lfw_hi.target == bush_cls)[0]
        face_color_f = lfw_hi.images[bush_idxs[10]]
        H_hi, W_hi   = face_color_f.shape[:2]

        # Convert each stage offline
        def color_rgb(arr_f):
            return (np.clip(arr_f, 0, 1) * 255).astype(np.uint8)

        color_arr  = color_rgb(face_color_f)
        gray_arr   = color_arr.mean(axis=-1).astype(np.uint8)
        gray_rgb   = np.stack([gray_arr, gray_arr, gray_arr], axis=-1)
        small_gray = cv2.resize(gray_arr, (37, 50))
        small_rgb  = np.stack([small_gray, small_gray, small_gray], axis=-1)
        clahe_arr  = _apply_clahe(small_gray[np.newaxis].astype(np.float32))
        clahe_u8   = np.clip(clahe_arr[0], 0, 255).astype(np.uint8)
        clahe_rgb  = np.stack([clahe_u8, clahe_u8, clahe_u8], axis=-1)

        IMG_H = 3.4

        def make_img(arr):
            img = ImageMobject(arr)
            img.set_height(IMG_H)
            img.move_to((0.0, -0.2, 0.0))
            return img

        def stage_label(text, sub=None):
            # Title - LaTeX bold (kerning clean la sizes mari)
            t = Tex(tex_safe(rf"\textbf{{{text}}}"),
                    color=Palette.INK, font_size=44)
            if sub:
                # Subtitle - LaTeX (kerning critic la SMALL pe Pango)
                s = Tex(tex_safe(sub),
                        color=Palette.INK_MUTED, font_size=24)
                s.next_to(t, DOWN, buff=0.12)
                grp = VGroup(t, s)
            else:
                grp = VGroup(t)
            grp.move_to((0.0, Layout.TOP_EDGE - 1.7, 0.0))
            return grp

        # ── Stage 1: color image ────────────────────────────────────────────
        img = make_img(color_arr)
        lbl = stage_label("Imagine LFW (color)", rf"${W_hi} \times {H_hi}$ px, RGB")
        self.play(FadeIn(img), Write(lbl), run_time=1.0)
        self.wait(1.0)
        self.next_slide(notes=(
            "Pipeline de preprocesare - 4 stages. "
            "1) Pornim de la o fotografie color din LFW. "
            "2) Convertim la GRAYSCALE - pentru recunoastere, identitatea NU depinde de culoare. "
            "3) Resize la 50x37 pixeli - rezolutia standard din LFW. "
            "4) CLAHE (Contrast Limited Adaptive Histogram Equalization) - normalizeaza contrast. "
            "Imagini cu iluminari diferite (lumina/umbra) devin comparabile. "
            "PASUL CRITIC (ultimul): VECTORIZARE. Citim pixelii rand cu rand (row-major) -> obtinem un vector x in R^1850. "
            "MATH: 50 x 37 = 1850. "
            "**NON-MATH KEY:** de aici incolo, o fata e UN PUNCT intr-un spatiu cu 1850 dimensiuni. "
            "ANALOGIE: ca cand ai un oras cu 1850 strazi si fiecare fata = locatia unei case in oras. "
            "Tot restul prezentarii e despre ce facem cu acel punct (cum gasim 'orasul vecin' = persoana asemanatoare)."
        ))

        # ── Stage 2: grayscale ──────────────────────────────────────────────
        new_img = make_img(gray_rgb)
        new_lbl = stage_label("Conversie grayscale", rf"${W_hi} \times {H_hi}$ px, 1 canal")
        self.play(
            FadeOut(img), FadeIn(new_img),
            ReplacementTransform(lbl, new_lbl),
            run_time=1.0,
        )
        img, lbl = new_img, new_lbl
        self.wait(0.8)
        self.next_slide()

        # ── Stage 3: downscale ──────────────────────────────────────────────
        # The displayed size shrinks too, so the viewer actually sees the
        # downscaling (instead of just a pixelated version at the same height).
        SMALL_FACTOR = 0.5
        new_img = make_img(small_rgb)
        new_img.scale(SMALL_FACTOR)
        new_lbl = stage_label(r"Reducere la $50 \times 37$ px",
                              "factor 0.4 (sklearn default)")
        self.play(
            FadeOut(img, scale=SMALL_FACTOR),
            FadeIn(new_img),
            ReplacementTransform(lbl, new_lbl),
            run_time=1.0,
        )
        img, lbl = new_img, new_lbl
        self.wait(0.8)
        self.next_slide()

        # ── Stage 4: CLAHE ──────────────────────────────────────────────────
        new_img = make_img(clahe_rgb)
        new_img.scale(SMALL_FACTOR)
        new_lbl = stage_label("Normalizare CLAHE",
                              "clipLimit=2.0, tileGridSize=(4,4)")
        self.play(
            FadeOut(img), FadeIn(new_img),
            ReplacementTransform(lbl, new_lbl),
            run_time=1.0,
        )
        img, lbl = new_img, new_lbl
        self.wait(0.8)
        self.next_slide()

        # ── Stage 5: vectorization (sliding strip + column vector) ─────────
        # Title + sub as single MathTex each (\text{...}) - elimina spacing-ul
        # neuniform pe care il introducea VGroup(Text, MathTex).
        title_grp = MathTex(
            r"\text{Vectorizare in }\, \mathbb{R}^{1850}",
            font_size=44, color=Palette.INK,
        )
        sub_grp = MathTex(
            r"50 \times 37 = 1850 \,\text{ trasaturi}",
            font_size=26, color=Palette.INK_MUTED,
        )
        new_lbl = VGroup(title_grp, sub_grp).arrange(DOWN, buff=0.18)
        new_lbl.move_to((0.0, Layout.TOP_EDGE - 1.7, 0.0))

        # Image: smaller (3.5 height), positioned far left to leave room for
        # the strip view and vector to its right.
        IMG_H_BIG       = 3.5
        img_target_pos  = np.array([-5.0, 0.0, 0.0])
        target_scale    = IMG_H_BIG / img.height

        # Vector: 8 first + vdots + 4 last (13 entries).
        N_FIRST = 8
        N_LAST  = 4
        first_vals = [int(clahe_u8[0, c])  for c in range(N_FIRST)]
        last_vals  = [int(clahe_u8[49, c]) for c in range(37 - N_LAST, 37)]
        matrix_data = (
            [[str(v)] for v in first_vals]
            + [[r"\vdots"]]
            + [[str(v)] for v in last_vals]
        )
        vec_matrix = Matrix(
            matrix_data,
            h_buff=0.6, v_buff=0.55,
            bracket_h_buff=0.10, bracket_v_buff=0.15,
            element_alignment_corner=(0.0, 0.0, 0.0),
        ).scale(0.55)
        for entry in vec_matrix.get_entries():
            entry.set_color(Palette.INK)
        for bracket in vec_matrix.get_brackets():
            bracket.set_color(Palette.INK)
        vec_matrix.move_to((4.7, 0.0, 0.0))

        x_eq = MathTex(r"\mathbf{x} = ",
                       font_size=38, color=Palette.INK)
        x_eq.next_to(vec_matrix, LEFT, buff=0.18)

        x_in = MathTex(r"\mathbf{x} \in \mathbb{R}^{1850}",
                       font_size=32, color=Palette.INK)
        x_in.next_to(vec_matrix, DOWN, buff=0.30)

        entries  = vec_matrix.get_entries()
        brackets_grp = vec_matrix.get_brackets()
        for e in entries:
            e.set_opacity(0)

        # Phase A: title swap + image grow/move
        self.play(
            ReplacementTransform(lbl, new_lbl),
            img.animate.scale(target_scale).move_to(img_target_pos),
            run_time=1.0,
        )
        self.wait(0.2)

        # Pixel-grid overlay aligned with the new image position.
        img_top_y    = img.get_top()[1]
        img_bot_y    = img.get_bottom()[1]
        img_left_x   = img.get_left()[0]
        img_right_x  = img.get_right()[0]
        N_R, N_C     = 50, 37
        px_h_unit    = (img_top_y - img_bot_y) / N_R
        px_w_unit    = (img_right_x - img_left_x) / N_C

        grid = VGroup()
        for i in range(N_R + 1):
            y = img_top_y - i * px_h_unit
            grid.add(Line(
                np.array([img_left_x, y, 0.0]),
                np.array([img_right_x, y, 0.0]),
                stroke_width=0.6, stroke_color=Palette.INK_MUTED,
                stroke_opacity=0.30,
            ))
        for j in range(N_C + 1):
            x = img_left_x + j * px_w_unit
            grid.add(Line(
                np.array([x, img_top_y, 0.0]),
                np.array([x, img_bot_y, 0.0]),
                stroke_width=0.6, stroke_color=Palette.INK_MUTED,
                stroke_opacity=0.30,
            ))

        # Phase B: grid + empty bracket + x_eq fade in
        self.play(
            FadeIn(grid),
            FadeIn(brackets_grp),
            Write(x_eq),
            run_time=0.7,
        )
        self.wait(0.2)

        # ── Strip configuration ────────────────────────────────────────────
        N_STRIP        = 8
        STRIP_CELL_W   = 0.50
        STRIP_SPACING  = STRIP_CELL_W * 1.04   # tight gap between cells
        STRIP_CENTER_X = 0.0
        STRIP_CENTER_Y = 0.0

        def strip_slot_pos(slot_idx):
            """Position of strip cell at slot_idx (0=leftmost, N_STRIP-1=rightmost)."""
            half_w = (N_STRIP - 1) / 2 * STRIP_SPACING
            return np.array([
                STRIP_CENTER_X - half_w + slot_idx * STRIP_SPACING,
                STRIP_CENTER_Y,
                0.0,
            ])

        def pixel_center(r, c):
            return np.array([
                img_left_x + (c + 0.5) * px_w_unit,
                img_top_y  - (r + 0.5) * px_h_unit,
                0.0,
            ])

        # FIFO state for strip
        strip_cells:  list = []
        strip_values: list = []

        def add_pixel(r, c, vector_slot=None, run_time=0.7):
            """Highlight pixel on image -> slide into strip rightmost slot ->
            optionally fill vector slot. Strip behaves as conveyor belt.

            Single play() call (Succession of two phases) - manim-slides
            issue #540 makes large single-slide concats fail on Windows, so
            we keep the partial-movie count as low as possible.
            """
            bval  = int(clahe_u8[r, c])
            hex_c = f"#{bval:02x}{bval:02x}{bval:02x}"

            hl = Square(
                side_length=px_w_unit * 0.95,
                stroke_color=Palette.ACCENT, stroke_width=2.0,
                fill_color=hex_c, fill_opacity=1.0,
            ).move_to(pixel_center(r, c))

            shift_anims: list = []
            # Strip already full: drop oldest at slot 0 with fade
            if len(strip_cells) >= N_STRIP:
                oldest_cell  = strip_cells.pop(0)
                oldest_value = strip_values.pop(0)
                shift_anims.append(
                    FadeOut(oldest_cell,  shift=LEFT * STRIP_SPACING * 0.7)
                )
                shift_anims.append(
                    FadeOut(oldest_value, shift=LEFT * STRIP_SPACING * 0.7)
                )
            # Shift remaining cells left by SPACING (conveyor belt)
            for cell, val in zip(strip_cells, strip_values):
                shift_anims.append(cell.animate.shift(LEFT * STRIP_SPACING))
                shift_anims.append(val.animate.shift(LEFT * STRIP_SPACING))

            # Target for new cell: rightmost slot
            target_pos = strip_slot_pos(N_STRIP - 1)
            final_cell = Square(
                side_length=STRIP_CELL_W,
                fill_color=hex_c, fill_opacity=1.0,
                stroke_color=Palette.ACCENT, stroke_width=1.0,
            ).move_to(target_pos)

            new_value = MathTex(
                str(bval), font_size=18, color=Palette.INK,
            )
            new_value.move_to((
                target_pos[0],
                target_pos[1] - STRIP_CELL_W / 2 - 0.20,
                0.0,
            ))

            vec_anims: list = []
            if vector_slot is not None and 0 <= vector_slot < len(entries):
                vec_anims.append(
                    entries[vector_slot].animate.set_opacity(1.0)
                )

            self.play(
                Succession(
                    FadeIn(hl, scale=1.4, run_time=run_time * 0.25),
                    AnimationGroup(
                        Transform(hl, final_cell),
                        FadeIn(new_value, shift=DOWN * 0.15),
                        *shift_anims,
                        *vec_anims,
                        run_time=run_time * 0.75,
                    ),
                ),
            )
            # hl visually IS the strip cell now; reuse as the cell mobject.
            strip_cells.append(hl)
            strip_values.append(new_value)

        # First N_FIRST pixels: row 0, cols 0..N_FIRST-1 (slow detailed).
        for c in range(N_FIRST):
            add_pixel(0, c, vector_slot=c, run_time=0.7)

        # Vdots reveal in vector.
        self.play(entries[N_FIRST].animate.set_opacity(1.0), run_time=0.45)

        # Middle: 5 sample pixels from interior of image, fast (strip flicker
        # only, no vector slot - vdots already conveys "many in between").
        middle_samples = [(10, 18), (15, 25), (25, 12), (30, 30), (40, 5)]
        for r, c in middle_samples:
            add_pixel(r, c, vector_slot=None, run_time=0.28)

        # Last N_LAST pixels: row 49, last N_LAST cols (medium pace). NB: we
        # used to have next_slide() between the three pixel batches (first /
        # middle / last) as a workaround for manim-slides issue #540 (ffmpeg
        # concat EINVAL on Windows when one slide has too many partial
        # videos). User requested a single continuous step instead; if the
        # render fails on concat, re-introduce the splits or set
        # `self.skip_reversing = True` on the class to dodge the reverse-
        # video step that triggers the bug.
        for i, c in enumerate(range(37 - N_LAST, 37)):
            add_pixel(49, c, vector_slot=N_FIRST + 1 + i, run_time=0.5)

        # Final caption: x in R^1850.
        self.play(Write(x_in), run_time=0.7)
        self.wait(2.0)
        self.next_slide()

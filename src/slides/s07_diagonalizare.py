"""
Slide 07 - Diagonalizarea (A = Q Lambda Q^T).

Port from src/animations/scene_diag.py - the existing animation works well
and is mathematically rigorous. We re-frame it for the slides theme:
- White background -> cream (PAPER)
- Add subtle section indicator chrome
- Wrap as Slide subclass with manim-slides next_slide() between acts

Original scene: src/animations/scene_diag.py (acts: equation, plane, qt, lambda, q, result).
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import numpy as np
from manim import (
    MathTex, Tex, NumberPlane, Arrow, Circle, DashedLine, VGroup,
    Write, FadeIn, FadeOut, Create, GrowArrow, ReplacementTransform,
    LaggedStart, ApplyMatrix, smooth,
    UP, DOWN, LEFT, RIGHT, ORIGIN, UL, UR, DL, DR, GRAY,
)
from src.slides._core import SceneSlide
from src.slides._theme import Palette, Fonts, Sizes
from src.animations._core import _m3


# Bridge between bundle palette and the diag scene's color choices
DIAG_V1   = Palette.ACCENT          # was C_V1 = #dc2626 (red); we use accent sienna
DIAG_V2   = Palette.INK             # was C_V2 = #2563eb (blue); we use ink for contrast on cream
DIAG_TEAL = Palette.INK_MUTED       # was C_TEAL = #0d9488 (teal); muted ink works on cream
DIAG_INK  = Palette.INK
DIAG_GRID = Palette.RULE
DIAG_AXIS = Palette.INK_SOFT
DIAG_MUT  = Palette.INK_MUTED


class S07Diagonalizare(SceneSlide):
    SECTION    = None        # full-bleed for the math animation
    WITH_FOOTER = False
    ON_DARK    = False

    def construct_content(self):
        theta     = np.pi / 4
        self._Q   = np.array([[np.cos(theta), -np.sin(theta)],
                               [np.sin(theta),  np.cos(theta)]])
        self._LAM = np.diag([3.0, 2.0])

        self._act_equation()
        self.next_slide(notes=(
            "DIAGONALIZAREA C = Q Lambda Q^T. "
            "**Spectral theorem**: pentru o matrice simetrica, exista o baza ortonormata de VECTORI PROPRII v1, v2... "
            "in care C devine DIAGONALA. "
            "INTUITIE (non-math): cand C apuca un vector propriu v, doar IL INTINDE cu factorul lambda. "
            "Directia NU SE SCHIMBA, doar lungimea. "
            "ANALOGIE: imagineaza C ca o functie care 'lucreaza' pe vectori. Pentru majoritatea vectorilor, ii rasuceste si stira. "
            "Dar exista cateva directii speciale (vectorii proprii) unde NU rasuceste, doar trage in lungime. "
            "MATH: v1 e directia cu lambda=3 (cea mai intinsa). v2 e perpendiculara, lambda=2 (mai putin intinsa). "
            "FORMA MATRICEALA: C = Q * Lambda * Q^T. Q are vectorii proprii pe coloane. Lambda are valorile proprii pe diagonala. "
            "DE CE conteaza? Pentru ca asta e baza PCA-ului. Vectorii proprii = directiile principale de varianta. Vom vedea pe s08."
        ))

        self._act_plane()
        self.next_slide()

        self._act_step(
            label_tex=r"Pas 1: $Q^T$",
            matrix_tex=r"Q^T = \dfrac{1}{\sqrt{2}}\begin{pmatrix}1&1\\-1&1\end{pmatrix}",
            matrix=self._Q.T,
            new_v1=np.array([1, 0, 0]),
            new_v2=np.array([0, 1, 0]),
            v1_anchor=DR, v2_anchor=UL,
        )
        self.next_slide()

        self._act_step(
            label_tex=r"Pas 2: $\Lambda$",
            matrix_tex=r"\Lambda = \begin{pmatrix}3&0\\0&2\end{pmatrix}",
            matrix=self._LAM,
            new_v1=np.array([3, 0, 0]),
            new_v2=np.array([0, 2, 0]),
            v1_anchor=DR, v2_anchor=UL,
        )
        self.next_slide()

        self._act_step(
            label_tex=r"Pas 3: $Q$",
            matrix_tex=r"Q = \dfrac{1}{\sqrt{2}}\begin{pmatrix}1&-1\\1&1\end{pmatrix}",
            matrix=self._Q,
            new_v1=np.array([3 * np.cos(theta), 3 * np.sin(theta), 0]),
            new_v2=np.array([-2 * np.sin(theta), 2 * np.cos(theta), 0]),
            v1_anchor=UR, v2_anchor=UL,
            last_step=True,
        )
        self.next_slide()

        self._act_result()

    # ── act methods ─────────────────────────────────────────────────────────

    def _act_equation(self):
        eq = MathTex(r"C = Q\,\Lambda\,Q^T", font_size=80, color=DIAG_INK)

        mat_C = MathTex(r"C = \begin{pmatrix} 2.5 & 0.5 \\ 0.5 & 2.5 \end{pmatrix}",
                        font_size=36, color=DIAG_INK)
        mat_Q = MathTex(r"Q = \dfrac{1}{\sqrt{2}}\begin{pmatrix} 1 & -1 \\ 1 & 1 \end{pmatrix}",
                        font_size=36, color=DIAG_V2)
        mat_L = MathTex(r"\Lambda = \begin{pmatrix} 3 & 0 \\ 0 & 2 \end{pmatrix}",
                        font_size=36, color=DIAG_TEAL)
        mats = VGroup(mat_C, mat_Q, mat_L).arrange(RIGHT, buff=0.7)
        VGroup(eq, mats).arrange(DOWN, buff=0.55).move_to(ORIGIN)

        self.play(Write(eq), run_time=1.5)
        self.play(LaggedStart(FadeIn(mat_C), FadeIn(mat_Q), FadeIn(mat_L), lag_ratio=0.3),
                  run_time=1.2)
        self.wait(1.5)

        eq_corner = MathTex(r"C = Q\,\Lambda\,Q^T", font_size=44, color=DIAG_INK)
        eq_corner.to_corner(UL, buff=0.5)
        self.play(ReplacementTransform(eq, eq_corner), FadeOut(mats), run_time=0.7)

    def _act_plane(self):
        theta = np.pi / 4
        Q = self._Q

        plane = NumberPlane(
            x_range=[-7, 7, 1], y_range=[-4, 4, 1],
            background_line_style={"stroke_color": DIAG_GRID,
                                   "stroke_width": 1.0, "stroke_opacity": 0.45},
            axis_config={"stroke_color": DIAG_AXIS, "stroke_width": 2.0,
                         "include_numbers": False},
            faded_line_ratio=0,
        )

        v1_end = np.array([np.cos(theta), np.sin(theta), 0])
        v2_end = np.array([-np.sin(theta), np.cos(theta), 0])

        v1 = Arrow(ORIGIN, v1_end, buff=0, color=DIAG_V1, stroke_width=5,
                   max_tip_length_to_length_ratio=0.25)
        v2 = Arrow(ORIGIN, v2_end, buff=0, color=DIAG_V2, stroke_width=5,
                   max_tip_length_to_length_ratio=0.25)
        unit_circle = Circle(radius=1, color=DIAG_TEAL, stroke_width=2.5)

        lbl1 = MathTex(r"v_1", font_size=46, color=DIAG_V1).next_to(v1_end, UR, buff=0.12)
        lbl2 = MathTex(r"v_2", font_size=46, color=DIAG_V2).next_to(v2_end, UL, buff=0.12)

        ghost_ax1 = DashedLine(-6 * v1_end, 6 * v1_end, color=GRAY,
                               stroke_width=1.4, dash_length=0.14,
                               dashed_ratio=0.5).set_opacity(0.40)
        ghost_ax2 = DashedLine(-6 * v2_end, 6 * v2_end, color=GRAY,
                               stroke_width=1.4, dash_length=0.14,
                               dashed_ratio=0.5).set_opacity(0.40)
        ghost_v1 = Arrow(ORIGIN, v1_end, buff=0, color=DIAG_V1, stroke_width=2.5,
                         max_tip_length_to_length_ratio=0.25).set_opacity(0.28)
        ghost_v2 = Arrow(ORIGIN, v2_end, buff=0, color=DIAG_V2, stroke_width=2.5,
                         max_tip_length_to_length_ratio=0.25).set_opacity(0.28)
        ghost_circle = Circle(radius=1, color=DIAG_TEAL, stroke_width=1.5).set_opacity(0.28)
        # Split ghosts: extras (axes + circle) fade after Pas 3; the unit
        # eigenvector ghosts survive into _act_result where they are emphasized
        # (opacity 0.28 -> 1.0) as the v_i in Cv_i = lambda_i v_i. Keeping them
        # avoids the disappear-then-reappear-in-different-colors flicker.
        self._ghost_v1 = ghost_v1
        self._ghost_v2 = ghost_v2
        self._ghost_extras = VGroup(ghost_ax1, ghost_ax2, ghost_circle)
        self._ghost = VGroup(self._ghost_extras, ghost_v1, ghost_v2)

        plane.apply_matrix(_m3(Q))
        self._xform = VGroup(plane, v1, v2, unit_circle)
        self._lbl1  = lbl1
        self._lbl2  = lbl2
        self._step_lbl = None

        self.play(FadeIn(self._ghost), FadeIn(plane), run_time=1.0)
        self.play(GrowArrow(v1), GrowArrow(v2), Create(unit_circle),
                  FadeIn(lbl1), FadeIn(lbl2), run_time=1.0)
        self.wait(0.4)

    def _act_step(self, label_tex, matrix_tex, matrix, new_v1, new_v2,
                  v1_anchor, v2_anchor, last_step=False):
        lbl = Tex(label_tex, font_size=38, color=DIAG_INK).to_corner(UR, buff=0.45)
        mat = MathTex(matrix_tex, font_size=32, color=DIAG_MUT)
        mat.next_to(lbl, DOWN, buff=0.18).align_to(lbl, RIGHT)
        step = VGroup(lbl, mat)

        if self._step_lbl is None:
            self.play(FadeIn(step), run_time=0.4)
        else:
            self.play(ReplacementTransform(self._step_lbl, step), run_time=0.4)
        self._step_lbl = step

        self.play(
            ApplyMatrix(_m3(matrix), self._xform),
            self._lbl1.animate.next_to(new_v1, v1_anchor, buff=0.15),
            self._lbl2.animate.next_to(new_v2, v2_anchor, buff=0.15),
            run_time=2.5, rate_func=smooth,
        )

        if last_step:
            # Keep ghost_v1/ghost_v2 alive: they are the unit eigenvectors that
            # _act_result will emphasize. Fade only the axes + reference circle.
            self.play(FadeOut(self._ghost_extras), run_time=0.6)
            self.wait(0.4)
        else:
            self.wait(1.2)

    def _act_result(self):
        result = MathTex(r"C\,v_i = \lambda_i\,v_i", font_size=56, color=DIAG_INK)
        result.to_corner(UR, buff=0.45)

        theta = np.pi / 4

        # Tips of the transformed (scaled) eigenvectors - on the ellipse boundary
        cv1_tip = np.array([ 3 * np.cos(theta),  3 * np.sin(theta), 0])
        cv2_tip = np.array([-2 * np.sin(theta),  2 * np.cos(theta), 0])

        ann1 = MathTex(r"C v_1 = 3 v_1", font_size=36, color=DIAG_V1)
        ann2 = MathTex(r"C v_2 = 2 v_2", font_size=36, color=DIAG_V2)
        # Manual placement gives better control than next_to here.
        ann1.move_to(cv1_tip + np.array([+1.2, +0.15, 0]))
        ann2.move_to(cv2_tip + np.array([+0, +1, 0]))

        # Labels for the unit eigenvectors. The arrows themselves are the
        # ghost_v1/ghost_v2 kept from _act_plane (same colors as the long
        # Cv_i arrows - no color switch). DR / UR keep them clear of the
        # overlapping long-arrow strokes.
        v1_end = np.array([np.cos(theta),  np.sin(theta), 0])
        v2_end = np.array([-np.sin(theta), np.cos(theta), 0])
        lbl_v1 = MathTex(r"v_1", font_size=38, color=DIAG_V1).next_to(v1_end, DR, buff=0.12)
        lbl_v2 = MathTex(r"v_2", font_size=38, color=DIAG_V2).next_to(v2_end, UR, buff=0.25)

        # Fade out the leftover v_1, v_2 labels riding the tips of the long
        # transformed arrows (lbl1/lbl2 from _act_step) - ann1/ann2 take over
        # that role with the more informative Cv_i = lambda_i v_i form.
        self.play(
            ReplacementTransform(self._step_lbl, result),  # type: ignore
            FadeOut(self._lbl1),
            FadeOut(self._lbl2),
            run_time=0.7,
        )
        self.play(Write(ann1), Write(ann2), run_time=1.0)
        # Bring the unit eigenvectors forward (they share direction with the
        # long arrows, so without z-order they get hidden) and emphasize by
        # raising opacity from 0.28 to full.
        self.bring_to_front(self._ghost_v1, self._ghost_v2)
        self.play(
            self._ghost_v1.animate.set_opacity(1.0),
            self._ghost_v2.animate.set_opacity(1.0),
            FadeIn(lbl_v1), FadeIn(lbl_v2),
            run_time=1.0,
        )
        self.wait(2.5)

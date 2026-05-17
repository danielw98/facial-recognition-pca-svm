"""
scene_diag.py - A = Q Lambda Q^T eigendecomposition.

Each act is a separate method and a separate next_section() so you can
skip already-done acts during development:
  set skip_animations=True on any section before the one being edited.

Dev: MANIM_DEV=1 python -m src.animations diag
"""

from manim import *
import numpy as np
import sys as _sys; from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).parent.parent.parent))
from src.animations._core import BG, C_GRID, C_AXIS, C_V1, C_V2, C_TEAL, C_INK, C_MUTED, _m3


class DiagonalizationScene(Scene):
    """
    ~30s.  A = Q L Q^T shown as three sequential linear transformations on a
    NumberPlane. Acts: equation -> plane setup -> Q^T rotate -> Lambda scale ->
    Q rotate back -> result A vi = li vi.
    """

    def construct(self):
        self.camera.background_color = BG

        theta    = np.pi / 4
        self._Q   = np.array([[np.cos(theta), -np.sin(theta)],
                               [np.sin(theta),  np.cos(theta)]])
        self._LAM = np.diag([3.0, 2.0])

        self.next_section("equation", skip_animations=False)
        self._act_equation()

        self.next_section("plane", skip_animations=False)
        self._act_plane()

        self.next_section("qt", skip_animations=False)
        self._act_step(
            label_tex=r"Step 1: $Q^T$",
            matrix_tex=r"Q^T = \dfrac{1}{\sqrt{2}}\begin{pmatrix}1&1\\-1&1\end{pmatrix}",
            matrix=self._Q.T,
            new_v1=np.array([1, 0, 0]),
            new_v2=np.array([0, 1, 0]),
            v1_anchor=DR, v2_anchor=UL,
        )

        self.next_section("lambda", skip_animations=False)
        self._act_step(
            label_tex=r"Step 2: $\Lambda$",
            matrix_tex=r"\Lambda = \begin{pmatrix}3&0\\0&2\end{pmatrix}",
            matrix=self._LAM,
            new_v1=np.array([3, 0, 0]),
            new_v2=np.array([0, 2, 0]),
            v1_anchor=DR, v2_anchor=UL,
        )

        self.next_section("q", skip_animations=False)
        self._act_step(
            label_tex=r"Step 3: $Q$",
            matrix_tex=r"Q = \dfrac{1}{\sqrt{2}}\begin{pmatrix}1&-1\\1&1\end{pmatrix}",
            matrix=self._Q,
            new_v1=np.array([3 * np.cos(theta), 3 * np.sin(theta), 0]),
            new_v2=np.array([-2 * np.sin(theta), 2 * np.cos(theta), 0]),
            v1_anchor=UR, v2_anchor=UL,
            last_step=True,
        )

        self.next_section("result", skip_animations=False)
        self._act_result()

    # ── act methods ────────────────────────────────────────────────────────

    def _act_equation(self):
        """Show A = Q L Q^T with concrete matrices, then shrink to corner."""
        eq = MathTex(r"A = Q\,\Lambda\,Q^T", font_size=80, color=C_INK)

        mat_A = MathTex(
            r"A = \begin{pmatrix} 2.5 & 0.5 \\ 0.5 & 2.5 \end{pmatrix}",
            font_size=36, color=C_INK,
        )
        mat_Q = MathTex(
            r"Q = \dfrac{1}{\sqrt{2}}\begin{pmatrix} 1 & -1 \\ 1 & 1 \end{pmatrix}",
            font_size=36, color=C_V2,
        )
        mat_L = MathTex(
            r"\Lambda = \begin{pmatrix} 3 & 0 \\ 0 & 2 \end{pmatrix}",
            font_size=36, color=C_TEAL,
        )
        mats = VGroup(mat_A, mat_Q, mat_L).arrange(RIGHT, buff=0.7)
        VGroup(eq, mats).arrange(DOWN, buff=0.55).move_to(ORIGIN)

        self.play(Write(eq), run_time=1.5)
        self.play(
            LaggedStart(FadeIn(mat_A), FadeIn(mat_Q), FadeIn(mat_L), lag_ratio=0.3),
            run_time=1.2,
        )
        self.wait(1.8)

        eq_corner = MathTex(r"A = Q\,\Lambda\,Q^T", font_size=48, color=C_INK)
        eq_corner.to_corner(UL, buff=0.4)

        self.play(
            ReplacementTransform(eq, eq_corner),
            FadeOut(mats),
            run_time=0.8,
        )
        return eq_corner

    def _act_plane(self):
        """Build the NumberPlane pre-rotated to eigenvector basis, add v1/v2."""
        theta = np.pi / 4
        Q = self._Q

        plane = NumberPlane(
            x_range=[-7, 7, 1], y_range=[-4, 4, 1],
            background_line_style={
                "stroke_color": C_GRID, "stroke_width": 1.0, "stroke_opacity": 0.45,
            },
            axis_config={
                "stroke_color": C_AXIS, "stroke_width": 2.0, "include_numbers": False,
            },
            faded_line_ratio=0,
        )

        v1_end = np.array([np.cos(theta), np.sin(theta), 0])
        v2_end = np.array([-np.sin(theta), np.cos(theta), 0])

        v1 = Arrow(ORIGIN, v1_end, buff=0, color=C_V1,
                   stroke_width=5, max_tip_length_to_length_ratio=0.25)
        v2 = Arrow(ORIGIN, v2_end, buff=0, color=C_V2,
                   stroke_width=5, max_tip_length_to_length_ratio=0.25)
        unit_circle = Circle(radius=1, color=C_TEAL, stroke_width=2.5)

        lbl1 = MathTex(r"v_1", font_size=46, color=C_V1).next_to(v1_end, UR, buff=0.12)
        lbl2 = MathTex(r"v_2", font_size=46, color=C_V2).next_to(v2_end, UL, buff=0.12)

        # Ghost: original eigenvector directions stay visible at low opacity
        ghost_ax1 = DashedLine(-6 * v1_end, 6 * v1_end, color=GRAY,
                               stroke_width=1.4, dash_length=0.14,
                               dashed_ratio=0.5).set_opacity(0.40)
        ghost_ax2 = DashedLine(-6 * v2_end, 6 * v2_end, color=GRAY,
                               stroke_width=1.4, dash_length=0.14,
                               dashed_ratio=0.5).set_opacity(0.40)
        ghost_v1 = Arrow(ORIGIN, v1_end, buff=0, color=C_V1, stroke_width=2.5,
                         max_tip_length_to_length_ratio=0.25).set_opacity(0.28)
        ghost_v2 = Arrow(ORIGIN, v2_end, buff=0, color=C_V2, stroke_width=2.5,
                         max_tip_length_to_length_ratio=0.25).set_opacity(0.28)
        ghost_circle = Circle(radius=1, color=C_TEAL, stroke_width=1.5).set_opacity(0.28)
        self._ghost = VGroup(ghost_ax1, ghost_ax2, ghost_v1, ghost_v2, ghost_circle)

        # Store for use in subsequent acts
        plane.apply_matrix(_m3(Q))
        self._xform = VGroup(plane, v1, v2, unit_circle)
        self._lbl1  = lbl1
        self._lbl2  = lbl2
        self._step_lbl = None

        self.play(
            FadeIn(self._ghost),
            FadeIn(plane),
            run_time=1.2,
        )
        self.play(
            GrowArrow(v1), GrowArrow(v2),
            Create(unit_circle),
            FadeIn(lbl1), FadeIn(lbl2),
            run_time=1.0,
        )
        self.wait(0.5)

    def _act_step(self, label_tex, matrix_tex, matrix, new_v1, new_v2,
                  v1_anchor, v2_anchor, last_step=False):
        """Apply one matrix factor with a step label in the upper-right corner."""
        lbl  = Tex(label_tex, font_size=38, color=C_INK).to_corner(UR, buff=0.45)
        mat  = MathTex(matrix_tex, font_size=32, color=C_MUTED)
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
            run_time=3.0, rate_func=smooth,
        )

        if last_step:
            # Fade ghost after the final rotation completes
            self.play(FadeOut(self._ghost), run_time=0.8)
            self.wait(0.5)
        else:
            self.wait(2.0)

    def _act_result(self):
        """Final: A vi = li vi annotations on the transformed vectors."""
        result = MathTex(r"A\,v_i = \lambda_i\,v_i", font_size=60, color=C_INK)
        result.to_corner(UR, buff=0.45)

        # Vector midpoints after all three transforms have been applied.
        theta = np.pi / 4
        mid_v1 = np.array([3 * np.cos(theta),  3 * np.sin(theta), 0]) / 2
        mid_v2 = np.array([-2 * np.sin(theta), 2 * np.cos(theta), 0]) / 2

        ann1 = MathTex(r"A v_1 = 3 v_1", font_size=38, color=C_V1)
        ann2 = MathTex(r"A v_2 = 2 v_2", font_size=38, color=C_V2)
        ann1.next_to(mid_v1, DR, buff=0.18)
        ann2.next_to(mid_v2, DL, buff=0.18)

        self.play(ReplacementTransform(self._step_lbl, result), run_time=0.8)
        self.play(Write(ann1), Write(ann2), run_time=1.2)
        self.wait(3.0)

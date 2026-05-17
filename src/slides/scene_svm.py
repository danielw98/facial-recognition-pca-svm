"""
SVMMarginScene - max-margin hyperplane search.

Slides:
  1  data points appear
  2  bad initial separator (theta=0, small margin)
  3  optimization sweep + support vectors
  4  margin annotation 2/||w||
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from manim import *
from manim_slides import Slide
import numpy as np
from src.animations._core import BG, C_GRID, C_INK, C_MUTED, C_TEAL


C_POS = ManimColor("#2563eb")
C_NEG = ManimColor("#f97316")


def _svm_line(ax, theta, c, color, stroke_width=3, dashed=False, L=4.0):
    perp   = np.array([-np.sin(theta), np.cos(theta)])
    center = np.array([ np.cos(theta),  np.sin(theta)]) * c
    p1 = ax.c2p(*(center + L * perp))
    p2 = ax.c2p(*(center - L * perp))
    if dashed:
        return DashedLine(p1, p2, color=color, stroke_width=stroke_width,
                          dash_length=0.22, dashed_ratio=0.5)
    return Line(p1, p2, color=color, stroke_width=stroke_width)


class SVMMarginScene(Slide):
    """~22s. Hyperplane angle driven by ValueTracker; always_redraw keeps lines in sync."""

    def construct(self):
        self.camera.background_color = BG

        rng   = np.random.default_rng(42)
        pts_A = rng.normal([ 1.4,  1.4], 0.45, (20, 2))
        pts_B = rng.normal([-1.4, -1.4], 0.45, (20, 2))

        thetas  = np.linspace(0.05, np.pi - 0.05, 720)
        margins = np.array([
            float((pts_A @ np.array([np.cos(t), np.sin(t)])).min()
                - (pts_B @ np.array([np.cos(t), np.sin(t)])).max())
            for t in thetas
        ])
        idx_opt   = int(np.argmax(margins))
        opt_theta = float(thetas[idx_opt])

        def _b(t):
            w = np.array([np.cos(t), np.sin(t)])
            return float((pts_A @ w).min() + (pts_B @ w).max()) / 2

        def _sA_min(t):
            return float((pts_A @ np.array([np.cos(t), np.sin(t)])).min())

        def _sB_max(t):
            return float((pts_B @ np.array([np.cos(t), np.sin(t)])).max())

        XL = 3.0
        ax = Axes(
            x_range=[-XL, XL, 1], y_range=[-XL, XL, 1],
            x_length=6.5, y_length=6.5,
            axis_config={
                "color": C_GRID, "stroke_width": 1.5,
                "include_tip": True, "tip_length": 0.18,
                "include_ticks": False,
            },
        )

        # ── Slide 1: data ────────────────────────────────────────────────────
        dots_A = VGroup(*[
            Dot(ax.c2p(x, y), color=C_POS, radius=0.07, fill_opacity=0.85)
            for x, y in pts_A
        ])
        dots_B = VGroup(*[
            Dot(ax.c2p(x, y), color=C_NEG, radius=0.07, fill_opacity=0.85)
            for x, y in pts_B
        ])
        lbl_A = MathTex(r"+1", font_size=38, color=C_POS).move_to(ax.c2p( 2.5,  2.1))
        lbl_B = MathTex(r"-1", font_size=38, color=C_NEG).move_to(ax.c2p(-2.5, -2.1))

        self.play(FadeIn(ax), run_time=0.5)
        self.play(
            LaggedStart(*[FadeIn(d) for d in [*dots_A, *dots_B]],
                        lag_ratio=0.035, run_time=1.8),
            FadeIn(lbl_A), FadeIn(lbl_B),
        )
        self.wait(0.4)
        self.next_slide()

        # ── Slide 2: bad separator ───────────────────────────────────────────
        BAD = 0.0
        hp_bad   = _svm_line(ax, BAD, _b(BAD),      C_INK,   3)
        ml_bad_p = _svm_line(ax, BAD, _sA_min(BAD), C_MUTED, 2, dashed=True)
        ml_bad_n = _svm_line(ax, BAD, _sB_max(BAD), C_MUTED, 2, dashed=True)
        corner   = Tex(r"small margin", font_size=32, color=C_MUTED).to_corner(UR, buff=0.5)

        self.play(Create(hp_bad), run_time=0.5)
        self.play(Create(ml_bad_p), Create(ml_bad_n), run_time=0.7)
        self.play(FadeIn(corner), run_time=0.3)
        self.wait(0.9)
        self.next_slide()

        # ── Slide 3: optimization + support vectors ──────────────────────────
        theta_t  = ValueTracker(BAD)
        hp_dyn   = always_redraw(lambda: _svm_line(
            ax, theta_t.get_value(), _b(theta_t.get_value()), C_INK, 3))
        ml_p_dyn = always_redraw(lambda: _svm_line(
            ax, theta_t.get_value(), _sA_min(theta_t.get_value()), C_MUTED, 2, dashed=True))
        ml_n_dyn = always_redraw(lambda: _svm_line(
            ax, theta_t.get_value(), _sB_max(theta_t.get_value()), C_MUTED, 2, dashed=True))

        opt_lbl = Tex(r"maximizing margin\ldots", font_size=32, color=C_INK).to_corner(UR, buff=0.5)

        self.play(
            FadeOut(hp_bad), FadeOut(ml_bad_p), FadeOut(ml_bad_n),
            ReplacementTransform(corner, opt_lbl),
            run_time=0.5,
        )
        self.add(hp_dyn, ml_p_dyn, ml_n_dyn)

        for probe in [np.pi * 0.55, np.pi * 0.28]:
            self.play(theta_t.animate.set_value(probe),
                      run_time=1.0, rate_func=smooth)
            self.wait(0.15)

        self.play(theta_t.animate.set_value(opt_theta),
                  run_time=4.5, rate_func=smooth)
        self.wait(0.7)

        w_opt  = np.array([np.cos(opt_theta), np.sin(opt_theta)])
        sA_opt = pts_A @ w_opt
        sB_opt = pts_B @ w_opt
        tol    = 0.07
        sv_pts = (list(pts_A[sA_opt < sA_opt.min() + tol])
                + list(pts_B[sB_opt > sB_opt.max() - tol]))

        sv_rings = VGroup(*[
            Circle(radius=0.13, color=C_INK, stroke_width=2.5, fill_opacity=0)
            .move_to(ax.c2p(*pt))
            for pt in sv_pts
        ])
        sv_lbl = Tex(r"support vectors", font_size=30, color=C_INK).to_edge(DOWN, buff=0.35)

        self.play(ReplacementTransform(opt_lbl, sv_lbl), run_time=0.3)
        self.play(LaggedStart(*[Create(r) for r in sv_rings],
                              lag_ratio=0.2, run_time=1.2))
        self.wait(0.8)
        self.next_slide()

        # ── Slide 4: margin annotation ───────────────────────────────────────
        perp_dir  = np.array([-np.sin(opt_theta), np.cos(opt_theta)])
        hp_center = _b(opt_theta) * w_opt
        hp_along  = hp_center + 1.1 * perp_dir

        m_half = (_sA_min(opt_theta) - _sB_max(opt_theta)) / 2
        p_neg  = hp_along - m_half * w_opt
        p_pos  = hp_along + m_half * w_opt

        margin_arr = DoubleArrow(
            ax.c2p(*p_neg), ax.c2p(*p_pos),
            color=C_TEAL, stroke_width=2.5, tip_length=0.18, buff=0,
        )
        margin_lbl = MathTex(
            r"\frac{2}{\|\mathbf{w}\|}", font_size=40, color=C_TEAL,
        ).move_to(ax.c2p(*(hp_along - 0.75 * perp_dir)))

        self.play(Create(margin_arr), Write(margin_lbl), run_time=1.5)
        self.wait(2.5)

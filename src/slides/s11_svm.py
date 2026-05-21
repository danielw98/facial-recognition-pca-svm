"""
Slide 11 - SVM: maximizarea marginii.

Idea: nu rotim, nu interpolam. Aratam direct solutia optima sklearn (hard-margin
linear) si banda dintre liniile de margine creste simetric din hiperplan in afara,
pana atinge vectorii suport. Asa marginea apare ca definitie geometrica: cea mai
larga banda care incape intre clase.

Beats:
  Phase 1: data + titlu
  Phase 2: hiperplan optim + w (perpendicular)
  Phase 3: banda creste din hiperplan, valoare numerica counts up 0 -> 2/||w||
  Phase 4: vectori suport - punctele care opresc cresterea benzii
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import numpy as np
from manim import (
    Axes, Dot, Line, DashedLine, Circle, Arrow, VGroup,
    Text, Tex, MathTex, DecimalNumber,
    Create, FadeIn, LaggedStart, ValueTracker, always_redraw,
    rate_functions,
    UP,
)
from src.slides._core import SceneSlide
from src.slides._theme import Palette, Fonts, Sizes
from src.slides._tex_helpers import tex_safe


C_POS = Palette.INK
C_NEG = Palette.ACCENT


class S11SVM(SceneSlide):
    SECTION    = None
    WITH_FOOTER = False
    ON_DARK    = False

    def construct_content(self):
        # --- 1. Data ---
        rng   = np.random.default_rng(42)
        pts_A = rng.normal([ 1.4,  1.4], 0.40, (20, 2))   # +1
        pts_B = rng.normal([-1.4, -1.4], 0.40, (20, 2))   # -1

        # --- 2. Solutia optima (hard-margin) - SV-urile sunt deja la +-1 ---
        from sklearn.svm import SVC
        X = np.vstack([pts_A, pts_B])
        y = np.array([1.0] * len(pts_A) + [-1.0] * len(pts_B))
        clf = SVC(kernel="linear", C=1e6).fit(X, y)
        w = clf.coef_[0]
        b = float(clf.intercept_[0])
        wn = float(np.linalg.norm(w))
        margin_target = 2.0 / wn

        sv_indices = list(clf.support_)
        sv_A_idx = [i for i in sv_indices if i < len(pts_A)]
        sv_B_idx = [i - len(pts_A) for i in sv_indices if i >= len(pts_A)]

        # --- 3. Layout ---
        ax = Axes(
            x_range=[-3, 3, 1], y_range=[-3, 3, 1],
            x_length=5.4, y_length=5.4,
            axis_config={
                "color": Palette.INK_SOFT, "stroke_width": 1.2,
                "include_tip": True, "tip_length": 0.15,
                "include_ticks": False,
            },
        )
        ax.move_to((-3.6, -0.3, 0.0))

        dots_A = VGroup(*[Dot(ax.c2p(x, yy), color=C_POS, radius=0.07,
                              fill_opacity=0.85)
                          for x, yy in pts_A])
        dots_B = VGroup(*[Dot(ax.c2p(x, yy), color=C_NEG, radius=0.07,
                              fill_opacity=0.85)
                          for x, yy in pts_B])

        lbl_A = MathTex(r"+1", font_size=32, color=C_POS).move_to(ax.c2p(2.6, 2.5))
        lbl_B = MathTex(r"-1", font_size=32, color=C_NEG).move_to(ax.c2p(-2.6, -2.5))

        title = Text("Maximizăm\nmarginea.",
                     font=Fonts.SERIF, font_size=Sizes.TITLE - 8,
                     color=Palette.INK, slant="ITALIC", weight="MEDIUM",
                     line_spacing=0.4)
        title.scale(0.85)
        title.move_to((3.2, 2.6, 0.0))

        from manim import LEFT, DOWN
        hp_lbl = Tex(tex_safe(r"\textbf{HIPERPLAN}"),
                     color=Palette.INK_SOFT, font_size=22)
        hp_eq = MathTex(r"w^\top x + b = 0", font_size=34, color=Palette.INK)
        hp_grp = VGroup(hp_lbl, hp_eq).arrange(DOWN, buff=0.18, aligned_edge=LEFT)
        hp_grp.move_to((3.0, 1.3, 0.0))

        margin_lbl = Tex(tex_safe(r"\textbf{MARGINE}"),
                         color=Palette.INK_SOFT, font_size=22)
        margin_eq = MathTex(r"\frac{2}{\|w\|}", font_size=44,
                            color=Palette.ACCENT)
        margin_grp = VGroup(margin_lbl, margin_eq).arrange(DOWN, buff=0.18,
                                                           aligned_edge=LEFT)
        margin_grp.move_to((3.0, -1.9, 0.0))

        margin_val_lbl = Tex(tex_safe(r"\textbf{VALOARE}"),
                             color=Palette.INK_SOFT, font_size=20)
        margin_val = DecimalNumber(0.0, num_decimal_places=2,
                                   font_size=36, color=Palette.INK)
        margin_val_grp = VGroup(margin_val_lbl, margin_val).arrange(
            DOWN, buff=0.05, aligned_edge=LEFT)
        margin_val_grp.move_to((5.6, -1.9, 0.0))

        # OPTIMIZARE block: max 2/||w|| <=> min (1/2)||w||^2 cu constrangere
        opt_lbl = Tex(tex_safe(r"\textbf{OPTIMIZARE}"),
                      color=Palette.INK_SOFT, font_size=22)
        opt_min = MathTex(r"\min_{w,\, b}\; \tfrac{1}{2}\|w\|^2",
                          font_size=30, color=Palette.INK)
        opt_st = MathTex(
            r"\text{s.t.}\; \begin{cases}"
            r" w^\top x_i + b \geq +1, & y_i = +1 \\"
            r" w^\top x_i + b \leq -1, & y_i = -1"
            r" \end{cases}",
            font_size=22, color=Palette.INK)
        opt_eqs = VGroup(opt_min, opt_st).arrange(DOWN, buff=0.20,
                                                   aligned_edge=LEFT)
        opt_grp = VGroup(opt_lbl, opt_eqs).arrange(DOWN, buff=0.18,
                                                   aligned_edge=LEFT)
        opt_grp.move_to((3.2, -0.2, 0.0))

        # --- Phase 1: data + title ---
        self.play(FadeIn(ax), run_time=0.5)
        self.play(LaggedStart(*[FadeIn(d) for d in [*dots_A, *dots_B]],
                              lag_ratio=0.04), run_time=1.5)
        self.play(FadeIn(lbl_A), FadeIn(lbl_B), run_time=0.4)
        self.play(FadeIn(title), run_time=0.5)
        self.next_slide(notes=(
            "SVM in 2D - intuitie. Doua clase: +1 si -1. Vrem o LINIE care le separa. "
            "Dar NU orice linie - aceea care lasa CEA MAI MARE BANDA DE SIGURANTA intre clase. "
            "ANALOGIE non-math: imagineaza o autostrada cu doua trotuare. Vrei sa pictezi linia centrala "
            "astfel incat sa fie cat mai DEPARTE de ambele trotuare. Daca un picaturi mici de vopsea o iau in lateral, "
            "tot raman pe partea corecta a liniei. "
            "MATH: latimea benzii = 2/||w||. Maximizam marginea <=> minimizam (1/2)||w||^2 "
            "cu constrangerile ca toate punctele +1 sa fie pe o parte, -1 pe alta. "
            "VECTORII SUPORT: punctele care 'opresc' banda - cele care ating exact marginea. "
            "Doar ELE determina linia. Restul ar putea sa dispara fara sa schimbe nimic. "
            "ANALOGIE: doar lampile cele mai aproape de marginea autostrazii decid latimea benzii de iluminare; "
            "lampile din departare nu conteaza pentru linia centrala."
        ))

        # --- Phase 2: hiperplan + w arrow ---
        hp = self._make_hyperplane(ax, w, b)
        w_arrow, w_label = self._make_w_arrow(ax, w, b)
        self.play(Create(hp), run_time=0.7)
        self.play(FadeIn(hp_grp), run_time=0.4)
        self.play(Create(w_arrow), FadeIn(w_label), run_time=0.6)
        self.next_slide()

        # --- Phase 3: margin band grows from hyperplane outward ---
        level = ValueTracker(0.0)
        ml_p = always_redraw(
            lambda: self._make_margin_line(ax, w, b, level=level.get_value())
        )
        ml_n = always_redraw(
            lambda: self._make_margin_line(ax, w, b, level=-level.get_value())
        )
        self.add(ml_p, ml_n)
        self.play(FadeIn(margin_grp), FadeIn(margin_val_grp),
                  FadeIn(opt_grp), run_time=0.5)
        self.play(
            level.animate.set_value(1.0),
            margin_val.animate.set_value(margin_target),
            run_time=2.0,
            rate_func=rate_functions.smooth,
        )
        ml_p.clear_updaters()
        ml_n.clear_updaters()
        self.next_slide()

        # --- Phase 4: support vectors ---
        sv_rings = self._sv_rings(ax, sv_A_idx, sv_B_idx, pts_A, pts_B)
        sv_label = Tex(tex_safe(r"\textit{vectori suport}"),
                       color=Palette.ACCENT, font_size=30)
        sv_label.move_to((ax.get_center()[0], -3.05, 0.0))
        self.play(*[Create(r) for r in sv_rings],
                  FadeIn(sv_label, shift=0.1 * UP),
                  run_time=1.0)
        self.wait(2.0)

    # --- Helpers ---

    def _make_hyperplane(self, ax, w, b):
        return self._line_at_level(ax, w, b, level=0.0,
                                    color=Palette.INK,
                                    stroke_width=2.5, dashed=False)

    def _make_margin_line(self, ax, w, b, level):
        return self._line_at_level(ax, w, b, level=level,
                                    color=Palette.INK_SOFT, stroke_width=1.5,
                                    dashed=True)

    def _make_w_arrow(self, ax, w, b):
        """w arrow: perpendicular pe hiperplan, lungime fixa, label langa mijloc."""
        wn = float(np.linalg.norm(w))
        foot = -b * w / (wn ** 2)
        arrow_len = 1.2
        tip = foot + arrow_len * (w / wn)
        arrow = Arrow(
            ax.c2p(*foot), ax.c2p(*tip),
            buff=0, color=Palette.ACCENT, stroke_width=4,
            max_tip_length_to_length_ratio=0.22,
        )
        label = MathTex(r"w", font_size=34, color=Palette.ACCENT)
        perp = np.array([-w[1], w[0]]) / wn
        midpoint = foot + 0.55 * (w / wn)
        label_pos = midpoint + 0.30 * perp
        label.move_to(ax.c2p(*label_pos))
        return arrow, label

    def _sv_rings(self, ax, sv_A_idx, sv_B_idx, pts_A, pts_B):
        rings = []
        for i in sv_A_idx:
            rings.append(Circle(radius=0.13, color=Palette.ACCENT,
                                stroke_width=2.5, fill_opacity=0)
                         .move_to(ax.c2p(*pts_A[i])))
        for i in sv_B_idx:
            rings.append(Circle(radius=0.13, color=Palette.ACCENT,
                                stroke_width=2.5, fill_opacity=0)
                         .move_to(ax.c2p(*pts_B[i])))
        return VGroup(*rings)

    def _line_at_level(self, ax, w, b, level, *, color, stroke_width, dashed):
        """Line {x : w.x + b = level} clipped to the visible axes box [-XL, XL]^2.

        Proper line-box intersection: find where the line crosses each of the 4
        box edges, keep points inside the box. Independent x/y clipping is wrong
        because it moves a point off the line and breaks the slope.
        """
        XL = 3.0
        rhs = level - b
        eps = 1e-9
        pts = []
        if abs(w[1]) > 1e-12:
            for xv in (-XL, XL):
                yv = (rhs - w[0] * xv) / w[1]
                if -XL - eps <= yv <= XL + eps:
                    pts.append((xv, max(-XL, min(XL, yv))))
        if abs(w[0]) > 1e-12:
            for yv in (-XL, XL):
                xv = (rhs - w[1] * yv) / w[0]
                if -XL - eps <= xv <= XL + eps:
                    pts.append((max(-XL, min(XL, xv)), yv))
        uniq = []
        for p in pts:
            if not any(abs(p[0] - q[0]) + abs(p[1] - q[1]) < 1e-6 for q in uniq):
                uniq.append(p)

        if len(uniq) >= 2:
            p1 = ax.c2p(*uniq[0])
            p2 = ax.c2p(*uniq[1])
        else:
            p1 = p2 = ax.c2p(-XL, -XL)

        if dashed:
            return DashedLine(p1, p2, color=color, stroke_width=stroke_width,
                              dash_length=0.18, dashed_ratio=0.5)
        return Line(p1, p2, color=color, stroke_width=stroke_width)

"""
Slide 06 - Centrarea datelor + matricea de covarianță C.

Fata de v01:
- X: d×n (d=1850, n=1217); display 4 rand x 5 col cu vdots/cdots/ddots
- Col. headers x_1..x_n deasupra X
- mu: 4x1 compact + imaginea fetei medii
- X~: aceeasi structura 4x5; rename skipeaza rand/col de puncte
- C: 4x4 compact (d×d); FS_C=26 (mai mare)
- Cov formula: 1/n explicit, 3 termeni + cdots + ultim
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import numpy as np
from manim import (
    Rectangle, Line, MathTex, Text, VGroup, ImageMobject,
    SurroundingRectangle,
    FadeIn, FadeOut, Write, Create, Transform, ReplacementTransform,
    TransformFromCopy, Succession, AnimationGroup,
    LaggedStart,
    UP, DOWN, LEFT, RIGHT,
)
from src.slides._core import SceneSlide
from src.slides._layout import num_badge
from src.slides._theme import Palette, Fonts, Sizes, Layout
from src.slides._tex_helpers import tex_safe
from manim import Tex


# ── Display constants ────────────────────────────────────────────────────────
CELL_W  = 0.50   # cell width for X, mu  (Beats 1-3)
CELL_H  = 0.44   # cell height
FS      = 18     # entry font size for X, mu
FS_C    = 26     # entry font size for C (mai mare pt claritate)
CW4     = 0.44   # cell width in Beat 4
CH4     = 0.40   # cell height in Beat 4

# Display grid: 4 rows (row1, row2, vdots-row, rowd)
#               5 cols (col1, col2, col3, cdots-col, coln)
DATA_ROWS = [0, 1, 3]       # indici rand cu date reale
DATA_COLS = [0, 1, 2, 4]    # indici col cu date reale
ROW_IDX   = {0: "1", 1: "2", 3: "d"}
COL_IDX   = {0: "1", 1: "2", 2: "3", 4: "n"}


class S06FataMedie(SceneSlide):
    SECTION = "II  ·  Reducerea dimensionalității"

    def construct_content(self):
        # manim-slides issue #540: large single-slide concats blow up av's
        # mux step on Windows. Beat 4 here has ~35+ plays (row/col rects +
        # flash pairs + 3 compute_cij + symmetry + fast-fill). Skip reverse
        # video generation to keep av's state clean across slides. The
        # _flash_pair helper below also collapses its two-play FadeIn/FadeOut
        # into one Succession to halve partial-movie count.
        self.skip_reversing = True

        # ── Header ──────────────────────────────────────────────────────────
        badge = num_badge("§ 1")
        badge.move_to((
            Layout.LEFT_EDGE + Layout.MARGIN_X + badge.width / 2,
            Layout.TOP_EDGE - 1.2, 0.0,
        ))
        title = Text(
            "Centrarea datelor și matricea de covarianță.",
            font=Fonts.SERIF, font_size=Sizes.TITLE - 16,
            color=Palette.INK, weight="MEDIUM",
        ).scale(0.85)
        title.next_to(badge, DOWN, buff=0.20).align_to(badge, LEFT)

        self.play(FadeIn(badge), Write(title), run_time=1.2)
        self.next_slide(notes=(
            "Centrarea + matricea de covarianta - primul pas algebric. "
            "Construim matricea X cu fetele pe coloane: 1850 (pixeli) x 1217 (fete). "
            "Scadem media MIU = O SINGURA imagine 'fata medie' (media tuturor fetelor) din fiecare coloana. Obtinem X tilda. "
            "ANALOGIE non-math: imagineaza ca facem o 'fata medie' din toate fetele din album. "
            "Apoi scadem aceasta fata medie din fiecare fata - asa nu vedem 'cat de mult e o fata = fata umana medie', "
            "ci 'cat se ABATE fiecare fata de la medie' - acolo e identitatea. "
            "MATRICEA DE COVARIANTA: C = (1/n) * X_tilda * X_tilda^T. C are dimensiunea 1850 x 1850. "
            "Capteaza CUM VARIAZA TRASATURILE IMPREUNA - daca cand iese nasul, iese si fruntea (sunt corelate). "
            "3 PROPRIETATI CHEIE: simetrica + pozitiv semi-definita => ORTOGONAL DIAGONALIZABILA. "
            "Putem gasi o baza ortonormata in care C devine DIAGONALA. Asta deblocheaza PCA-ul - urmeaza pe s07."
        ))

        # ── Beat 1: X (d x n) ───────────────────────────────────────────────
        X_pos  = (-3.2, 0.1, 0.0)
        X_ROWS = 4
        X_COLS = 5
        X_W    = X_COLS * CELL_W   # 2.50
        X_H    = X_ROWS * CELL_H   # 1.76

        X_entries = [
            [r"x_{11}", r"x_{12}", r"x_{13}", r"\cdots", r"x_{1n}"],
            [r"x_{21}", r"x_{22}", r"x_{23}", r"\cdots", r"x_{2n}"],
            [r"\vdots", r"\vdots", r"\vdots", r"\ddots", r"\vdots"],
            [r"x_{d1}", r"x_{d2}", r"x_{d3}", r"\cdots", r"x_{dn}"],
        ]
        X_block, X_cells, X_texts, X_brackets = self._build_grid(
            X_entries, CELL_W, CELL_H, Palette.INK_MUTED, FS,
        )
        X_block.move_to(X_pos)

        # Col headers x_1..x_n deasupra celulelor
        col_hdrs = VGroup()
        for k, sub in enumerate(["1", "2", "3", r"\cdots", "n"]):
            tex = (r"\cdots" if sub == r"\cdots"
                   else r"x_{" + sub + r"}")
            lbl = MathTex(tex, font_size=17, color=Palette.INK_MUTED)
            cx  = X_pos[0] - X_W / 2 + (k + 0.5) * CELL_W
            cy  = X_pos[1] + X_H / 2 + 0.22
            lbl.move_to((cx, cy, 0.0))
            col_hdrs.add(lbl)

        # "X" label deasupra headers
        X_label = MathTex("X", font_size=34, color=Palette.INK_MUTED)
        X_label.move_to((X_pos[0], X_pos[1] + X_H / 2 + 0.55, 0.0))

        # Note dimensionale sub matrice
        dim_X = MathTex(r"d \times n", font_size=20, color=Palette.INK_SOFT)
        dim_X.next_to(X_block, DOWN, buff=0.22)
        dn_note = MathTex(
            r"d = 1850,\quad n = 1217",
            font_size=19, color=Palette.INK,
        )
        dn_note.next_to(dim_X, DOWN, buff=0.14)
        xi_note = MathTex(r"x_i \in \mathbb{R}^{d},\quad d = h \cdot w",
                          font_size=19, color=Palette.INK_MUTED)
        xi_note.next_to(dn_note, DOWN, buff=0.12)

        # Explicatie dreapta: LaTeX bine randat
        explain = VGroup(
            Text("Fiecare imagine 50×37 px:",
                 font=Fonts.SERIF, font_size=Sizes.BODY - 2,
                 color=Palette.INK_MUTED),
            MathTex(r"x_i \in \mathbb{R}^{1850}",
                    font_size=30, color=Palette.INK_MUTED),
        ).arrange(DOWN, buff=0.20, aligned_edge=LEFT)
        explain.move_to((3.2, 0.2, 0.0))

        self.play(
            Create(X_block), FadeIn(col_hdrs), FadeIn(X_label),
            run_time=1.0,
        )
        self.play(
            FadeIn(dim_X), FadeIn(dn_note), FadeIn(xi_note),
            FadeIn(explain),
            run_time=0.8,
        )
        self.next_slide()

        # ── Beat 2: Mean mu ──────────────────────────────────────────────────
        self.play(FadeOut(explain), run_time=0.35)

        mu_formula = MathTex(
            r"\mu = \frac{1}{n}\sum_{i=1}^{n} x_i",
            font_size=40, color=Palette.INK,
        )
        mu_formula.move_to((3.2, 1.3, 0.0))

        mu_caption = Text(
            "fata medie",
            font=Fonts.SERIF, font_size=Sizes.SUBTITLE - 4,
            color=Palette.INK_MUTED, slant="ITALIC",
        )
        mu_caption.next_to(mu_formula, DOWN, buff=0.20)

        # Vector mu (4x1 compact: mu_1, mu_2, vdots, mu_d)
        mu_entries = [
            [r"\mu_1"],
            [r"\mu_2"],
            [r"\vdots"],
            [r"\mu_d"],
        ]
        mu_block, mu_cells, mu_texts, mu_brackets = self._build_grid(
            mu_entries, CELL_W, CELL_H, Palette.INK_MUTED, FS,
        )
        # Coboram mu_block suficient sub mu_caption (y=-1.3) ca sa nu se suprapuna
        mu_block.move_to((3.0, -1.3, 0.0))
        mu_label = MathTex(r"\mu", font_size=34, color=Palette.INK_MUTED)
        mu_label.next_to(mu_block, UP, buff=0.16)
        mu_dim = MathTex(r"d \times 1", font_size=17, color=Palette.INK_SOFT)
        mu_dim.next_to(mu_block, DOWN, buff=0.12)

        # Imaginea fetei medii (dreapta de mu_block)
        mean_im = self._mean_face_image()
        if mean_im is not None:
            mean_im.set_height(1.40)
            mean_im.next_to(mu_block, RIGHT, buff=0.32)

        self.play(Write(mu_formula), FadeIn(mu_caption), run_time=0.9)
        self.play(
            Create(mu_block), FadeIn(mu_label), FadeIn(mu_dim),
            run_time=0.7,
        )
        if mean_im is not None:
            self.play(FadeIn(mean_im), run_time=0.5)
        self.next_slide()

        # ── Beat 3: Centrare X~ = X - mu ────────────────────────────────────
        self.play(FadeOut(mu_formula), FadeOut(mu_caption), run_time=0.35)
        if mean_im is not None:
            self.play(FadeOut(mean_im), run_time=0.25)

        # Matrix-correct form: mu (d x 1) replicated across n columns via the
        # outer product with the all-ones row 1_n^T (1 x n). Result mu*1_n^T
        # is d x n, matching X's shape, so X - mu*1_n^T is dimensionally
        # legal. The per-entry line below (`tilde{x}_ij = x_ij - mu_i`) is
        # the scalar form of this matrix equation.
        center_formula = MathTex(
            r"\tilde{X} = X - \mu\,\mathbf{1}_n^{\top}",
            font_size=44, color=Palette.INK,
        )
        center_formula.move_to((3.2, 1.3, 0.0))

        # MathTex unic => baseline consistent, fara "salt" vertical
        cc = MathTex(
            r"\tilde{x}_{ij} = x_{ij} - \mu_i \qquad \forall\,i,j",
            font_size=28, color=Palette.INK_MUTED,
        )
        cc.next_to(center_formula, DOWN, buff=0.28)

        self.play(Write(center_formula), FadeIn(cc), run_time=0.8)

        # Rand 0 (rand "1"): 3 stadii secvential la DATA_COLS
        # Renames stay INK_MUTED throughout (no ACCENT recolor) - the Transform
        # animation itself conveys "rename"; orange was visually inconsistent
        # with the rest of the slide which uses calm INK on cream.
        for j in DATA_COLS:
            t0  = X_texts[0][j]
            ri  = ROW_IDX[0]   # "1"
            ci  = COL_IDX[j]
            inter = MathTex(
                r"x_{" + ri + ci + r"}\!-\!\mu_{" + ri + r"}",
                font_size=FS - 4, color=Palette.INK_MUTED,
            ).move_to(t0.get_center())
            fin = MathTex(
                r"\tilde{x}_{" + ri + ci + r"}",
                font_size=FS, color=Palette.INK_MUTED,
            ).move_to(t0.get_center())
            self.play(Transform(t0, inter), run_time=0.27)
            self.play(Transform(t0, fin),   run_time=0.27)

        # Randuri 1 si 3 (rand "2" si "d"): lagged rapid, skip intermediate
        fast_anims = []
        for i in [1, 3]:
            for j in DATA_COLS:
                t0  = X_texts[i][j]
                ri  = ROW_IDX[i]
                ci  = COL_IDX[j]
                fin = MathTex(
                    r"\tilde{x}_{" + ri + ci + r"}",
                    font_size=FS, color=Palette.INK_MUTED,
                ).move_to(t0.get_center())
                fast_anims.append(Transform(t0, fin))

        # X label gets the tilde added but stays INK_MUTED (no orange recolor
        # of cells/brackets - they were already INK_MUTED from build).
        new_X_lbl = MathTex(r"\tilde{X}", font_size=34, color=Palette.INK_MUTED)
        new_X_lbl.move_to(X_label.get_center())

        self.play(
            LaggedStart(*fast_anims, lag_ratio=0.04),
            Transform(X_label, new_X_lbl),
            run_time=1.5,
        )
        self.play(
            FadeOut(mu_block), FadeOut(mu_label), FadeOut(mu_dim),
            run_time=0.4,
        )
        self.next_slide()

        # ── Beat 4: C = (1/n) X~ X~^T ───────────────────────────────────────
        # X~ entries / cells / brackets are already INK_MUTED (beat 3 no
        # longer recolors to ACCENT). No revert step needed.
        self.play(
            FadeOut(badge), FadeOut(title),
            FadeOut(center_formula), FadeOut(cc),
            FadeOut(dim_X), FadeOut(dn_note), FadeOut(xi_note),
            FadeOut(col_hdrs),
            run_time=0.4,
        )

        cov_formula = MathTex(
            r"C = \frac{1}{n}\,\tilde{X}\,\tilde{X}^{\top}",
            font_size=42, color=Palette.INK,
        )
        cov_formula.move_to((0.0, 2.7, 0.0))
        self.play(Write(cov_formula), run_time=0.8)

        # Muta X~ la stanga
        new_X_center = np.array([-4.4, 0.1, 0.0])
        delta        = new_X_center - np.array(X_pos)
        self.play(
            X_block.animate.shift(delta),
            X_label.animate.shift(delta),
            run_time=0.7,
        )
        Xt_dim = MathTex(r"d \times n", font_size=14, color=Palette.INK_SOFT)
        Xt_dim.next_to(X_block, DOWN, buff=0.08)
        # 1/n scalar in fata produsului - oglindeste formula de sus.
        scale_factor = MathTex(r"\frac{1}{n}",
                               font_size=38, color=Palette.INK)
        scale_factor.next_to(X_block, LEFT, buff=0.30)
        self.play(FadeIn(Xt_dim), FadeIn(scale_factor), run_time=0.3)

        # X~^T completat (5 rand x 4 col): fiecare rand = o coloana din X~
        # rand k = coloana k a lui X~ => x~_{i,k} cu i=1..d
        # Position shifted from -1.9 -> -1.4 for breathing room between X~ and X~^T.
        XTT_pos     = np.array([-1.4, 0.1, 0.0])
        XTT_entries = [
            [r"\tilde{x}_{11}", r"\tilde{x}_{21}", r"\cdots", r"\tilde{x}_{d1}"],
            [r"\tilde{x}_{12}", r"\tilde{x}_{22}", r"\cdots", r"\tilde{x}_{d2}"],
            [r"\tilde{x}_{13}", r"\tilde{x}_{23}", r"\cdots", r"\tilde{x}_{d3}"],
            [r"\vdots",          r"\vdots",          r"\ddots", r"\vdots"],
            [r"\tilde{x}_{1n}", r"\tilde{x}_{2n}", r"\cdots", r"\tilde{x}_{dn}"],
        ]
        XTT_block, XTT_cells, XTT_texts, _ = self._build_grid(
            XTT_entries, CW4, CH4, Palette.INK_MUTED, 13,
        )
        XTT_block.move_to(XTT_pos)

        XTT_H = 5 * CH4   # 2.00
        XTT_label = MathTex(r"\tilde{X}^{\top}", font_size=30,
                            color=Palette.INK_MUTED)
        XTT_label.next_to(XTT_block, UP, buff=0.16)
        XTT_dim = MathTex(r"n \times d", font_size=14, color=Palette.INK_SOFT)
        XTT_dim.next_to(XTT_block, DOWN, buff=0.08)

        self.play(
            FadeIn(XTT_block), FadeIn(XTT_label), FadeIn(XTT_dim),
            run_time=0.6,
        )

        # "=" si C (4x4 compact schelet)
        eq_sign = MathTex("=", font_size=42, color=Palette.INK)
        eq_sign.move_to((0.2, 0.1, 0.0))

        C_pos = (2.2, 0.1, 0.0)
        C_block, C_cells, _, C_brackets = self._build_grid(
            [[None] * 4 for _ in range(4)],
            CW4, CH4, Palette.INK_MUTED, FS_C,
        )
        C_block.move_to(C_pos)

        C_label = MathTex(r"C", font_size=34, color=Palette.INK_MUTED)
        C_label.next_to(C_block, UP, buff=0.16)
        C_cdim = MathTex(r"d \times d", font_size=14, color=Palette.INK_SOFT)
        C_cdim.next_to(C_block, DOWN, buff=0.08)

        # Pregatire texte intrari C (adaugate in scena pe rand via compute_cij)
        # 4x4 compact: sub-indici rand/col = 1, 2, (dots), d
        C_SUB_R = {0: "1", 1: "2", 2: None, 3: "d"}  # None = rand de puncte
        C_SUB_C = {0: "1", 1: "2", 2: None, 3: "d"}  # None = col de puncte
        C_texts = [[None] * 4 for _ in range(4)]
        for i in range(4):
            for j in range(4):
                rs, cs = C_SUB_R[i], C_SUB_C[j]
                if rs is None and cs is None:
                    tex = r"\ddots"
                elif rs is None:
                    tex = r"\vdots"
                elif cs is None:
                    tex = r"\cdots"
                else:
                    tex = r"c_{" + rs + cs + r"}"
                t = MathTex(tex, font_size=FS_C, color=Palette.INK_MUTED)
                t.move_to(C_cells[i][j].get_center())
                C_texts[i][j] = t

        self.play(
            FadeIn(eq_sign), Create(C_block),
            FadeIn(C_label), FadeIn(C_cdim),
            run_time=0.7,
        )

        # ── Compute c_ij - 3b1b style: highlight row + col + element pairs ──
        C_DATA_IDX = {0: "1", 1: "2", 3: "d"}  # pentru subscripte in formule

        def _cij_formula(ri, ci):
            """Formula c_{ri,ci} cu 3 termeni explici + cdots + ultimul."""
            rs, cs = C_DATA_IDX[ri], C_DATA_IDX[ci]
            if ri == ci:
                terms = [r"\tilde{x}_{" + rs + k + r"}^{2}"
                         for k in ["1", "2", "3"]]
                last  = r"\tilde{x}_{" + rs + r"n}^{2}"
            else:
                terms = [
                    r"\tilde{x}_{" + rs + k + r"}\tilde{x}_{" + cs + k + r"}"
                    for k in ["1", "2", "3"]
                ]
                last = (r"\tilde{x}_{" + rs + r"n}"
                        r"\tilde{x}_{" + cs + r"n}")
            lbl = r"c_{" + rs + cs + r"}"
            return (lbl + r" = \tfrac{1}{n}\!\left("
                    + " + ".join(terms)
                    + r" + \cdots + " + last + r"\right)")

        # X̃ display shape: 4 rows × 5 cols (cols 3 is the cdots column).
        # X̃ᵀ display shape: 5 rows × 4 cols (row 3 is the vdots row, col 2
        # is the cdots column).
        # For c_{ij}: ri picks the row in X̃, ci picks the column in X̃ᵀ
        # (which corresponds to row j of X̃).
        # Data columns in X̃: [0, 1, 2, 4] (skip col 3 = cdots)
        # Data rows in X̃ᵀ:    [0, 1, 2, 4] (skip row 3 = vdots)
        ROW_DATA_K = [0, 1, 2, 4]   # k indices going across the row
        COL_DATA_K = [0, 1, 2, 4]   # k indices going down the column

        # Highlight color across all the row/col/element rectangles: INK_SOFT
        # (soft gray-brown) instead of ACCENT (sienna). Same visual role - a
        # restrained tint that reads against the cream BG without the
        # screaming-orange feel.
        HL_COLOR = Palette.INK_SOFT

        def _row_rect(ri):
            """Rectangle covering row ri of X̃ (all cells across)."""
            cells_in_row = [X_cells[ri][k] for k in range(5)]
            return SurroundingRectangle(
                VGroup(*cells_in_row), color=HL_COLOR,
                buff=0.06, stroke_width=2.0,
            ).set_fill(HL_COLOR, opacity=0.12)

        def _col_rect(ci):
            """Rectangle covering column ci of X̃ᵀ (all cells down)."""
            cells_in_col = [XTT_cells[k][ci] for k in range(5)]
            return SurroundingRectangle(
                VGroup(*cells_in_col), color=HL_COLOR,
                buff=0.06, stroke_width=2.0,
            ).set_fill(HL_COLOR, opacity=0.12)

        def _flash_pair(ri, ci, k_row, k_col):
            """Brief highlight of X̃[ri][k_row] and X̃ᵀ[k_col][ci] together.

            Two phases (in / out) collapsed into one play() via Succession to
            keep partial-movie count under manim-slides #540 threshold.
            """
            a = SurroundingRectangle(
                X_cells[ri][k_row], color=HL_COLOR,
                buff=0.02, stroke_width=2.5,
            ).set_fill(HL_COLOR, opacity=0.40)
            b = SurroundingRectangle(
                XTT_cells[k_col][ci], color=HL_COLOR,
                buff=0.02, stroke_width=2.5,
            ).set_fill(HL_COLOR, opacity=0.40)
            self.play(
                Succession(
                    AnimationGroup(FadeIn(a), FadeIn(b), run_time=0.12),
                    AnimationGroup(FadeOut(a), FadeOut(b), run_time=0.18),
                ),
            )

        def compute_cij(ri, ci, di, dj, detailed=True):
            """Compute c_{ri,ci} -> place in C[di][dj].

            detailed=True: highlight row + col, flash 3 element pairs + cdots
            indication, write full formula below, then drop result.
            detailed=False: skip formula text, just row/col highlight + 1
            element pair flash, drop result fast.
            """
            row_r = _row_rect(ri)
            col_r = _col_rect(ci)
            target_h = SurroundingRectangle(
                C_cells[di][dj], color=HL_COLOR,
                buff=0.04, stroke_width=2.5,
            ).set_fill(HL_COLOR, opacity=0.18)

            self.play(FadeIn(row_r), FadeIn(col_r), FadeIn(target_h),
                      run_time=0.45)

            if detailed:
                # Flash 3 element-pairs across the row/col (k=0,1,2)
                for k_row, k_col in zip(ROW_DATA_K[:3], COL_DATA_K[:3]):
                    _flash_pair(ri, ci, k_row, k_col)
                # Indicate "+ cdots +" by flashing the cdots column/row
                self.play(
                    X_cells[ri][3].animate.set_stroke(
                        color=HL_COLOR, opacity=0.7),
                    XTT_cells[3][ci].animate.set_stroke(
                        color=HL_COLOR, opacity=0.7),
                    run_time=0.20,
                )
                # Last pair (k=n)
                _flash_pair(ri, ci, ROW_DATA_K[3], COL_DATA_K[3])

                fm = MathTex(_cij_formula(ri, ci),
                             font_size=22, color=Palette.INK)
                fm.move_to((0.0, -1.65, 0.0))
                self.play(Write(fm), run_time=1.0)
                self.wait(0.30)

                tgt = C_texts[di][dj]
                self.play(
                    fm.animate.move_to(tgt.get_center()).scale(0.20),
                    run_time=0.50,
                )
                self.play(ReplacementTransform(fm, tgt), run_time=0.22)
            else:
                # Quick mode: 1 flash + direct drop
                _flash_pair(ri, ci, ROW_DATA_K[0], COL_DATA_K[0])
                tgt = C_texts[di][dj]
                self.play(FadeIn(tgt, scale=1.2), run_time=0.35)

            self.play(FadeOut(row_r), FadeOut(col_r), FadeOut(target_h),
                      run_time=0.25)

        compute_cij(0, 0, 0, 0, detailed=True)    # c_11 - full demo

        # ── c_12 and c_21: full formulas stacked one under the other ────────
        # Each gets the row/col highlight + one flash pair, then its full
        # formula appears at a fixed Y. c_12 lands on the upper row, c_21
        # directly under it - so when both are visible the term-by-term
        # equality is self-evident. Target cell highlights stay until the
        # formulas scale into them.
        target_h12 = SurroundingRectangle(
            C_cells[0][1], color=HL_COLOR,
            buff=0.04, stroke_width=2.5,
        ).set_fill(HL_COLOR, opacity=0.18)
        target_h21 = SurroundingRectangle(
            C_cells[1][0], color=HL_COLOR,
            buff=0.04, stroke_width=2.5,
        ).set_fill(HL_COLOR, opacity=0.18)

        # c_12
        row_r12 = _row_rect(0)
        col_r12 = _col_rect(1)
        fm12 = MathTex(_cij_formula(0, 1),
                       font_size=22, color=Palette.INK)
        fm12.move_to((0.0, -1.30, 0.0))
        self.play(FadeIn(row_r12), FadeIn(col_r12), FadeIn(target_h12),
                  run_time=0.40)
        _flash_pair(0, 1, ROW_DATA_K[0], COL_DATA_K[0])
        self.play(Write(fm12), run_time=0.7)
        self.play(FadeOut(row_r12), FadeOut(col_r12), run_time=0.20)

        # c_21
        row_r21 = _row_rect(1)
        col_r21 = _col_rect(0)
        fm21 = MathTex(_cij_formula(1, 0),
                       font_size=22, color=Palette.INK)
        fm21.move_to((0.0, -2.05, 0.0))
        self.play(FadeIn(row_r21), FadeIn(col_r21), FadeIn(target_h21),
                  run_time=0.40)
        _flash_pair(1, 0, ROW_DATA_K[0], COL_DATA_K[0])
        self.play(Write(fm21), run_time=0.7)
        self.play(FadeOut(row_r21), FadeOut(col_r21), run_time=0.20)

        self.wait(0.4)

        # ── Fill C[0][1] and C[1][0] cells while stacked formulas stay ──────
        # TransformFromCopy: fm12 and fm21 copies morph into the matrix cell
        # entries; originals stay at their stacked positions y=-1.30/-2.05.
        self.play(
            TransformFromCopy(fm12, C_texts[0][1]),
            TransformFromCopy(fm21, C_texts[1][0]),
            FadeOut(target_h12), FadeOut(target_h21),
            run_time=0.7,
        )
        self.wait(0.3)

        # ── Simetrie ─────────────────────────────────────────────────────────
        # Now that the cells are filled, the stacked formulas have served their
        # purpose. The affirmation c_12 = c_21 TAKES THEIR PLACE: fm12 and fm21
        # fade out while sym_eq writes at y=-1.70 (centered where the stack
        # was), making the visual room for the conclusion.
        sym_eq = MathTex(r"c_{12} = c_{21}",
                         font_size=36, color=Palette.INK)
        sym_eq.move_to((0.0, -1.70, 0.0))
        self.play(
            FadeOut(fm12), FadeOut(fm21),
            Write(sym_eq),
            run_time=0.7,
        )
        self.wait(0.8)

        # Generalize: c_ij = c_ji => C = C^T. Same position.
        gen_eq = MathTex(r"c_{ij} = c_{ji} \;\Rightarrow\; C = C^{\top}",
                         font_size=36, color=Palette.INK)
        gen_eq.move_to((0.0, -1.70, 0.0))
        self.play(ReplacementTransform(sym_eq, gen_eq), run_time=0.5)
        self.wait(0.7)

        # ── Fast-fill restul intrarilor C ────────────────────────────────────
        done = {(0, 0), (0, 1), (1, 0)}
        rest = [FadeIn(C_texts[i][j])
                for i in range(4) for j in range(4)
                if (i, j) not in done]
        self.play(LaggedStart(*rest, lag_ratio=0.10), run_time=1.6)

        # gen_eq fades to make room for the matrix caption below C.
        # fm12 / fm21 already faded earlier (with sym_eq).
        self.play(FadeOut(gen_eq), run_time=0.3)

        # Caption sub C
        cap1 = Text(
            "matricea de covarianță",
            font=Fonts.SERIF, font_size=Sizes.SUBTITLE - 6,
            color=Palette.INK_MUTED, slant="ITALIC", weight="MEDIUM",
        ).scale(0.85)
        cap2 = Tex(
            tex_safe(r"\textit{simetrică \; $\cdot$ \; pozitiv semidefinită \; $\cdot$ \; ortogonalizabilă}"),
            color=Palette.INK_MUTED, font_size=28,
        )
        cap = VGroup(cap1, cap2).arrange(DOWN, buff=0.10)
        cap.next_to(C_block, DOWN, buff=0.40)
        self.play(FadeIn(cap), run_time=0.8)
        self.wait(1.5)
        self.next_slide()

        # ── Beat 5: Bridge -> s07 ────────────────────────────────────────────
        bridge = Text(
            "Cum extragem directiile principale din C ? O diagonalizam.",
            font=Fonts.SERIF, font_size=Sizes.SUBTITLE - 4,
            color=Palette.INK, slant="ITALIC", weight="MEDIUM",
        ).scale(0.85)
        bridge.move_to((0.0, -3.05, 0.0))
        self.play(FadeIn(bridge, shift=0.15 * UP), run_time=0.8)
        self.wait(2.0)
        self.next_slide()

    # ── Helpers ─────────────────────────────────────────────────────────────

    def _mean_face_image(self):
        """Intoarce fata medie ca ImageMobject, sau None la eroare."""
        try:
            from src.dataset import load_dataset, DATA_HOME
            X, _, _, _, _, shape = load_dataset(
                data_home=DATA_HOME, equalize=True,
            )
            mean_f = X.mean(axis=0).reshape(shape)
            u = (np.clip(mean_f, 0, 1) * 255).astype(np.uint8)
            return ImageMobject(np.stack([u, u, u], axis=-1))
        except Exception:
            return None

    def _build_grid(self, entries_tex, cell_w, cell_h, color, font_size,
                    with_brackets=True):
        """Construieste grid matrice: (block, cells, texts, brackets)."""
        n_rows = len(entries_tex)
        n_cols = len(entries_tex[0]) if n_rows > 0 else 0
        W = n_cols * cell_w
        H = n_rows * cell_h
        cells: list = [[None] * n_cols for _ in range(n_rows)]
        texts: list = [[None] * n_cols for _ in range(n_rows)]
        cells_grp = VGroup()
        texts_grp = VGroup()

        for i in range(n_rows):
            for j in range(n_cols):
                cx = -W / 2 + (j + 0.5) * cell_w
                cy =  H / 2 - (i + 0.5) * cell_h
                cell = Rectangle(
                    width=cell_w, height=cell_h,
                    stroke_color=color, stroke_width=0.5,
                    stroke_opacity=0.35, fill_opacity=0.0,
                ).move_to((cx, cy, 0.0))
                cells_grp.add(cell)
                cells[i][j] = cell
                if entries_tex[i][j] is not None:
                    t = MathTex(entries_tex[i][j], font_size=font_size,
                                color=color)
                    t.move_to((cx, cy, 0.0))
                    texts_grp.add(t)
                    texts[i][j] = t

        brackets = VGroup()
        if with_brackets:
            bl = self._bracket(LEFT,  H, color)
            br = self._bracket(RIGHT, H, color)
            bl.next_to(cells_grp, LEFT,  buff=0.05)
            br.next_to(cells_grp, RIGHT, buff=0.05)
            brackets.add(bl, br)

        return VGroup(cells_grp, texts_grp, brackets), cells, texts, brackets

    def _bracket(self, side, height, color):
        """Bracket stilizat [ sau ]."""
        t = 0.12
        if (side == LEFT).all():
            segs = [
                Line((0.0,  height/2, 0.0), ( t,  height/2, 0.0),
                     color=color, stroke_width=2),
                Line((0.0,  height/2, 0.0), (0.0, -height/2, 0.0),
                     color=color, stroke_width=2),
                Line((0.0, -height/2, 0.0), ( t, -height/2, 0.0),
                     color=color, stroke_width=2),
            ]
        else:
            segs = [
                Line((0.0,  height/2, 0.0), (-t,  height/2, 0.0),
                     color=color, stroke_width=2),
                Line((0.0,  height/2, 0.0), (0.0, -height/2, 0.0),
                     color=color, stroke_width=2),
                Line((0.0, -height/2, 0.0), (-t, -height/2, 0.0),
                     color=color, stroke_width=2),
            ]
        return VGroup(*segs)

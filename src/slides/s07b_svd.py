"""
Slide 07b - Punte intre diagonalizarea conceptuala (s07) si optimizarea
Lagrange (s08): "in practica facem SVD pe X tilda, nu eigendecomp pe C".

Argument-ul e cel din `referat/chapters/pca.tex` (sectiunea "Calculul practic
prin SVD"). Pastram conventia s06 (X̃ ∈ R^{d×n}, C = (1/n) X̃ X̃^T), deci
matricea de eigenvectors a lui C iese ca U din SVD-ul X̃ = U Σ V^T:

    C = (1/n) X̃ X̃^T = U (Σ²/n) U^T   ⇒   U = Q,  λ_i = σ_i²/n

Mai eficient cand n < d (n=1217, d=1850 in setup-ul nostru) - SVD-ul
trunchiat opereaza pe min(n,d) componente, nu pe d×d intreg. Asta foloseste
sklearn.decomposition.PCA under the hood.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from manim import (
    Write, FadeIn, MathTex, Text, VGroup,
    DOWN, UP, LEFT, RIGHT,
)
from src.slides._core import SceneSlide
from src.slides._layout import num_badge
from src.slides._theme import Palette, Fonts, Sizes, Layout


class S07BSvd(SceneSlide):
    SECTION = "II  ·  Reducerea dimensionalității"

    def construct_content(self):
        # Badge sus stanga (s07 are SECTION=None / full-bleed; s07b reintra
        # in chrome normala). Numerotam ca "§ 1.5" - punte intre §1 (s06) si §2 (s08).
        badge = num_badge("§ 1.5")
        badge.move_to((Layout.LEFT_EDGE + Layout.MARGIN_X + badge.width / 2,
                       Layout.TOP_EDGE - 1.3, 0.0))

        title = Text("În practică: SVD pe X̃, nu diagonalizare pe C.",
                     font=Fonts.SERIF, font_size=Sizes.TITLE - 8,
                     color=Palette.INK, weight="MEDIUM")
        title.scale(0.85)
        title.next_to(badge, DOWN, buff=0.25).align_to(badge, LEFT)

        # Patru blocuri (label + formula) stacked vertical, in stilul s08.
        from src.slides._tex_helpers import tex_safe as _ts
        from manim import Tex as _Tex
        def label_eq(label, formula, formula_color=None, formula_size=36):
            l = _Tex(_ts(rf"\textbf{{\MakeUppercase{{{label}}}}}"),
                     color=Palette.INK_SOFT, font_size=22)
            f = MathTex(formula, font_size=formula_size,
                        color=formula_color or Palette.INK)
            return VGroup(l, f).arrange(DOWN, buff=0.15, aligned_edge=LEFT)

        prob = label_eq(
            "Diagonalizarea directă a lui C",
            r"C \in \mathbb{R}^{d \times d},\quad d = 1850 - \text{ costisitor}",
        )
        svd = label_eq(
            "Calea practică: SVD pe datele centrate",
            r"\tilde{X} = U\,\Sigma\,V^{\top}",
        )
        equiv = label_eq(
            "Aceeași vectori proprii",
            r"C = \tfrac{1}{n}\,\tilde{X}\,\tilde{X}^{\top} "
            r"= U\,\tfrac{\Sigma^2}{n}\,U^{\top}",
            formula_color=Palette.ACCENT,
        )
        result = label_eq(
            "Concluzia",
            r"U = Q,\quad \lambda_i = \tfrac{\sigma_i^2}{n}",
            formula_color=Palette.ACCENT,
        )

        col = VGroup(prob, svd, equiv, result).arrange(
            DOWN, buff=0.30, aligned_edge=LEFT,
        )
        # Pushed down to -0.95 (was -0.4) so the column's top (first label
        # "DIAGONALIZAREA DIRECTĂ A LUI C") clears the title's bottom. With
        # 4 blocks + buff 0.30, the column spans ~4 units; centered at -0.95
        # the top sits at ~+1.05, well below the title bottom at ~+1.55, and
        # the bottom at ~-2.95 stays clear of the footer rule at -3.50.
        col.move_to((
            Layout.LEFT_EDGE + Layout.MARGIN_X + col.width / 2 + 0.2,
            -0.95, 0.0,
        ))

        # Right side: nota despre eficienta + sklearn.
        note = Text(
            "n < d\n"
            "(1217 < 1850)\n"
            "\n"
            "SVD trunchiat\n"
            "operează pe min(n,d)\n"
            "componente, nu pe\n"
            "matricea d×d întreagă.\n"
            "\n"
            "Asta foloseşte\n"
            "sklearn.decomposition.PCA.",
            font=Fonts.SERIF, font_size=Sizes.SUBTITLE - 6,
            color=Palette.INK_MUTED, slant="ITALIC",
            line_spacing=0.40,
        ).scale(0.85)
        note.move_to((
            Layout.RIGHT_EDGE - Layout.MARGIN_X - note.width / 2 - 0.4,
            -0.95, 0.0,
        ))

        # Beats: title, then per-block reveal, then note la final.
        self.play(FadeIn(badge), Write(title), run_time=1.2)
        self.next_slide(notes=(
            "In PRACTICA folosim SVD (Singular Value Decomposition) pe X tilda, NU diagonalizarea directa a C. "
            "DE CE? Pentru ca C are dimensiunea 1850 x 1850, dar X are 1850 x 1217. SVD pe X e mai EFICIENT computational. "
            "SVD: X_tilda = U * Sigma * V^T. "
            "U si V sunt matrici ortogonale (rotatii). Sigma e diagonala cu valorile singulare. "
            "LEGATURA cu diagonalizarea C: vectorii singulari stangi (coloanele U) sunt EXACT vectorii proprii ai lui C. "
            "Valorile proprii ale C = patratele valorilor singulare ale X. "
            "ANALOGIE non-math: SVD descopune o matrice in 'rotire + intindere + rotire'. "
            "Cele 3 operatii: rotire initiala (V^T), intindere pe axe (Sigma), rotire finala (U). "
            "Pentru noi: U ne da eigenfaces direct."
        ))
        self.play(FadeIn(prob[0]), Write(prob[1]), run_time=0.9)
        self.next_slide()
        self.play(FadeIn(svd[0]), Write(svd[1]), run_time=0.9)
        self.next_slide()
        self.play(FadeIn(equiv[0]), Write(equiv[1]), run_time=1.0)
        self.next_slide()
        self.play(FadeIn(result[0]), Write(result[1]), run_time=0.9)
        self.play(FadeIn(note), run_time=0.7)
        self.wait(1.8)
        self.next_slide()

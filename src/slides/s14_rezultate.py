"""
Slide 14 - Rezultate (87.3% headline number + F1 + Precision).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from manim import Write, FadeIn, Text, Tex, VGroup, DOWN, UP, LEFT, RIGHT
from src.slides._core import SceneSlide
from src.slides._theme import Palette, Fonts, Sizes, Layout
from src.slides._tex_helpers import tex_safe


class S14Rezultate(SceneSlide):
    SECTION = "IV  ·  Rezultate"

    def construct_content(self):
        # Eyebrow MARE (40pt). mbox + scale_to_fit_width pe 1 linie.
        eyebrow = Tex(tex_safe(r"\mbox{\textbf{ACURATETE PE SETUL DE TEST \;\; $\cdot$ \;\; 244 IMAGINI NEVĂZUTE}}"),
                      color=Palette.INK_SOFT, font_size=40)
        max_eb_w = Layout.RIGHT_EDGE - Layout.LEFT_EDGE - 2 * Layout.MARGIN_X - 0.3
        if eyebrow.width > max_eb_w:
            eyebrow.scale_to_fit_width(max_eb_w)
        eyebrow.move_to((Layout.LEFT_EDGE + Layout.MARGIN_X + eyebrow.width / 2,
                         Layout.TOP_EDGE - 1.5, 0.0))

        # Headline number - LaTeX bold. Pozitionat dupa render pentru ca
        # sa aliniem stanga la marginea de stanga (nu sa-l miscam dupa center
        # ipotetic). Asa garantam ca nu iese din pagina.
        headline = Tex(tex_safe(r"\textbf{87.3\%}"),
                       color=Palette.ACCENT, font_size=140)
        # Align left edge of headline cu marginea LEFT_EDGE + MARGIN_X + 0.3.
        headline.move_to((0.0, 0.6, 0.0))  # provizoriu - reposition jos
        headline.align_to(
            (Layout.LEFT_EDGE + Layout.MARGIN_X + 0.3, 0.6, 0.0),
            LEFT,
        )
        headline.shift(UP * (0.6 - headline.get_center()[1]))

        # Two stats below: F1 + Precision (LaTeX pentru kerning curat). MARE.
        def stat_block(num, label, sub_lines):
            sub_group = VGroup(*[
                Tex(tex_safe(line), color=Palette.INK_MUTED, font_size=26)
                for line in sub_lines
            ]).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
            return VGroup(
                Tex(tex_safe(rf"\textbf{{\MakeUppercase{{{label}}}}}"),
                    color=Palette.INK_SOFT, font_size=28),
                Tex(tex_safe(rf"\textbf{{{num}}}"),
                    color=Palette.INK, font_size=72),
                sub_group,
            ).arrange(DOWN, buff=0.16, aligned_edge=LEFT)

        f1 = stat_block("0.869", "F1 mediu ponderat",
                        ["Performanță echilibrată,",
                         "nu efect al clasei majoritare."])
        prec = stat_block("0.879", "Precizie ponderată",
                          [r'Când modelul spune ``X'',',
                           r"are dreptate în $\sim 88\%$ din cazuri."])

        stats = VGroup(f1, prec).arrange(RIGHT, buff=1.5, aligned_edge=UP)
        stats.move_to((0.0, Layout.BOTTOM_EDGE + 1.3, 0.0))

        self.play(FadeIn(eyebrow), run_time=0.5)
        self.play(Write(headline), run_time=2.0)
        self.next_slide(notes=(
            "**87.3% acuratete** pe setul de TEST - 244 imagini pe care modelul NU le-a vazut in training. "
            "ANALOGIE: este ca un student care nu a vazut subiectele de examen, totusi raspunde corect la 87 din 100 intrebari. "
            "F1 mediu ponderat = 0.869. Indica performanta ECHILIBRATA pe clase, nu doar pe cea majoritara. "
            "Precizie = 0.879 - cand modelul spune 'este X', are dreptate in 88% din cazuri. "
            "MATH: F1 = 2 * precision * recall / (precision + recall). Echilibreaza intre 'cati am identificat corect' "
            "si 'cati din cei identificati sunt cu adevarat X'. "
            "Pentru sase persoane in dataset, asta e un rezultat solid."
        ))
        self.play(FadeIn(stats, shift=0.2 * UP), run_time=0.8)
        self.wait(2.0)
        self.next_slide()

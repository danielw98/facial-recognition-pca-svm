"""
Slide 18 - Referințe bibliografice.

Cele mai importante 7 surse din `referat/bibliography.bib`, alese sa acopere
arcul prezentarii: istoria PCA pe fete (Sirovich+Kirby, Turk+Pentland),
SVM (Cortes+Vapnik), kernels (Scholkopf+Smola), PCA modern (Jolliffe),
dataset-ul LFW (Huang et al.) si software (sklearn). Layout: titlu sus,
7 entrii stacked vertical (autor in SANS medium / titlu+venue in SERIF italic
muted).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from manim import (
    Write, FadeIn, Text, Tex, VGroup, LaggedStart,
    DOWN, UP, LEFT, RIGHT,
)
from src.slides._core import SceneSlide
from src.slides._theme import Palette, Fonts, Sizes, Layout


def _tex_safe(s: str) -> str:
    """Escape Romanian diacritice + reserved LaTeX chars for Tex rendering."""
    return (s.replace("&", r"\&")
             .replace("ș", r"\textcommabelow{s}")
             .replace("ț", r"\textcommabelow{t}")
             .replace("Ș", r"\textcommabelow{S}")
             .replace("Ț", r"\textcommabelow{T}")
             .replace("ă", r"\u{a}")
             .replace("â", r"\^{a}")
             .replace("î", r"\^{\i}")
             .replace("ö", r"\"{o}"))


# (autori, an, titlu, venue) - cele 7 referinte cheie
REFS = [
    (
        "Sirovich, L. și Kirby, M.", "1987",
        "Low-Dimensional Procedure for the Characterization of Human Faces.",
        "Journal of the Optical Society of America A, 4(3): 519-524.",
    ),
    (
        "Turk, M. și Pentland, A.", "1991",
        "Eigenfaces for Recognition.",
        "Journal of Cognitive Neuroscience, 3(1): 71-86.",
    ),
    (
        "Cortes, C. și Vapnik, V.", "1995",
        "Support-Vector Networks.",
        "Machine Learning, 20(3): 273-297.",
    ),
    (
        "Jolliffe, I. T.", "2002",
        "Principal Component Analysis.",
        "Springer, ediția a 2-a.",
    ),
    (
        "Schölkopf, B. și Smola, A. J.", "2002",
        "Learning with Kernels: Support Vector Machines, Regularization, Optimization, and Beyond.",
        "MIT Press.",
    ),
    (
        "Huang, G. B. et al.", "2007",
        "Labeled Faces in the Wild.",
        "UMass Amherst Technical Report 07-49.",
    ),
    (
        "Pedregosa, F. et al.", "2011",
        "Scikit-learn: Machine Learning in Python.",
        "Journal of Machine Learning Research, 12: 2825-2830.",
    ),
]


class S18Referinte(SceneSlide):
    SECTION    = None
    WITH_FOOTER = True
    ON_DARK    = False

    def construct_content(self):
        # LaTeX rendering pentru referinte: kerning TeX-quality, fara
        # Pango sub-pixel bug. Sans (Segoe UI) ramane pe eyebrow + footer
        # pentru contrast tipografic.
        eb = Text("REFERINȚE", font=Fonts.SANS, font_size=Sizes.EYEBROW,
                  color=Palette.INK_SOFT, weight="MEDIUM")
        eb.move_to((0.0, Layout.TOP_EDGE - 0.7, 0.0))

        title = Tex(_tex_safe(r"\textbf{Referințe bibliografice}"),
                    color=Palette.INK, font_size=40)
        title.move_to((0.0, Layout.TOP_EDGE - 1.2, 0.0))

        # Build each reference as a 2-line block (author+year line, then
        # title+venue line in italic). Tex rendering.
        ref_entries = VGroup()
        for authors, year, ref_title, venue in REFS:
            head_tex = _tex_safe(rf"\textbf{{{authors}}}~({year})")
            body_tex = _tex_safe(rf"\textit{{{ref_title}~~{venue}}}")
            head = Tex(head_tex, color=Palette.INK, font_size=22)
            body = Tex(body_tex, color=Palette.INK_MUTED, font_size=20)
            entry = VGroup(head, body).arrange(
                DOWN, buff=0.06, aligned_edge=LEFT,
            )
            ref_entries.add(entry)

        ref_col = ref_entries.arrange(DOWN, buff=0.13, aligned_edge=LEFT)
        # Position ref_col BELOW the title with a small gap.
        title_bot = title.get_bottom()[1]
        ref_col_top = title_bot - 0.35
        ref_col.shift(UP * (ref_col_top - ref_col.get_top()[1]))
        # Center horizontally
        ref_col.shift(LEFT * ref_col.get_center()[0])

        # Subtle site pointer at the bottom: reminds the committee the full
        # paper + extras live at marv.danielwagner.ro.
        site_pointer = Tex(
            _tex_safe(r"\textit{Lucrarea completă și materiale suplimentare}~~$\cdot$~~\textit{marv.danielwagner.ro}"),
            color=Palette.INK_MUTED, font_size=22,
        )
        site_pointer.move_to((0.0, -3.20, 0.0))

        # Animate
        self.play(FadeIn(eb), run_time=0.4)
        self.play(Write(title), run_time=1.0)
        self.play(
            LaggedStart(*[FadeIn(e, shift=0.1 * UP) for e in ref_entries],
                        lag_ratio=0.12),
            run_time=2.2,
        )
        self.play(FadeIn(site_pointer), run_time=0.6)
        self.wait(2.0)
        self.next_slide()

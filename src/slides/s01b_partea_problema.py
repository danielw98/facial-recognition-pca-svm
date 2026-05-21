"""
Slide 01b - Partea I (section divider Problema).

Punte dark intre cover (s01) si pipeline-ul de preprocesare (s02). Acelasi
ON_DARK paper-warm: cover-divider-s02 = dark-dark-light, deci trecerea spre
fundalul crem de pe s02 vine natural.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from manim import FadeIn, Write, Text, Tex, DOWN, LEFT, UP
from src.slides._core import SceneSlide
from src.slides._theme import Palette, Fonts, Sizes, Layout
from src.slides._tex_helpers import tex_safe


class S01BParteaProblema(SceneSlide):
    SECTION    = None
    WITH_FOOTER = False
    ON_DARK    = True

    def construct_content(self):
        eb = Tex(tex_safe(r"\textbf{PARTEA I}"),
                 color=Palette.INK_MUTED_ON_DARK, font_size=24)
        title = Text("Problema.",
                     font=Fonts.SERIF_DISPLAY, font_size=Sizes.TITLE,
                     color=Palette.INK_ON_DARK, weight="MEDIUM",
                     line_spacing=0.4)
        title.scale(0.95)
        subtitle = Text(
            "De la o fotografie la o identitate.\n"
            "Înainte de algebră: ce vrem matematic?",
            font=Fonts.SERIF, font_size=Sizes.SUBTITLE,
            color=Palette.INK_MUTED_ON_DARK, slant="ITALIC",
            line_spacing=0.4,
        ).scale(0.7)

        # Roman numeral I - dimensiune controlata, opacity 0.85 ca la s04/s10
        rom = Text("I", font=Fonts.SERIF_DISPLAY, font_size=240,
                   color=Palette.ACCENT_ON_DARK, slant="ITALIC", weight="MEDIUM")
        rom.set_opacity(0.85)

        eb.move_to((Layout.LEFT_EDGE + Layout.MARGIN_X + eb.width / 2,
                    Layout.TOP_EDGE - 1.2, 0.0))
        title.next_to(eb, DOWN, buff=0.4).align_to(eb, LEFT)
        subtitle.move_to((Layout.LEFT_EDGE + Layout.MARGIN_X + subtitle.width / 2,
                          Layout.BOTTOM_EDGE + 1.2, 0.0))
        # I are putine glyphs - centrez vizual mai aproape de marginea dreapta
        rom.move_to((Layout.RIGHT_EDGE - Layout.MARGIN_X - rom.width / 2 - 0.4,
                     Layout.BOTTOM_EDGE + 1.6, 0.0))

        self.play(FadeIn(eb, shift=0.2 * UP), run_time=0.5)
        self.play(Write(title), run_time=1.4)
        self.play(FadeIn(subtitle), FadeIn(rom, shift=0.3 * UP), run_time=1.0)
        self.wait(1.2)
        self.next_slide(notes=(
            "Partea I: PROBLEMA. Inainte de orice algebra, ce vrem matematic? "
            "Pornim de la o fotografie. Vrem la final o identitate - 'aceasta este X'. "
            "Pentru non-math: gandeste-te ca primesti o poza necunoscuta si vrei sa stii cine e in poza. "
            "TRANZITIE: 'Concret, asta inseamna...' -> pipeline de preprocesare."
        ))

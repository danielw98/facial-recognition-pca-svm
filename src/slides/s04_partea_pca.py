"""
Slide 04 - Partea a II-a (section divider PCA).
Roman numeral decorativ in coltul jos-dreapta cu dimensiune REZONABILA.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from manim import FadeIn, Write, Text, Tex, DOWN, LEFT, UP
from src.slides._core import SceneSlide
from src.slides._theme import Palette, Fonts, Sizes, Layout
from src.slides._tex_helpers import tex_safe


class S04PartePCA(SceneSlide):
    SECTION    = None
    WITH_FOOTER = False
    ON_DARK    = True

    def construct_content(self):
        eb = Tex(tex_safe(r"\textbf{PARTEA A II-A}"),
                 color=Palette.INK_MUTED_ON_DARK, font_size=24)
        title = Text("Reducerea\ndimensionalității.",
                     font=Fonts.SERIF_DISPLAY, font_size=Sizes.TITLE,
                     color=Palette.INK_ON_DARK, weight="MEDIUM",
                     line_spacing=0.4)
        title.scale(0.95)
        subtitle = Text(
            "Fețele reale trăiesc pe o suprafață de dimensiune mică\n"
            "într-un spațiu uriaș. PCA găsește această suprafață.",
            font=Fonts.SERIF, font_size=Sizes.SUBTITLE,
            color=Palette.INK_MUTED_ON_DARK, slant="ITALIC",
            line_spacing=0.4,
        ).scale(0.7)

        # Roman numeral - dimensiune controlata
        rom = Text("II", font=Fonts.SERIF_DISPLAY, font_size=240,
                   color=Palette.ACCENT_ON_DARK, slant="ITALIC", weight="MEDIUM")
        rom.set_opacity(0.85)

        eb.move_to((Layout.LEFT_EDGE + Layout.MARGIN_X + eb.width / 2,
                    Layout.TOP_EDGE - 1.2, 0.0))
        title.next_to(eb, DOWN, buff=0.4).align_to(eb, LEFT)
        subtitle.move_to((Layout.LEFT_EDGE + Layout.MARGIN_X + subtitle.width / 2,
                          Layout.BOTTOM_EDGE + 1.2, 0.0))
        rom.move_to((Layout.RIGHT_EDGE - Layout.MARGIN_X - rom.width / 2,
                     Layout.BOTTOM_EDGE + 1.6, 0.0))

        self.play(FadeIn(eb, shift=0.2 * UP), run_time=0.5)
        self.play(Write(title), run_time=1.5)
        self.play(FadeIn(subtitle), FadeIn(rom, shift=0.3 * UP), run_time=1.0)
        self.wait(1.5)
        self.next_slide(notes=(
            "Partea II: PCA - Principal Component Analysis (Analiza Componentelor Principale). "
            "IDEE CHEIE (non-math): fetele reale, desi traiesc 'oficial' intr-un spatiu cu 1850 de coordonate (pixeli), "
            "REAL formeaza o suprafata mult mai mica acolo - 'fete arata ca fete', nu ca pixeli aleatori. "
            "PCA gaseste aceasta suprafata - asa reducem 1850 dimensiuni la ~150 fara sa pierdem identitatea. "
            "ANALOGIE: ca cand intr-un fluviu de date, gasesti curentii principali si urmaresti doar ei, nu toata apa. "
            "TRANZITIE: 'Mai intai datele.'"
        ))

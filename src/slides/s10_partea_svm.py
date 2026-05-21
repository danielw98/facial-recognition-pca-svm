"""
Slide 10 - Partea a III-a (section divider for SVM).
Roman numeral decorativ in coltul de jos-dreapta - dimensiune REZONABILA.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from manim import FadeIn, Write, Text, Tex, DOWN, LEFT, UP
from src.slides._core import SceneSlide
from src.slides._theme import Palette, Fonts, Sizes, Layout
from src.slides._tex_helpers import tex_safe


class S10ParteaSVM(SceneSlide):
    SECTION    = None
    WITH_FOOTER = False
    ON_DARK    = True

    def construct_content(self):
        eb = Tex(tex_safe(r"\textbf{PARTEA A III-A}"),
                 color=Palette.INK_MUTED_ON_DARK, font_size=24)
        title = Text("Clasificarea\ncu SVM.",
                     font=Fonts.SERIF_DISPLAY, font_size=Sizes.TITLE,
                     color=Palette.INK_ON_DARK, weight="MEDIUM",
                     line_spacing=0.4)
        title.scale(0.95)
        subtitle = Text(
            "Căutăm hiperplanul care separă optim\nidentitățile în spațiul redus.",
            font=Fonts.SERIF, font_size=Sizes.SUBTITLE,
            color=Palette.INK_MUTED_ON_DARK, slant="ITALIC",
            line_spacing=0.4,
        ).scale(0.75)

        # Roman numeral - dimensiune mai mica ca sa nu depaseasca frame-ul
        rom = Text("III", font=Fonts.SERIF_DISPLAY, font_size=240,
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
            "Partea III: SVM - Support Vector Machine. "
            "IDEE CHEIE (non-math): am redus fetele la 150 numere (post-PCA). "
            "Acum 'CINE e in poza?' = 'in care grup cad cele 150 numere?'. "
            "SVM cauta linia/planul/hiperplanul care separa CEL MAI BINE doua categorii - cu cea mai mare BANDA DE SIGURANTA intre ele. "
            "ANALOGIE: imagineaza ca ai puncte pe podea de 2 culori si vrei sa pui o linie care le separa cat mai 'la mijloc' - "
            "asa daca apare un punct nou care e usor inafara, tot stii unde apartine."
        ))

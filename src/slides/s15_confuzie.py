"""
Slide 15 - Matricea de confuzie + diagnostic.
Left: title + bullet observations. Right: confusion_matrix.png din web/static/generated/.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from manim import (
    Write, FadeIn, Text, VGroup, ImageMobject, LaggedStart,
    DOWN, UP, LEFT, RIGHT,
)
from src.slides._core import SceneSlide
from src.slides._layout import slide_title
from src.slides._theme import Palette, Fonts, Sizes, Layout

_CM_PATH = (
    Path(__file__).parent.parent.parent
    / "web" / "static" / "generated" / "confusion_matrix.png"
)


class S15Confuzie(SceneSlide):
    SECTION = "IV  ·  Rezultate"

    def construct_content(self):
        title = slide_title("Unde greșește\nmodelul?",
                            font_size=Sizes.TITLE - 8, with_accent_rule=True)
        title.scale(0.85)
        title.move_to((
            Layout.LEFT_EDGE + Layout.MARGIN_X + title.width / 2,
            Layout.TOP_EDGE - 1.5, 0.0,
        ))

        sub = Text("Matricea de confuzie.",
                   font=Fonts.SERIF, font_size=Sizes.SUBTITLE,
                   color=Palette.INK_MUTED, slant="ITALIC")
        sub.scale(0.8)
        sub.next_to(title, DOWN, buff=0.30).align_to(title, LEFT)

        bullets_data = [
            ("Bush, 103 / 106 corecte (97%)",               Palette.INK),
            ('Erorile "aluneca" catre clasa majoritara',     Palette.INK_MUTED),
            ("Sharon, recall 62%, doar 16 exemple",          Palette.INK),
            ("Diagnostic: dezechilibru de date, nu metoda",  Palette.INK_MUTED),
        ]

        # Bullets in LaTeX. tex_safe escape acum % + " (ascii quotes -> ``'')
        # ca sa nu crashes pdflatex. Bullet "·" tot in Pango pt simplicitate
        # (un singur glyph nu are kerning issue).
        from src.slides._tex_helpers import tex_safe as _ts
        from manim import Tex as _Tex
        bullets = VGroup()
        for txt, col in bullets_data:
            row = VGroup(
                Text("·", font=Fonts.SANS, font_size=Sizes.BODY,
                     color=Palette.ACCENT, weight="BOLD"),
                _Tex(_ts(txt), color=col, font_size=26),
            ).arrange(RIGHT, buff=0.3)
            bullets.add(row)
        bullets.arrange(DOWN, buff=0.25, aligned_edge=LEFT)
        bullets.next_to(sub, DOWN, buff=0.4).align_to(title, LEFT)

        # Confusion matrix image (dreapta)
        cm = ImageMobject(str(_CM_PATH)).set_height(5.0)
        cm.move_to((3.4, -0.3, 0.0))

        self.play(Write(title), run_time=1.0)
        self.play(FadeIn(sub, shift=0.1 * UP), run_time=0.5)
        self.play(
            LaggedStart(*[FadeIn(b, shift=0.15 * UP) for b in bullets],
                        lag_ratio=0.2),
            run_time=1.2,
        )
        self.play(FadeIn(cm, shift=0.1 * UP), run_time=0.7)
        self.wait(2.0)
        self.next_slide(notes=(
            "MATRICEA DE CONFUZIE - tipologia erorilor. "
            "Linii = clasa reala. Coloane = predictia modelului. Diagonala = corecte. "
            "**George W. Bush, 103/106 corecte = 97% recall** - cel mai bine prinsa clasa. "
            "Si totodata cea mai mare ca dimensiune (106 imagini in test). "
            "La extrema: **Sharon 62% recall din 16 exemple**. Cel mai prost prinsa, cel mai putine imagini. "
            "DIAGNOSTIC CHEIE: erorile ALUNECA spre clasa majoritara. NU metoda esueaza, ci dezechilibru de date. "
            "ANALOGIE non-math: la un examen cu 10 elevi din clasa A si 1 din clasa B, profesorul (modelul) "
            "naturalmente invata mai bine clasa A. *Class weight balanced* compenseaza partial, dar nu inlocuieste exemple lipsa."
        ))

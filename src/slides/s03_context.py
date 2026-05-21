"""
Slide 03 - Contextul istoric (Turk & Pentland 1991 quote).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from manim import Write, FadeIn, DOWN, LEFT, VGroup
from src.slides._core import SceneSlide
from src.slides._layout import slide_title, eyebrow
from src.slides._theme import Palette, Fonts, Sizes, Layout
from src.slides._tex_helpers import tex_safe
from manim import Text, Tex


class S03Context(SceneSlide):
    SECTION     = "I  ·  Problema"
    WITH_FOOTER = True

    def construct_content(self):
        eb = eyebrow("Contextul istoric")
        eb.move_to((Layout.LEFT_EDGE + Layout.MARGIN_X + eb.width / 2,
                    Layout.TOP_EDGE - 1.5, 0.0))

        quote_lines = [
            '"We develop a near-real-time computer system that can locate and',
            "track a subject's head, and then recognize the person by comparing",
            'characteristics of the face to those of known individuals."',
        ]
        quote = Text("\n".join(quote_lines), font=Fonts.SERIF,
                     font_size=Sizes.PULL_QUOTE, color=Palette.INK,
                     slant="ITALIC", line_spacing=0.45)
        quote.scale(0.55)
        quote.move_to((0.0, 0.6, 0.0))

        # Attribution: mbox prevents LaTeX paragraph wrap. Render pe 1 linie
        # garantat. Scalez apoi cu scale_to_fit_width daca depaseste.
        attribution = Tex(
            tex_safe(r"\mbox{\textbf{TURK & PENTLAND} \; $\cdot$ \; \textit{Eigenfaces for Recognition} \; $\cdot$ \; MIT MEDIA LAB, 1991}"),
            color=Palette.INK_SOFT, font_size=20,
        )
        max_w = Layout.RIGHT_EDGE - Layout.LEFT_EDGE - 2 * Layout.MARGIN_X - 2.0
        if attribution.width > max_w:
            attribution.scale_to_fit_width(max_w)
        attribution.next_to(quote, DOWN, buff=0.6).align_to(quote, LEFT)

        # Comment: 3 linii Tex in VGroup, mai mare (32pt).
        comment = VGroup(
            Tex(tex_safe(r"Prima metodă practică de recunoaștere facială. Noi păstrăm ideea"),
                color=Palette.INK_MUTED, font_size=32),
            Tex(tex_safe(r"centrală (proiecția pe eigenfaces) și înlocuim clasificatorul cu"),
                color=Palette.INK_MUTED, font_size=32),
            Tex(tex_safe(r"un SVM cu kernel RBF."),
                color=Palette.INK_MUTED, font_size=32),
        ).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        comment.next_to(attribution, DOWN, buff=0.5).align_to(quote, LEFT)

        self.play(FadeIn(eb), run_time=0.5)
        self.play(Write(quote), run_time=2.5)
        self.play(FadeIn(attribution, shift=0.1 * DOWN), run_time=0.6)
        self.wait(0.4)
        self.play(FadeIn(comment, shift=0.1 * DOWN), run_time=0.8)
        self.wait(2.0)
        self.next_slide(notes=(
            "1991, MIT Media Lab. Turk si Pentland publica 'Eigenfaces for Recognition' - primul sistem care merge cvasi-real-time. "
            "Ideea CHEIE (non-math version): in loc sa comparam fete pixel cu pixel (ar fi un milion de comparatii), "
            "gasim cateva 'directii principale de variatie' intre fete - tip 'cat de mult variaza nasul', 'cat variaza fruntea' - "
            "si comparam doar acolo. Mult mai rapid. "
            "Noi pastram ideea (eigenfaces), dar inlocuim clasificatorul lor cu SVM cu kernel RBF (mai modern, mai robust). "
            "TRANZITIE (Partea II): 'Cum gasim aceste directii?'"
        ))

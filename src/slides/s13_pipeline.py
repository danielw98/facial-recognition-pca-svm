"""
Slide 13 - Pipeline complet (5 carduri orizontale).
Carduri mai mici, scalate sa incapa in frame-ul Manim de 14.22 wide.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from manim import (
    Write, FadeIn, MathTex, Text, Tex, VGroup, Rectangle,
    DOWN, UP, LEFT, RIGHT, ORIGIN,
)
from src.slides._core import SceneSlide
from src.slides._layout import slide_title
from src.slides._theme import Palette, Fonts, Sizes, Layout
from src.slides._tex_helpers import tex_safe


class S13Pipeline(SceneSlide):
    SECTION = "III  ·  Clasificarea cu SVM"

    def construct_content(self):
        title = slide_title("Pipeline complet.", font_size=Sizes.TITLE - 6,
                            with_accent_rule=True)
        title.scale(0.85)
        title.move_to((
            Layout.LEFT_EDGE + Layout.MARGIN_X + title.width / 2,
            Layout.TOP_EDGE - 1.4, 0.0,
        ))

        sub = Tex(tex_safe(r"\textit{De la imagine la identitate, cinci pași.}"),
                  color=Palette.INK_MUTED, font_size=28)
        sub.next_to(title, DOWN, buff=0.25).align_to(title, LEFT)

        # Five cards - smaller (2.0 width × 1.6 height) cu spacing 0.15
        steps = [
            ("i.",   "Imagine brută",       r"$50 \times 37$ pixeli"),
            ("ii.",  "Grayscale + CLAHE",   "normalizare contrast"),
            ("iii.", "PCA, 150 comp.",      "proiecție eigenfaces"),
            ("iv.",  r"SVM $\cdot$ RBF",     "one-vs-rest, 6 clasif."),
            ("v.",   "Identitate",          "clasă precisă"),
        ]

        CARD_W, CARD_H = 2.55, 1.85
        cards = VGroup()
        for i, (num, name, descr) in enumerate(steps):
            is_last = (i == len(steps) - 1)
            text_color_main = Palette.INK_ON_DARK if is_last else Palette.INK
            text_color_dim  = Palette.INK_MUTED_ON_DARK if is_last else Palette.INK_MUTED
            num_color = Palette.ACCENT_ON_DARK if is_last else Palette.ACCENT

            # Content is left-aligned and shifted RIGHT 0.20 from card edge,
            # so effective max text width is CARD_W - 0.20 - 0.10 = 2.25.
            MAX_TEXT_W = CARD_W - 0.30
            num_text = Tex(tex_safe(rf"\textit{{{num}}}"),
                           color=num_color, font_size=24)
            name_text = Tex(tex_safe(rf"\textbf{{{name}}}"),
                            color=text_color_main, font_size=24)
            if name_text.width > MAX_TEXT_W:
                name_text.scale_to_fit_width(MAX_TEXT_W)
            descr_text = Tex(tex_safe(descr),
                             color=text_color_dim, font_size=20)
            if descr_text.width > MAX_TEXT_W:
                descr_text.scale_to_fit_width(MAX_TEXT_W)
            content = VGroup(num_text, name_text, descr_text).arrange(
                DOWN, buff=0.14, aligned_edge=LEFT)

            bg = Rectangle(
                width=CARD_W, height=CARD_H,
                fill_color=(Palette.PAPER_DARK if is_last else Palette.PAPER_WARM),
                fill_opacity=1.0,
                stroke_color=Palette.RULE,
                stroke_width=1,
            )
            content.move_to(bg.get_center()).align_to(bg, LEFT).shift(RIGHT * 0.20)

            cards.add(VGroup(bg, content))

        cards.arrange(RIGHT, buff=0.18)
        cards.move_to((0.0, 0.0, 0.0))

        # Bottom: transformations footnote
        foot1 = MathTex(r"x \to z", font_size=30, color=Palette.ACCENT)
        foot1_lbl = Tex(tex_safe(r"în spațiul PCA"),
                        color=Palette.INK_MUTED, font_size=24)
        foot1_grp = VGroup(foot1, foot1_lbl).arrange(RIGHT, buff=0.25)

        foot2 = MathTex(r"z \to \hat{y}", font_size=30, color=Palette.ACCENT)
        foot2_lbl = Tex(tex_safe(r"prin kernel RBF"),
                        color=Palette.INK_MUTED, font_size=24)
        foot2_grp = VGroup(foot2, foot2_lbl).arrange(RIGHT, buff=0.25)

        feet = VGroup(foot1_grp, foot2_grp).arrange(RIGHT, buff=1.5)
        feet.move_to((0.0, -2.4, 0.0))

        self.play(Write(title), FadeIn(sub, shift=0.1 * UP), run_time=1.2)
        self.next_slide(notes=(
            "Pipeline COMPLET - 5 pasi de la imagine la identitate. "
            "1) Imagine bruta 50x37 pixeli. "
            "2) Grayscale + CLAHE - normalizare contrast. "
            "3) PCA cu 150 componente - x in R^1850 -> z in R^150 (proiectie pe eigenfaces). "
            "4) SVM cu kernel RBF - 6 clasificatori one-vs-rest (avem 6 persoane). "
            "5) Identitate - clasa cu scor maxim. "
            "DOUA TRANSFORMARI critice: x -> z prin PCA, z -> y prin RBF kernel. "
            "ANALOGIE non-math: ca o fabrica de procesare. La intrare = poza. La iesire = numele persoanei. "
            "Intre, fiecare statie face un pas specific - reducere de dimensiune, masurare distante in spatiu redus, "
            "votare in 6 clasificatori. Modelul nu e magic - e o secventa de transformari matematice clare."
        ))
        for card in cards:
            self.play(FadeIn(card, shift=0.2 * UP), run_time=0.4)
        self.next_slide()
        self.play(FadeIn(feet, shift=0.1 * UP), run_time=0.6)
        self.wait(1.5)
        self.next_slide()

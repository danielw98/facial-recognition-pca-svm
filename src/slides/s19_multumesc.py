"""
Slide 19 - Multumim. Intrebari? + QR catre site-ul live + link repo GitHub.

QR-ul e generat la render-time prin `qrcode` lib si afisat ca `ImageMobject`.
Layout: oglinda mcs s19_thank_you.py - bloc text stanga (Multumim/Intrebari +
URL + GitHub), QR pe dreapta, autori jos centru. Bookend cu cover-ul s01:
acelasi background PAPER_DARK, aceiasi autori, acelasi font display.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import numpy as np
from manim import (
    Text, Tex, ImageMobject, VGroup,
    FadeIn, UP, DOWN, LEFT,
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


SITE_URL  = "https://marv.danielwagner.ro"
SITE_TEXT = "marv.danielwagner.ro"
# TODO: confirma slug repo
GITHUB_URL = "github.com/danielw98/facial-recognition-pca-svm"


def _make_qr_array(url: str, box_size: int = 12, border: int = 2) -> np.ndarray:
    """Build a numpy RGB array for the QR code so ImageMobject can render it.

    fill = `Palette.INK_ON_DARK` (cream), back = `Palette.PAPER_DARK` (dark warm
    brown). RGB tuples ca sa evitam PIL color-name parsing quirks.
    """
    import qrcode
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=box_size,
        border=border,
    )
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color=(246, 242, 234), back_color=(42, 40, 36))
    img = img.convert("RGB")
    return np.array(img)


class S19Multumesc(SceneSlide):
    SECTION    = None
    WITH_FOOTER = False
    ON_DARK    = True

    def construct_content(self):
        # Headline stanga-sus: "Mulțumim." display + "Întrebări?" accent
        thanks = Text(
            "Mulțumim.",
            font=Fonts.SERIF_DISPLAY, font_size=Sizes.TITLE_HUGE - 4,
            color=Palette.INK_ON_DARK, weight="NORMAL",
        )
        thanks.move_to((-3.0, 1.9, 0.0))

        questions = Text(
            "Întrebări?",
            font=Fonts.SERIF, font_size=Sizes.TITLE - 4,
            color=Palette.ACCENT_ON_DARK, weight="MEDIUM",
        )
        questions.next_to(thanks, DOWN, buff=0.45).align_to(thanks, LEFT)

        # URL block - LaTeX MAI MARE (user request)
        url_label = Tex(
            _tex_safe(r"\textbf{demo live:}"),
            color=Palette.INK_MUTED_ON_DARK, font_size=34,
        )
        url_label.move_to((-3.0, -0.5, 0.0)).align_to(thanks, LEFT)

        url_text = Tex(
            _tex_safe(rf"\textbf{{{SITE_TEXT}}}"),
            color=Palette.ACCENT_ON_DARK, font_size=52,
        )
        url_text.next_to(url_label, DOWN, buff=0.22).align_to(url_label, LEFT)

        url_extra = Tex(
            _tex_safe(r"lucrarea completă \quad $\cdot$ \quad cod \quad $\cdot$ \quad referințe"),
            color=Palette.INK_MUTED_ON_DARK, font_size=28,
        )
        url_extra.next_to(url_text, DOWN, buff=0.20).align_to(url_label, LEFT)

        # Repo URL lasata cum era (link, font_size mic) - user spec
        repo_url = Tex(
            _tex_safe(rf"sursă: \texttt{{{GITHUB_URL}}}"),
            color=Palette.INK_ON_DARK, font_size=22,
        )
        repo_url.next_to(url_extra, DOWN, buff=0.30).align_to(url_label, LEFT)

        # Autori (jos centru) MARI - mirror s01 cover
        authors_row1 = Tex(
            _tex_safe(r"\textbf{WAGNER Ștefan-Daniel}"),
            color=Palette.INK_ON_DARK, font_size=34,
        )
        authors_row2 = Tex(
            _tex_safe(r"OLTEAN Dan-Gabriel \quad $\cdot$ \quad MATVEEV Victor-Nicolae"),
            color=Palette.INK_ON_DARK, font_size=30,
        )
        coord_line = Tex(
            _tex_safe(r"Coordonator: Conf.\ dr.\ Alina Claudia Petrescu-Niță \quad $\cdot$ \quad FSA, UNSTPB"),
            color=Palette.INK_ON_DARK, font_size=24,
        )
        authors_block = VGroup(authors_row1, authors_row2, coord_line).arrange(
            DOWN, buff=0.20,
        )
        authors_block.move_to((0.0, Layout.BOTTOM_EDGE + 0.85, 0.0))

        # QR pe dreapta
        qr_array = _make_qr_array(SITE_URL)
        qr = ImageMobject(qr_array)
        qr.set_width(3.4)
        qr.move_to((3.6, 0.3, 0.0))

        # qr_caption picat - call-to-action e deja in headline ("Scaneaza.").

        # Animatie - FadeIn secventiat, fara next_slide la final (ultimul slide)
        self.play(FadeIn(thanks, shift=0.2 * UP), run_time=0.7)
        self.play(FadeIn(questions, shift=0.2 * UP), run_time=0.5)
        self.play(FadeIn(url_label), FadeIn(url_text), FadeIn(url_extra),
                  run_time=0.6)
        self.play(FadeIn(repo_url), run_time=0.4)
        self.play(FadeIn(qr), run_time=0.7)
        self.play(FadeIn(authors_block), run_time=0.5)
        self.wait(2.5)
        self.next_slide(notes=(
            "**Scaneaza** - QR code spre marv.danielwagner.ro. "
            "Site live cu: eigenfaces interactive, metrici detaliate, matricea de confuzie, performanta per clasa, referat PDF, cod sursa pe GitHub. "
            "Va multumim pentru atentie. Suntem deschisi pentru intrebari. "
            "Q&A PREGATIRI - intrebari frecvente: "
            "1) **De ce 150 componente?** Pentru ~95% varianta cumulativa - reducere de la 1850 dimensiuni la 150. "
            "2) **De ce SVM peste KNN?** Margine maxima + soft margin pe date zgomotoase. SVM mai robust la outlieri. "
            "3) **Ce face whitening in PCA?** Rescaleaza componentele PCA - critic pentru kernel RBF (distantele devin comparabile pe toate axele). "
            "4) **Ce este kernel RBF?** Implicit, masoara distanta in spatiu infinit dimensional. exp(-gamma*||x-x'||^2). "
            "5) **Cum scaleaza la mai multe persoane?** SVM one-vs-rest scaleaza linear cu numarul de clase. "
            "Co-autori: Wagner (eu), Oltean, Matveev. Coordonator: conf. dr. Alina Claudia Petrescu-Nita."
        ))

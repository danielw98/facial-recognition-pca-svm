"""
Slide 01 - Cover (titlu).

Full-bleed dark slide. Title fades in with serif type, then authors/affiliation.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.slides._core import SceneSlide, FadeIn, VGroup, ORIGIN, UP, DOWN
from src.slides._theme import Palette, Fonts, Sizes, Layout
from manim import Text, Tex, Line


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


class S01Titlu(SceneSlide):
    SECTION    = None  # full-bleed
    WITH_FOOTER = False
    ON_DARK    = True

    def construct_content(self):
        # Eyebrow - LaTeX all-uppercase (nu \textsc - acela face small-caps,
        # cu M-ul mai mare decat restul). MakeUppercase produce litere mari
        # uniforme. Letter-spacing artificial via tracking ~ asemenea cu
        # Pango uppercase EYEBROW.
        eyebrow = Tex(
            _tex_safe(r"\MakeUppercase{Matematici aplicate în realitatea virtuală} \quad $\cdot$ \quad \MakeUppercase{2025-2026}"),
            color=Palette.INK_MUTED_ON_DARK, font_size=22,
        )
        eyebrow.move_to((0.0, Layout.TOP_EDGE - 0.7, 0.0))

        # Title block - Constantia display, NORMAL weight pentru aer si eleganta.
        title = VGroup(
            Text("Recunoaștere facială",
                 font=Fonts.SERIF_DISPLAY, font_size=Sizes.TITLE_HUGE - 8,
                 color=Palette.INK_ON_DARK, weight="NORMAL"),
            Text("cu PCA și SVM",
                 font=Fonts.SERIF_DISPLAY, font_size=Sizes.TITLE_HUGE - 8,
                 color=Palette.INK_ON_DARK, weight="NORMAL"),
        ).arrange(DOWN, buff=0.15).move_to((0.0, 1.4, 0.0))

        rule = Line((0.0, 0.0, 0.0), (1.8, 0.0, 0.0),
                    color=Palette.ACCENT_ON_DARK, stroke_width=4)
        rule.next_to(title, DOWN, buff=0.55)

        # Lead - LaTeX (TeX kerning). font_size 42 ≈ vizual cu Pango 32pt.
        lead = Tex(
            _tex_safe(r"\textit{Aplicații ale diagonalizării și descompunerii în valori singulare.}"),
            color=Palette.INK_MUTED_ON_DARK, font_size=42,
        )
        lead.next_to(rule, DOWN, buff=0.45)

        # Site demo URL - LaTeX (sticla acelasi optical size cu Pango BODY-2)
        site_url = Tex(
            _tex_safe(r"\textbf{demo live} \quad $\cdot$ \quad \texttt{marv.danielwagner.ro}"),
            color=Palette.ACCENT_ON_DARK, font_size=34,
        )
        site_url.next_to(lead, DOWN, buff=0.40)

        # Authors blocks - LaTeX (kerning curat la sizes mici).
        # Two coordinators: tight inner buff keeps them as one visual unit,
        # distinct from the author rows above (wider outer buff).
        coord_block = VGroup(
            Tex(_tex_safe(r"Coordonatori: Conf.\ dr.\ Alina Claudia Petrescu-Niță"),
                color=Palette.INK_MUTED_ON_DARK, font_size=22),
            Tex(_tex_safe(r"Drd.\ Aurelia-Mihaela Bodeanu"),
                color=Palette.INK_MUTED_ON_DARK, font_size=22),
        ).arrange(DOWN, buff=0.08, aligned_edge=Layout.LEFT_EDGE * 0)

        authors_left = VGroup(
            Tex(_tex_safe(r"\textbf{WAGNER Ștefan-Daniel}"),
                color=Palette.INK_ON_DARK, font_size=28),
            Tex(_tex_safe(r"\textbf{OLTEAN Dan-Gabriel} $\cdot$ \textbf{MATVEEV Victor-Nicolae}"),
                color=Palette.INK_ON_DARK, font_size=28),
            coord_block,
        ).arrange(DOWN, buff=0.16, aligned_edge=Layout.LEFT_EDGE * 0)

        authors_right = VGroup(
            Tex(_tex_safe(r"Facultatea de Științe Aplicate"),
                color=Palette.INK_ON_DARK, font_size=28),
            Tex(_tex_safe(r"Teoria Codării și Stocării Informației"),
                color=Palette.INK_ON_DARK, font_size=28),
            Tex(_tex_safe(r"Universitatea POLITEHNICA București"),
                color=Palette.INK_MUTED_ON_DARK, font_size=22),
        ).arrange(DOWN, buff=0.12)

        # Position author blocks at the very bottom (leaves room above for lead).
        # Right block keeps its center anchor near the bottom edge.
        authors_right.move_to((Layout.RIGHT_EDGE - Layout.MARGIN_X - authors_right.width / 2,
                               Layout.BOTTOM_EDGE + 0.7, 0.0))
        # Left block now carries two coordinator lines. Set x via center, then
        # align its BOTTOM to the right block's bottom so the extra line grows
        # upward instead of clipping past BOTTOM_EDGE (-4.0).
        authors_left.move_to((Layout.LEFT_EDGE + Layout.MARGIN_X + authors_left.width / 2,
                              Layout.BOTTOM_EDGE + 0.7, 0.0))
        authors_left.align_to(authors_right, DOWN)

        # Animate
        self.play(FadeIn(eyebrow, shift=0.2 * UP), run_time=0.6)
        self.play(FadeIn(title, shift=0.3 * UP), run_time=1.4)
        self.play(FadeIn(rule), run_time=0.5)
        self.play(FadeIn(lead), run_time=0.8)
        self.play(FadeIn(site_url), run_time=0.5)
        self.play(FadeIn(authors_left), FadeIn(authors_right), run_time=0.8)
        self.wait(1.5)
        self.next_slide(notes=(
            "Buna ziua. Va prezentam un proiect de **recunoastere faciala** in care aratam cum doua instrumente clasice de algebra liniara - "
            "**diagonalizarea matricei de covarianta** si **descompunerea in valori singulare** - rezolva in practica o problema reala. "
            "Eu sunt Daniel, alaturi de Dan si Victor. Coordonator: doamna conf. dr. Petrescu-Nita. "
            "ACCESS NON-MATH: pentru cine nu are background matematic - vom vedea cum o fotografie devine UN PUNCT intr-un spatiu, "
            "cum acel punct se traduce in IDENTITATE prin algebra, si cum aceleasi tehnici sunt folosite la Google PageRank, "
            "Netflix recomandari, JPEG, si chiar ecuatia lui Schrodinger din fizica cuantica. "
            "DEMO: pe marv.danielwagner.ro - site live cu eigenfaces interactive si metrici detaliate. "
            "Sub-titlul spune totul: aplicatii ale diagonalizarii si SVD. "
            "TRANZITIE (click): 'Hai sa incepem cu problema.'"
        ))
        # The cover ends as a single slide. Earlier we had next_slide() here
        # followed by FadeOut(everything) as an "organic" dark->dark
        # transition into s01b, but that left the presenter with an empty
        # faded slide they had to advance through. Now: cover holds, user
        # presses next once, cut directly to s01b (same PAPER_DARK BG).

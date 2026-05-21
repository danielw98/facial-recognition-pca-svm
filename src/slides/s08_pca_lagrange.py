"""
Slide 08 - PCA: derivare prin Lagrange (directia de varianta maxima).
Layout: 2 coloane - stanga badge+title+math chain (PROBLEMA/LAGRANGIAN/REZULTAT),
dreapta imagine pca_intuition (nor 2D + PC1/PC2) + caption italic dedesubt.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from manim import (
    Write, FadeIn, MathTex, Text, VGroup, ImageMobject, Group,
    DOWN, UP, LEFT, RIGHT,
)
from src.slides._core import SceneSlide
from src.slides._layout import slide_title, num_badge
from src.slides._theme import Palette, Fonts, Sizes, Layout


class S08PCALagrange(SceneSlide):
    SECTION = "II  ·  Reducerea dimensionalității"

    def construct_content(self):
        # ── LEFT column: badge + title + math chain ─────────────────────────
        badge = num_badge("§ 2")
        badge.move_to((Layout.LEFT_EDGE + Layout.MARGIN_X + badge.width / 2,
                       Layout.TOP_EDGE - 1.3, 0.0))

        title = Text("Direcția de varianță maximă.",
                     font=Fonts.SERIF, font_size=Sizes.TITLE - 8,
                     color=Palette.INK, weight="MEDIUM")
        title.scale(0.85)
        title.next_to(badge, DOWN, buff=0.25).align_to(badge, LEFT)

        from src.slides._tex_helpers import tex_safe as _ts
        from manim import Tex as _Tex
        def label_eq(label, formula, formula_color=None):
            l = _Tex(_ts(rf"\textbf{{\MakeUppercase{{{label}}}}}"),
                     color=Palette.INK_SOFT, font_size=22)
            f = MathTex(formula, font_size=36,
                        color=formula_color or Palette.INK)
            return VGroup(l, f).arrange(DOWN, buff=0.16, aligned_edge=LEFT)

        prob = label_eq("Problema", r"u_1 = \arg\max_{\|u\|=1} u^\top C u")
        lagr = label_eq("Lagrangian, derivare", r"2 C u - 2\lambda u = 0")
        rez  = label_eq("Rezultat", r"C u = \lambda u",
                        formula_color=Palette.ACCENT)

        col = VGroup(prob, lagr, rez).arrange(DOWN, buff=0.40, aligned_edge=LEFT)
        # Center math column in left half: x in [LEFT_EDGE+MARGIN_X, 0].
        col.move_to((
            Layout.LEFT_EDGE + Layout.MARGIN_X + col.width / 2,
            -0.6, 0.0,
        ))

        # ── RIGHT column: image + caption ───────────────────────────────────
        # pca_intuition.png regenerat: fara titlu/axe/spines, fundal paper,
        # PC1/PC2 in palette slides (ACCENT sienna / INK_MUTED gray). Aspect
        # ~1:1 dupa tight crop. Imaginea e mare (set_height 4.5) si centrata
        # vertical, sub linia titlului. Caption orizontal jos.
        img_path = Path(__file__).parent.parent.parent / \
            "web" / "static" / "generated" / "pca_intuition.png"
        img = ImageMobject(str(img_path))
        img.set_height(4.0)
        IMG_CENTER_X = +3.3
        # y=-0.3 deci top-ul imaginii e la +1.7 (sub baseline titlu ~+1.65)
        # si bottom la -2.3 (peste caption la -2.85).
        img.move_to((IMG_CENTER_X, -0.3, 0.0))

        # Caption sub imagine (era nota verticala pe dreapta in versiunea v1).
        caption = Text(
            "Varianța maximă  =  cea mai mare valoare proprie.",
            font=Fonts.SERIF, font_size=Sizes.SUBTITLE - 6,
            color=Palette.INK_MUTED, slant="ITALIC",
        )
        caption.scale(0.85)
        caption.move_to((IMG_CENTER_X, -2.85, 0.0))

        # ── Animations ──────────────────────────────────────────────────────
        # FadeIn pe titlu (in loc de Write) - Write are uneori un artefact de
        # bordaj la inceput de slide unde textul apare la opacitate full
        # pentru un frame inainte ca animatia stroke-by-stroke sa inceapa.
        self.play(FadeIn(badge), FadeIn(title), run_time=1.0)
        self.next_slide(notes=(
            "PCA via LAGRANGE - JUSTIFICAREA MATEMATICA a PCA-ului. "
            "PROBLEMA: gaseste directia unitara w care MAXIMIZEAZA varianta proiectiei datelor. "
            "Formal: max w^T C w cu constrangerea ||w|| = 1. "
            "INTUITIE non-math: imagineaza un nor de puncte in spatiu. Cauti axa pe care daca proiectezi punctele, "
            "ele se intind cel mai mult (varianta maxima). Asta e 'directia principala' a norului. "
            "TEHNICA: multiplicatori Lagrange. L(w, lambda) = w^T C w - lambda(w^T w - 1). "
            "Gradient zero => **C w = lambda w**. "
            "REZULTAT MAGIC: directia optima ESTE CHIAR un vector propriu al lui C. "
            "Varianta proiectiei = chiar valoarea proprie lambda. "
            "DEC ORDONAM valorile proprii descrescator. Primul vector propriu = directia de cea mai mare varianta. "
            "Al doilea = a doua. Si asa mai departe. **ASTA e PCA**. "
            "TRANZITIE: 'Cum arata acesti vectori proprii ca imagini? (eigenfaces)' -> s09."
        ))
        self.play(FadeIn(prob[0]), Write(prob[1]), run_time=1.0)
        self.next_slide()
        self.play(FadeIn(lagr[0]), Write(lagr[1]), run_time=1.0)
        self.next_slide()
        # Imaginea + caption apar odata cu REZULTAT: concluzia "Cu = lambda u"
        # se leaga vizual de directiile principale (PC1, PC2) din scatter -
        # ecuatia ESTE conditia ca u sa fie vector propriu al lui C.
        self.play(
            FadeIn(rez[0]), Write(rez[1]),
            FadeIn(img, shift=0.1 * UP),
            FadeIn(caption),
            run_time=1.2,
        )
        self.wait(1.8)
        self.next_slide()

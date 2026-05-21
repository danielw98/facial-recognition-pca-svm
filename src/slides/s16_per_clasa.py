"""
Slide 16 - Performanța per clasă (table 6 rows + media ponderată).
Title + subtitle clar separati. Tabelul incepe de la y ~ +0.5 in jos.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from manim import Write, FadeIn, Text, Line, VGroup, DOWN, UP, LEFT, RIGHT
import numpy as np
from src.slides._core import SceneSlide
from src.slides._layout import slide_title
from src.slides._theme import Palette, Fonts, Sizes, Layout


class S16PerClasa(SceneSlide):
    SECTION = "IV  ·  Rezultate"

    def construct_content(self):
        title = slide_title("Performanța per clasă.",
                            font_size=Sizes.TITLE - 8, with_accent_rule=True)
        title.scale(0.85)
        title.move_to((
            Layout.LEFT_EDGE + Layout.MARGIN_X + title.width / 2,
            Layout.TOP_EDGE - 1.4, 0.0,
        ))

        sub = Text("Precizia e uniformă. Recall-ul urmărește dimensiunea clasei.",
                   font=Fonts.SERIF, font_size=Sizes.SUBTITLE - 4,
                   color=Palette.INK_MUTED, slant="ITALIC").scale(0.85)
        sub.next_to(title, DOWN, buff=0.25).align_to(title, LEFT)

        # Tabel - sub subtitle, centrat orizontal
        header_cols = ["PERSOANĂ", "PRECIZIE", "RECALL", "F1", "SUPORT"]
        rows_data = [
            ("Ariel Sharon",      "1.000", "0.625", "0.769",  "16"),
            ("Colin Powell",      "0.811", "0.915", "0.860",  "47"),
            ("Donald Rumsfeld",   "0.905", "0.792", "0.844",  "24"),
            ("George W Bush",     "0.880", "0.972", "0.924", "106"),
            ("Gerhard Schroeder", "0.938", "0.682", "0.789",  "22"),
            ("Tony Blair",        "0.852", "0.793", "0.821",  "29"),
        ]
        total_data = ("Media ponderată", "0.879", "0.873", "0.869", "244")

        # Coloane: numele e left-aligned (pe x_left), numerele right-aligned
        # pe x_right ca sa se alinieze zecimalele.
        # cols defined as (x_anchor, alignment): "L" = left, "R" = right
        col_specs = [
            (-5.2, "L"),   # PERSOANĂ - left aligned, mai mult spatiu pt nume lungi
            (-0.7, "R"),   # PRECIZIE - right aligned at x_right
            ( 1.1, "R"),   # RECALL
            ( 2.7, "R"),   # F1
            ( 4.6, "R"),   # SUPORT
        ]
        font_size_h = 18
        font_size_r = 22

        def place_cell(text_obj, x, align):
            if align == "L":
                # Left-align: shift so left edge = x
                shift_x = x - text_obj.get_left()[0]
            else:
                # Right-align: shift so right edge = x
                shift_x = x - text_obj.get_right()[0]
            text_obj.shift(np.array([shift_x, 0, 0]))
            return text_obj

        # Calibri pentru tabel - render cleaner decat Segoe UI default sau
        # LaTeX la dimensiuni 18-22pt (user feedback).
        TABLE_FONT = "Calibri"

        def make_header():
            grp = VGroup()
            for (x, align), t in zip(col_specs, header_cols):
                lbl = Text(t, font=TABLE_FONT, font_size=font_size_h,
                           color=Palette.INK_SOFT, weight="MEDIUM")
                place_cell(lbl, x, align)
                grp.add(lbl)
            return grp

        def make_row(row, color_overrides=None):
            grp = VGroup()
            for (x, align), t in zip(col_specs, row):
                color = Palette.INK
                if color_overrides:
                    color = color_overrides.get(t, color)
                lbl = Text(t, font=TABLE_FONT, font_size=font_size_r,
                           color=color)
                place_cell(lbl, x, align)
                grp.add(lbl)
            return grp

        header = make_header()
        recall_overrides = {"0.625": Palette.ACCENT, "0.972": Palette.ACCENT}
        rows = [make_row(r, recall_overrides) for r in rows_data]
        total = make_row(total_data)
        for t in total:
            t.set_weight("BOLD")

        sep = Line((col_specs[0][0] - 0.4, 0.0, 0.0), (col_specs[-1][0] + 0.4, 0.0, 0.0),
                   color=Palette.RULE, stroke_width=1.0)

        stack = VGroup(header)
        for r in rows:
            stack.add(r)
        stack.add(sep)
        stack.add(total)
        stack.arrange(DOWN, buff=0.30)

        # Position table well below subtitle to avoid overlap
        stack.move_to((0.0, -1.0, 0.0))

        self.play(Write(title), FadeIn(sub, shift=0.1 * UP), run_time=1.2)
        self.next_slide(notes=(
            "Performanta per CLASA - confirma diagnosticul de pe s15. "
            "PRECIZIA este UNIFORMA peste clase (81%-100%). Cand modelul spune 'este X', are dreptate consistent. "
            "RECALL-ul urmareste numarul de exemple: 97% la Bush (106 imagini), 62% la Sharon (16 imagini). "
            "**MODELUL NU E PARTINITOR. DATASETUL ESTE.** "
            "Asta e diferenta intre algoritm slab si date dezechilibrate. Aici e DATE problem, nu MODEL problem. "
            "MEDIA PONDERATA: 87.9% precizie, 87.3% recall, F1 = 0.869. "
            "ANALOGIE non-math: profesorul (modelul) este corect cand spune ceva (precizie). "
            "Dar pierde unele exemple ale claselor mai rare (recall scazut pe clase mici)."
        ))
        self.play(FadeIn(header), run_time=0.4)
        self.play(*[FadeIn(r, shift=0.1 * UP) for r in rows],
                  run_time=1.2, lag_ratio=0.12)
        self.play(FadeIn(sep), FadeIn(total), run_time=0.6)
        self.wait(1.8)
        self.next_slide()

"""
Slide 17 - Concluzie + 5 aplicații (revealed one-by-one).

Narativ (per cererea utilizatorului):
  Phase 1: "Nu sunt doar exerciții pentru examenul de algebră liniară.
            Învățăm aceste lucruri cu un motiv."
  Phase 2: "Le aplicăm teoretic pe x, y, matrici teoretice -
            dar aplicațiile practice sunt în foarte multe domenii."
  Phase 3-7: cele 5 aplicații apar una câte una, cu next_slide() între ele.
             Anterioarele rămân pe ecran (acumulare).
  Phase 8: "Everything is maths, basically." + Mulțumim + autori.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from manim import (
    Write, FadeIn, Text, Line, VGroup, MathTex, Circle, Arrow, Dot,
    Rectangle, Polygon,
    DOWN, UP, LEFT, RIGHT, ORIGIN,
)
import numpy as np
from src.slides._core import SceneSlide
from src.slides._theme import Palette, Fonts, Sizes, Layout


class S17Concluzie(SceneSlide):
    SECTION    = None
    WITH_FOOTER = False
    ON_DARK    = False

    def construct_content(self):
        # ── Phase 1: title + first message ──────────────────────────────────
        from src.slides._tex_helpers import tex_safe
        from manim import Tex
        eb = Tex(tex_safe(r"\textbf{CONCLUZIE}"),
                 color=Palette.INK_SOFT, font_size=22)
        eb.move_to((0.0, Layout.TOP_EDGE - 0.7, 0.0))

        # msg1: 2 linii italic - LaTeX pentru kerning curat.
        from manim import VGroup as _VG
        msg1 = _VG(
            Tex(tex_safe(r"\textit{Nu sunt doar exerciții pentru}"),
                color=Palette.INK, font_size=44),
            Tex(tex_safe(r"\textit{examenul de algebră liniară.}"),
                color=Palette.INK, font_size=44),
        ).arrange(DOWN, buff=0.15)
        msg1.move_to((0.0, Layout.TOP_EDGE - 1.7, 0.0))

        msg1_sub = Tex(
            tex_safe(r"\textit{Învățăm aceste lucruri cu un motiv.}"),
            color=Palette.INK_MUTED, font_size=34,
        )
        msg1_sub.next_to(msg1, DOWN, buff=0.4)

        self.play(FadeIn(eb), run_time=0.5)
        self.play(Write(msg1), run_time=2.0)
        self.play(FadeIn(msg1_sub, shift=0.15 * UP), run_time=0.7)
        self.next_slide(notes=(
            "CONCLUZIE + APLICATII (slide-ul de inchidere). "
            "Mesajul cheie: tot ce am facut astazi (diagonalizare, Lagrange, valori proprii, kernel) "
            "**NU sunt doar exercitii pentru examenul de algebra liniara**. Invatam aceste lucruri cu UN MOTIV. "
            "5 APLICATII practice care urmeaza (click prin ele): "
            "1) **PROCESARE IMAGINI**: JPEG foloseste DCT (descompunere in valori singulare implicit). "
            "2) **RECOMANDARI**: Netflix, Spotify folosesc SVD pe matrice utilizator-continut. "
            "3) **MOTOARE CAUTARE**: PageRank-ul Google = VECTORUL PROPRIU al lantului Markov pe graful linkurilor. "
            "4) **MECANICA CUANTICA**: ecuatia Schrödinger H*psi = E*psi e LITERAL o problema de valori proprii. "
            "5) **VIBRATII + SISTEME DINAMICE**: modurile proprii ale unei structuri = vectorii proprii ai matricei de rigiditate. "
            "INCHIDERE: 'Everything is maths, basically. Multumim pentru atentie.' PAUZA 2-3s inainte de Multumim."
        ))

        # ── Phase 2: second message (replace first ones) ────────────────────
        msg2 = _VG(
            Tex(tex_safe(r"\textit{Algebra liniară le formalizează: spații vectoriale,}"),
                color=Palette.INK_MUTED, font_size=28),
            Tex(tex_safe(r"\textit{baze ortogonale, valori proprii, diagonalizare.}"),
                color=Palette.INK_MUTED, font_size=28),
        ).arrange(DOWN, buff=0.12)
        msg2.move_to([0, 2.3, 0])

        msg2_sub = _VG(
            Tex(tex_safe(r"\textit{Dar aplicațiile lor practice sunt}"),
                color=Palette.INK, font_size=34),
            Tex(tex_safe(r"\textit{în foarte multe domenii.}"),
                color=Palette.INK, font_size=34),
        ).arrange(DOWN, buff=0.14)
        msg2_sub.next_to(msg2, DOWN, buff=0.4)

        self.play(
            FadeIn(msg2, shift=0.2 * DOWN),
            FadeIn(msg2_sub, shift=0.15 * UP),
            *[m.animate.set_opacity(0) for m in [msg1, msg1_sub, eb]],
            run_time=1.0,
        )
        self.next_slide()

        # ── Phase 3-7: applications appear one-by-one ───────────────────────
        # Toate randurile au exact 4 sloturi (icon, name, math, note) ca sa
        # se alinieze pe coloane. Pentru randurile fara math pedagogica
        # adaugam ecuatii fundamentale relevante (SVD trunchiat, problema
        # generalizata de valori proprii).
        apps_data = [
            ("face",   "Procesarea imaginilor",
             r"A \approx U_k \Sigma_k V_k^\top",
             "PCA pe fețe  ·  JPEG / DCT  ·  denoise prin SVD"),
            ("matrix", "Recomandări & filtrare colaborativă",
             r"X \approx U \Sigma V^\top",
             "pe matrice user-item (Netflix, Spotify)"),
            ("graph",  "Motoare de căutare",
             r"\pi = M^\top \pi",
             "vector propriu al lanțului Markov (PageRank)"),
            ("wave",   "Mecanică cuantică",
             r"H\psi = E\psi",
             "ecuația Schrödinger - aceeași formă"),
            ("spring", "Vibrații & sisteme dinamice",
             r"K v = \lambda M v",
             "moduri proprii  ·  poduri, control automat"),
        ]
        # Build cells separat pe coloane, calculam latimi fixe per coloana,
        # asezam manual ca sa avem grid stricta. NU folosim
        # VGroup.arrange(aligned_edge=LEFT) - icoanele au latimi diferite
        # si arrange aliniaza bbox-urile, ceea ce trage randurile lateral.
        cells_per_row = []
        for icon_kind, name, math, note in apps_data:
            cells_per_row.append(self._app_cells(icon_kind, name, math, note))

        col_widths = [
            max(c[i].width for c in cells_per_row)
            for i in range(4)
        ]
        col_gap = 0.40
        row_gap = 0.65   # vertical center-to-center distance per row
        total_w = sum(col_widths) + col_gap * 3
        x_origin = -total_w / 2  # leftmost x of grid

        n_rows = len(cells_per_row)
        rows = []
        for r_idx, cells in enumerate(cells_per_row):
            # Row baseline y: r_idx=0 e cel mai sus, descrescator.
            row_y = (n_rows - 1) / 2 * row_gap - r_idx * row_gap
            x = x_origin
            row = VGroup()
            for c_idx, cell in enumerate(cells):
                # col 0 (icon) centered in column slot; col 1-3 left-aligned
                # (start at column origin, not centered around it).
                if c_idx == 0:
                    cx = x + col_widths[c_idx] / 2
                else:
                    cx = x + cell.width / 2
                cell.move_to((cx, row_y, 0.0))
                row.add(cell)
                x += col_widths[c_idx] + col_gap
            rows.append(row)

        apps_grp = VGroup(*rows)
        # Frame width is 14.22 units; the longest note "PCA pe fete · JPEG /
        # DCT · denoise prin SVD" pushes the grid past the right edge. Scale
        # the whole grid down so it fits with a small margin on each side.
        MAX_GRID_W = 13.0
        if apps_grp.width > MAX_GRID_W:
            apps_grp.scale_to_fit_width(MAX_GRID_W)
        # Center the entire grid horizontally; shift down slightly to leave
        # room for the top messages.
        apps_grp.shift(np.array([0.0, -0.7, 0.0]))

        # Move messages up to make room
        self.play(
            msg2.animate.move_to([0, 3.3, 0]).scale(0.85),
            msg2_sub.animate.move_to([0, 2.5, 0]).scale(0.85),
            run_time=0.5,
        )

        # Reveal each row one at a time, with next_slide between each
        for row in rows:
            self.play(FadeIn(row, shift=0.2 * UP), run_time=0.7)
            self.next_slide()

        # ── Phase 8: closing message + thanks ───────────────────────────────
        # Hide messages + apps, show centered closing
        closing_msg = Text(
            "Everything is maths, basically.",
            font=Fonts.SERIF, font_size=Sizes.PULL_QUOTE,
            color=Palette.ACCENT, slant="ITALIC", weight="MEDIUM",
        ).scale(0.7)
        closing_msg.move_to((0.0, 1.0, 0.0))

        sep_rule = Line((0.0, 0.0, 0.0), (1.5, 0.0, 0.0),
                        color=Palette.ACCENT, stroke_width=2.5)
        sep_rule.move_to((0.0, 0.0, 0.0))

        thanks = Text("Mulțumim pentru atenție.",
                      font=Fonts.SERIF, font_size=Sizes.PULL_QUOTE - 8,
                      color=Palette.INK, slant="ITALIC").scale(0.7)
        thanks.move_to((0.0, -0.8, 0.0))

        # Autori - layout user-specified: 3 randuri centrate.
        # Row 1: WAGNER Stefan-Daniel
        # Row 2: OLTEAN Dan-Gabriel · MATVEEV Victor-Nicolae
        # Row 3 (jos): UNSTPB · 2026
        author_wagner = Tex(
            tex_safe(r"\textbf{WAGNER Stefan-Daniel}"),
            color=Palette.INK_SOFT, font_size=32,
        )
        author_others = Tex(
            tex_safe(r"\mbox{\textbf{OLTEAN Dan-Gabriel} \quad $\cdot$ \quad \textbf{MATVEEV Victor-Nicolae}}"),
            color=Palette.INK_SOFT, font_size=28,
        )
        authors_row_b = Tex(
            tex_safe(r"UNSTPB \quad $\cdot$ \quad 2026"),
            color=Palette.INK_SOFT, font_size=22,
        )
        authors_names = _VG(author_wagner, author_others).arrange(DOWN, buff=0.22)
        authors = _VG(authors_names, authors_row_b).arrange(DOWN, buff=0.40)
        # Mut autori MULT mai jos sa nu se suprapuna cu "Mulțumim pentru atenție."
        # (thanks e la y=-0.8). authors block ~1.5 unit inalt -> center -2.6
        authors.move_to((0.0, -2.7, 0.0))

        self.play(
            *[m.animate.set_opacity(0) for m in [msg2, msg2_sub]],
            *[r.animate.set_opacity(0) for r in rows],
            run_time=0.6,
        )
        self.play(Write(closing_msg), run_time=1.5)
        self.play(FadeIn(sep_rule), run_time=0.4)
        self.play(FadeIn(thanks, shift=0.1 * UP), run_time=0.6)
        self.play(FadeIn(authors, shift=0.05 * UP), run_time=0.5)
        self.wait(3.0)

    # ── Helpers ─────────────────────────────────────────────────────────────

    def _app_cells(self, icon_kind: str, name: str, math: str,
                   note: str) -> list:
        """Build the 4 cells for an apps row (icon, name, math, note).

        Always returns exactly 4 mobjects so grid columns can align by
        index. Empty math/note strings would break alignment; we require
        non-empty math here.
        """
        icon = self._icon(icon_kind)
        n = Text(name, font=Fonts.SERIF, font_size=Sizes.SUBTITLE - 4,
                 color=Palette.INK).scale(0.75)
        m = MathTex(math, font_size=28, color=Palette.INK_MUTED)
        t = Text(note, font=Fonts.SANS, font_size=Sizes.SMALL,
                 color=Palette.INK_SOFT, slant="ITALIC")
        return [icon, n, m, t]

    def _icon(self, kind: str) -> VGroup:
        return {
            "face":   self._icon_face,
            "matrix": self._icon_matrix,
            "graph":  self._icon_graph,
            "wave":   self._icon_wave,
            "spring": self._icon_spring,
        }[kind]()

    def _icon_face(self) -> VGroup:
        head = Circle(radius=0.20, color=Palette.ACCENT, stroke_width=2.0,
                      fill_opacity=0)
        eye_l = Dot((-0.07, 0.04, 0.0), radius=0.022, color=Palette.ACCENT)
        eye_r = Dot(( 0.07, 0.04, 0.0), radius=0.022, color=Palette.ACCENT)
        mouth = Line((-0.06, -0.07, 0.0), (0.06, -0.07, 0.0),
                     color=Palette.ACCENT, stroke_width=2.0)
        return VGroup(head, eye_l, eye_r, mouth)

    def _icon_matrix(self) -> VGroup:
        dots = VGroup()
        for r in range(3):
            for c in range(3):
                d = Dot((c * 0.10 - 0.10, r * 0.10 - 0.10, 0.0),
                        radius=0.025, color=Palette.ACCENT)
                dots.add(d)
        return dots

    def _icon_graph(self) -> VGroup:
        nodes = [Dot(p, radius=0.04, color=Palette.ACCENT)
                 for p in [(-0.15, 0.10, 0.0), (0.15, 0.10, 0.0),
                           (-0.10, -0.12, 0.0), (0.12, -0.12, 0.0)]]
        edges = [
            Line(nodes[0].get_center(), nodes[1].get_center(),
                 color=Palette.ACCENT, stroke_width=1.5),
            Line(nodes[0].get_center(), nodes[2].get_center(),
                 color=Palette.ACCENT, stroke_width=1.5),
            Line(nodes[1].get_center(), nodes[3].get_center(),
                 color=Palette.ACCENT, stroke_width=1.5),
            Line(nodes[2].get_center(), nodes[3].get_center(),
                 color=Palette.ACCENT, stroke_width=1.5),
        ]
        return VGroup(*edges, *nodes)

    def _icon_wave(self) -> VGroup:
        pts = [(x, 0.06 * np.sin(x * 18), 0.0)
               for x in np.linspace(-0.20, 0.20, 30)]
        seg = VGroup()
        for i in range(len(pts) - 1):
            seg.add(Line(pts[i], pts[i + 1],
                         color=Palette.ACCENT, stroke_width=2.0))
        return seg

    def _icon_spring(self) -> VGroup:
        box = Rectangle(width=0.10, height=0.10,
                        stroke_color=Palette.ACCENT, stroke_width=2.0,
                        fill_color=Palette.ACCENT, fill_opacity=0.2)
        box.move_to((0.13, 0.0, 0.0))
        zig_pts = [(-0.18, 0.0, 0.0), (-0.13, 0.06, 0.0), (-0.08, -0.06, 0.0),
                   (-0.03, 0.06, 0.0), (0.02, -0.06, 0.0), (0.07, 0.0, 0.0)]
        zig = VGroup()
        for i in range(len(zig_pts) - 1):
            zig.add(Line(zig_pts[i], zig_pts[i + 1],
                         color=Palette.ACCENT, stroke_width=2.0))
        return VGroup(zig, box)

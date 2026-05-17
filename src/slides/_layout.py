"""
Reusable layout helpers - return Manim mobjects ready to .add() to a Slide.

Per user request, the new presentation has minimal chrome and a "natural-flow"
feel - NO slide numbers. We only render:
  - an optional small section indicator at top-left (e.g. "II - PCA")
  - an optional thin rule below the indicator
  - an optional footer with project name + university (very subtle)

For full-bleed slides (cover, section dividers, concluzie) skip chrome entirely.
"""

from manim import (
    Text, Line, VGroup, MathTex, Tex,
    LEFT, RIGHT, UP, DOWN, ORIGIN, UL, UR, DL, DR,
)
from ._theme import Palette, Fonts, Sizes, Layout
from ._tex_helpers import tex_safe


# ── Section indicator (top-left) ────────────────────────────────────────────

def section_label(section_text: str, on_dark: bool = False) -> VGroup:
    """LaTeX section eyebrow (top-left). Tight kerning, fara Pango bug.

    Note: \\textcommabelow{T/S} nu renderaza in cmr font la uppercase, deci
    Ț/Ș din SECTION uppercase apar ca T/S simple. Acceptabil.
    """
    color = Palette.INK_SOFT if not on_dark else Palette.INK_MUTED_ON_DARK
    # Substituim · Unicode cu math \cdot (Tex default font nu are · glyph)
    txt = section_text.upper().replace("·", r"$\cdot$")
    label = Tex(
        tex_safe(rf"\textbf{{{txt}}}"),
        color=color, font_size=18,
    )
    label.move_to([Layout.LEFT_EDGE + Layout.MARGIN_X + label.width / 2,
                   Layout.HEADER_Y, 0])
    return VGroup(label)


# ── Rule lines ──────────────────────────────────────────────────────────────

def horizontal_rule(y: float = Layout.HEADER_RULE_Y, on_dark: bool = False) -> Line:
    """A thin separator rule across the slide width (minus margins)."""
    color = Palette.RULE if not on_dark else Palette.INK_MUTED_ON_DARK
    return Line(
        [Layout.LEFT_EDGE + Layout.MARGIN_X,  y, 0],
        [Layout.RIGHT_EDGE - Layout.MARGIN_X, y, 0],
        color=color,
        stroke_width=1.2,
        stroke_opacity=0.55,
    )


# ── Footer ──────────────────────────────────────────────────────────────────

def footer(left_text: str = "Recunoastere faciala  ·  PCA + SVM",
           right_text: str = "UNSTPB  ·  2026",
           on_dark: bool = False) -> VGroup:
    """
    Very subtle footer at bottom of slide. Two text fragments left/right aligned.
    Skip on full-bleed slides.
    """
    color = Palette.INK_SOFT if not on_dark else Palette.INK_MUTED_ON_DARK
    # LaTeX kerning tight. \mbox{} previne paragraph wrap.
    # Substituim · Unicode cu math \cdot (Tex default font fara · glyph).
    _lt = left_text.upper().replace("·", r"$\cdot$")
    _rt = right_text.upper().replace("·", r"$\cdot$")
    L = Tex(tex_safe(rf"\mbox{{\textbf{{{_lt}}}}}"),
            color=color, font_size=16)
    R = Tex(tex_safe(rf"\mbox{{\textbf{{{_rt}}}}}"),
            color=color, font_size=16)
    L.move_to([Layout.LEFT_EDGE + Layout.MARGIN_X + L.width / 2,
               Layout.FOOTER_Y, 0])
    R.move_to([Layout.RIGHT_EDGE - Layout.MARGIN_X - R.width / 2,
               Layout.FOOTER_Y, 0])
    return VGroup(L, R)


# ── Title block (top of slide) ──────────────────────────────────────────────

def slide_title(text: str, *, font_size: int = Sizes.TITLE,
                color=None, italic: bool = False,
                with_accent_rule: bool = False) -> VGroup:
    """
    Slide title in serif. Optionally paired with a short accent-color rule beneath.
    """
    color = color or Palette.INK
    slant = "ITALIC" if italic else "NORMAL"
    title = Text(text, font=Fonts.SERIF, font_size=font_size,
                 color=color, weight="MEDIUM", slant=slant)
    out = VGroup(title)

    if with_accent_rule:
        rule = Line([0, 0, 0], [1.2, 0, 0],
                    color=Palette.ACCENT, stroke_width=2.5)
        rule.next_to(title, DOWN, buff=0.20).align_to(title, LEFT)
        out.add(rule)

    return out


def lead_text(text: str, *, color=None) -> Text:
    """Italic serif lead/subtitle line."""
    color = color or Palette.INK_MUTED
    return Text(text, font=Fonts.SERIF, font_size=Sizes.SUBTITLE,
                color=color, slant="ITALIC")


def eyebrow(text: str, *, color=None):
    """Small uppercase eyebrow label (e.g., 'CONCLUZIE'). LaTeX rendering."""
    color = color or Palette.INK_SOFT
    txt = text.upper().replace("·", r"$\cdot$")
    return Tex(tex_safe(rf"\textbf{{{txt}}}"),
               color=color, font_size=22)


def num_badge(label: str, *, color=None) -> Text:
    """Small numeric badge like '§ 3' or '§ 2'."""
    color = color or Palette.ACCENT
    return Text(label, font=Fonts.SERIF, font_size=Sizes.BADGE,
                color=color, slant="ITALIC")


# ── Full chrome bundle ──────────────────────────────────────────────────────

def chrome(section: str | None = None, *, with_footer: bool = True,
           on_dark: bool = False) -> VGroup:
    """
    Convenience: section indicator + horizontal rule + footer in one VGroup.
    Pass section=None for full-bleed slides; just call this and add() to scene.
    """
    parts = []
    if section is not None:
        parts.append(section_label(section, on_dark=on_dark))
        parts.append(horizontal_rule(on_dark=on_dark))
    if with_footer:
        parts.append(footer(on_dark=on_dark))
    return VGroup(*parts)


# ── Section divider helper (for slides like s04, s10) ──────────────────────

def section_divider_block(numeral_roman: str, part_label: str, title: str,
                          subtitle: str = "") -> VGroup:
    """
    Big roman numeral + 'Partea a N-a' label + section title + optional subtitle.
    Used for full-bleed section divider slides.
    """
    eb = eyebrow(part_label, color=Palette.INK_MUTED_ON_DARK)
    tt = Text(title, font=Fonts.SERIF, font_size=Sizes.TITLE,
              color=Palette.INK_ON_DARK, weight="MEDIUM")
    eb.move_to(ORIGIN)
    tt.next_to(eb, DOWN, buff=0.45).align_to(eb, LEFT)

    rom = Text(numeral_roman, font=Fonts.SERIF, font_size=240,
               color=Palette.ACCENT_ON_DARK, slant="ITALIC", weight="MEDIUM")
    rom.set_opacity(0.9)
    # Roman numeral lives bottom-right, reduced opacity
    rom.move_to([Layout.RIGHT_EDGE - 1.4, Layout.BOTTOM_EDGE + 1.2, 0])

    out = VGroup(eb, tt)
    out.move_to([Layout.LEFT_EDGE + Layout.MARGIN_X + 2.5,
                 Layout.TOP_EDGE - Layout.MARGIN_Y - 0.8, 0])
    out.shift(LEFT * 0)  # left-aligned

    if subtitle:
        sub = lead_text(subtitle, color=Palette.INK_MUTED_ON_DARK)
        sub.move_to([Layout.LEFT_EDGE + Layout.MARGIN_X + 2.5,
                     Layout.BOTTOM_EDGE + Layout.MARGIN_Y + 0.7, 0])
        sub.scale(0.65)
        return VGroup(out, rom, sub)

    return VGroup(out, rom)

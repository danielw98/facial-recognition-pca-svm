"""
Theme constants for the Manim presentation.

Palette + typography pulled from the existing prezentare.html bundle so the
Manim version is visually continuous with the original. If Cormorant Garamond
or Inter aren't installed, Pango falls back to system serif/sans (a Pango
warning prints but render works fine).

To install the matching fonts on Windows:
  https://fonts.google.com/specimen/Cormorant+Garamond -> download ZIP -> right-click TTFs -> Install
  https://fonts.google.com/specimen/Inter             -> same
"""

from manim import ManimColor


# ── Palette ─────────────────────────────────────────────────────────────────
# (matches :root variables in web/static/prezentare.html bundle CSS)

class Palette:
    BG          = ManimColor("#f6f2ea")  # paper - default slide background
    INK         = ManimColor("#1a1815")  # primary text / lines
    INK_MUTED   = ManimColor("#5a564f")  # secondary text
    INK_SOFT    = ManimColor("#8b8579")  # tertiary text (eyebrows, footers)
    RULE        = ManimColor("#d7d1c3")  # separator lines
    ACCENT      = ManimColor("#8a3b1f")  # burnt sienna - emphasis, accents
    ACCENT_SOFT = ManimColor("#f3e5dd")  # rgba(138,59,31,0.08) approx flat
    PAPER_WARM  = ManimColor("#efe9dc")  # alt panel background
    PAPER_DARK  = ManimColor("#2a2824")  # dark slides (cover, dividers)

    # Convenience: map dark-slide companions
    INK_ON_DARK         = ManimColor("#f6f2ea")
    INK_MUTED_ON_DARK   = ManimColor("#a8a298")
    ACCENT_ON_DARK      = ManimColor("#c5613e")  # slightly lighter sienna for dark BG


# ── Typography ──────────────────────────────────────────────────────────────

class Fonts:
    # Cambria (body / math italic / safe diacritice), Constantia (display - cover
    # + Part dividers), Segoe UI (UI text - captions, footer, badges; sharp si
    # legibil). Toate proportionale - distantare naturala, fara senzatie de
    # text-monospace impraştiat. JetBrains Mono ramane disponibil daca apare
    # un caz specific in viitor; momentan: Cascadia Mono pentru cod.
    SERIF         = "Cambria"
    SERIF_DISPLAY = "Constantia"
    SANS          = "Segoe UI"
    MONO          = "Cascadia Mono"


class Sizes:
    """
    Pixel sizes from the bundle CSS, scaled for Manim's frame_width = 14.22 units.
    Bundle slide is 1920px wide -> ratio ~135 px per Manim unit.
    Manim Text font_size is in points (~ 1 pt = 1.33 px), so divide bundle px by ~1.4
    for visually similar size at 1080p output. We tune by eye.
    """
    TITLE_HUGE   = 96   # cover only
    TITLE        = 64   # content slide title (bundle is 96px)
    SUBTITLE     = 36   # lead text, slide subtitle (bundle is 40px italic)
    BODY         = 26   # paragraph body
    SMALL        = 22   # secondary annotations
    EYEBROW      = 20   # uppercase context labels (e.g. "PARTEA II")
    BADGE        = 24   # numeric badges like "§ 3"
    CAPTION      = 18   # very small annotations under figures
    PULL_QUOTE   = 48   # large statement on cover/concluzie
    AUTHORS      = 22


# ── Layout constants ─────────────────────────────────────────────────────────

class Layout:
    """Manim frame coordinates (frame_width=14.22, frame_height=8.0)."""
    # Edges
    LEFT_EDGE   = -7.11
    RIGHT_EDGE  =  7.11
    TOP_EDGE    =  4.00
    BOTTOM_EDGE = -4.00

    # Safe content margins (where chrome lives)
    MARGIN_X = 0.55         # horizontal page margin
    MARGIN_Y = 0.40         # vertical page margin

    # Header / footer band y-coordinates (matches bundle's header-strip / footer)
    HEADER_Y = 3.50         # header strip baseline
    FOOTER_Y = -3.65        # footer baseline
    HEADER_RULE_Y = 3.32    # underline below header text
    FOOTER_RULE_Y = -3.50   # overline above footer text


# ── Convenience: Cormorant fallback chain ───────────────────────────────────

def serif_font():
    """Returns the serif font name to use. Override here if you install a different font."""
    return Fonts.SERIF


def sans_font():
    return Fonts.SANS

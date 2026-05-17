"""
Shared base helpers for all slide scenes.

BasicSlide handles common setup (background color, optional chrome) so each
s##_*.py file only contains content logic.

If you need extra-low-level helpers (matrix utilities, image-array conversions),
they're imported here from src.animations._core where they already live, so we
don't duplicate.
"""

import sys
from pathlib import Path

# Make `src` importable when manim runs the file directly (Manim Sideview
# starts the process from the file's directory; we need project root in path).
_ROOT = Path(__file__).resolve().parent.parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from manim import (
    Scene, FadeIn, FadeOut, VGroup, Group,
    LEFT, RIGHT, UP, DOWN, ORIGIN,
)
from manim_slides import Slide, ThreeDSlide

from src.slides._theme import Palette
from src.slides._layout import chrome


class BasicSlide(Slide):
    """
    Default slide: cream background, optional section indicator + footer.

    Subclasses set:
      SECTION   = "II  ·  Reducerea dimensionalitatii"   # or None for full-bleed
      WITH_FOOTER = True                                  # default
      ON_DARK   = False                                   # use True for cover/dividers/concluzie

    and override `construct_content(self)` instead of `construct(self)`.
    """

    SECTION:    str | None = None
    WITH_FOOTER: bool      = True
    ON_DARK:     bool      = False

    def construct(self):
        # Skip reverse-video generation across the whole deck. manim-slides
        # issue #540 makes large per-slide concats fail with av EINVAL on
        # Windows (LQ in particular), and the reverse pass is what blows
        # the mux state. Trade-off: revealjs Up-arrow ("play backward")
        # falls back to jumping to slide start instead of playing in
        # reverse. Acceptable for a forward-only presentation. Per-slide
        # override: set `self.skip_reversing = False` in construct_content
        # if a specific scene actually needs reverse playback.
        self.skip_reversing = True

        # Background
        bg = Palette.PAPER_DARK if self.ON_DARK else Palette.BG
        self.camera.background_color = bg

        # Chrome (section indicator + footer)
        if self.SECTION is not None or self.WITH_FOOTER:
            self._chrome = chrome(
                section=self.SECTION,
                with_footer=self.WITH_FOOTER,
                on_dark=self.ON_DARK,
            )
            self.add(self._chrome)
        else:
            self._chrome = None

        # Hand off to the slide's content
        self.construct_content()

    def construct_content(self):
        """Override in subclasses."""
        raise NotImplementedError(
            f"{self.__class__.__name__} must override construct_content()"
        )


# Alias whose name contains the literal substring "Scene" so that the VS Code
# Manim Sideview extension's class regex (\w*Scene\w*) detects subclasses of
# BasicSlide. Slide files that want Sideview support should subclass
# SceneSlide instead of BasicSlide; the runtime behaviour is identical.
SceneSlide = BasicSlide


class BasicThreeDSlide(ThreeDSlide):
    """Same contract as BasicSlide but inherits from manim_slides.ThreeDSlide.

    Use for any slide that needs 3D camera moves (Z-axis, oblique views,
    parametric surfaces). Chrome (section indicator + footer) is added in
    screen-fixed mode so it never rotates with the camera.
    """

    SECTION:    str | None = None
    WITH_FOOTER: bool      = True
    ON_DARK:     bool      = False

    def construct(self):
        # See note in BasicSlide.construct on skip_reversing.
        self.skip_reversing = True

        bg = Palette.PAPER_DARK if self.ON_DARK else Palette.BG
        self.camera.background_color = bg

        if self.SECTION is not None or self.WITH_FOOTER:
            self._chrome = chrome(
                section=self.SECTION,
                with_footer=self.WITH_FOOTER,
                on_dark=self.ON_DARK,
            )
            # In 3D scenes, chrome must be screen-fixed so the camera
            # rotation does not tip the header/footer text.
            self.add_fixed_in_frame_mobjects(self._chrome)
        else:
            self._chrome = None

        self.construct_content()

    def construct_content(self):
        raise NotImplementedError(
            f"{self.__class__.__name__} must override construct_content()"
        )


# Re-export common things so slide files can `from src.slides._core import ...`
__all__ = [
    "BasicSlide", "SceneSlide", "Slide",
    "BasicThreeDSlide", "ThreeDSlide",
    "FadeIn", "FadeOut", "VGroup", "Group",
    "LEFT", "RIGHT", "UP", "DOWN", "ORIGIN",
    "Palette",
]

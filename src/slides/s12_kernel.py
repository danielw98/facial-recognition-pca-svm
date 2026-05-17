"""
Slide 12 - Kernel trick: 3D paraboloid lift.

Rescriere completa fata de v1 (2D side-by-side). Acum folosim ThreeDSlide:
spatiul original e planul xy (z=0), iar spatiul de trasaturi e paraboloidul
z = x^2 + y^2. Punctele "se ridica" din plan pe paraboloid (forward phi),
apoi "coboara" inapoi (inverse phi^-1). Loop x2 pentru a fixa bidirectia.

Camera flow:
  Beat 1 (top-down):   phi=0       - vedem planul ca 2D
  Beat 2 (oblique):    phi=65deg   - apare paraboloid + axa z
  Beat 3 (forward):    puncte se ridica + plan separator z = R^2 apare
  Beat 4 (inverse):    puncte coboara + planul dispare
  Beat 5 (loop):       din nou forward+inverse, mai rapid
  Beat 6 (formula):    camera revine top-down, surface fade, K(x,x') apare
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import numpy as np
from manim import (
    ThreeDAxes, Dot3D, Surface, ParametricFunction, DashedLine,
    Circle, Annulus, DashedVMobject,
    MathTex, Text, VGroup,
    FadeIn, FadeOut, Create, Write, LaggedStart, Flash, Indicate,
    TransformFromCopy,
    rate_functions,
    UP, DOWN, LEFT, RIGHT, OUT, IN, ORIGIN, DEGREES,
)
from src.slides._core import BasicThreeDSlide
from src.slides._theme import Palette, Fonts, Sizes, Layout


C_A = Palette.INK            # Class A (interior)
C_B = Palette.ACCENT         # Class B (exterior)
FILL_A = Palette.INK
FILL_B = Palette.ACCENT


class S12Kernel(BasicThreeDSlide):
    SECTION    = None
    WITH_FOOTER = False
    ON_DARK    = False

    def construct_content(self):
        # ── 1. Data ─────────────────────────────────────────────────────────
        rng = np.random.default_rng(7)
        n_A = 18
        radii_A  = rng.uniform(0.10, 0.65, n_A)
        angles_A = rng.uniform(0, 2 * np.pi, n_A)
        pts_A = np.stack([radii_A * np.cos(angles_A),
                          radii_A * np.sin(angles_A)], axis=1)

        n_B = 24
        # Max radius 1.4 (was 1.65) so all class-B dots project onto a
        # paraboloid with u_range ±1.5 (z up to 2.25).
        radii_B  = rng.uniform(1.05, 1.4, n_B)
        angles_B = rng.uniform(0, 2 * np.pi, n_B)
        pts_B = np.stack([radii_B * np.cos(angles_B),
                          radii_B * np.sin(angles_B)], axis=1)

        BOUNDARY_R = 0.85
        Z_PLANE    = BOUNDARY_R ** 2   # = 0.7225

        # ── 2. 3D axes ──────────────────────────────────────────────────────
        # x/y_length 4 (was 5) shrinks the xy plane footprint at top-down.
        # z_length 2.4 (was 3.4) compresses the paraboloid's vertical screen
        # projection at the tilted oblique view. Together with u_range=+-1.5
        # below, the paraboloid silhouette tops out around scene y=+1.6,
        # well below the eyebrow at y=+3.65 - and well above the bottom
        # band y=-2.85 where all the captions live.
        # Axes BIGGER (x/y_length 5.5 vs 4.0) - 2D footprint mai mare,
        # ocupa mai mult din ecran in top-down view (user request).
        # z_length 3.0 (vs 2.4) face paraboloid mai inalt vizibil in oblique.
        axes = ThreeDAxes(
            x_range=[-2, 2, 1],
            y_range=[-2, 2, 1],
            z_range=[0, 4, 1],
            x_length=5.5,
            y_length=5.5,
            z_length=3.0,
            axis_config={
                "color": Palette.INK_SOFT,
                "stroke_width": 1.2,
                "include_ticks": False,
            },
        )
        axes.shift(UP * 0.2)

        # ── 3. xy-plane regions (disc A, ring B) ────────────────────────────
        # Compute screen radii from axes (preserves z=0 placement).
        r_disc   = np.linalg.norm(axes.c2p(BOUNDARY_R, 0, 0) - axes.c2p(0, 0, 0))
        # 1.55 ≈ max(radii_B) + small margin, so ring covers all class-B dots.
        r_outer  = np.linalg.norm(axes.c2p(1.55, 0, 0) - axes.c2p(0, 0, 0))
        disc_A = Circle(radius=r_disc, color=FILL_A,
                        stroke_width=0, fill_opacity=0.18)
        disc_A.move_to(axes.c2p(0, 0, 0))
        ring_B = Annulus(inner_radius=r_disc,
                         outer_radius=r_outer * 1.02,
                         color=FILL_B, stroke_width=0, fill_opacity=0.18)
        ring_B.move_to(axes.c2p(0, 0, 0))

        # Dashed circle = boundary in 2D space
        boundary_solid = Circle(radius=r_disc, color=Palette.INK_MUTED,
                                stroke_width=1.5)
        boundary_solid.move_to(axes.c2p(0, 0, 0))
        boundary_dashed = DashedVMobject(boundary_solid, num_dashes=24,
                                          dashed_ratio=0.5)

        # ── 4. Dots in xy-plane (z=0) ───────────────────────────────────────
        dots_A = VGroup(*[
            Dot3D(point=axes.c2p(x, y, 0), color=C_A,
                  radius=0.07, fill_opacity=0.95)
            for x, y in pts_A
        ])
        dots_B = VGroup(*[
            Dot3D(point=axes.c2p(x, y, 0), color=C_B,
                  radius=0.07, fill_opacity=0.95)
            for x, y in pts_B
        ])

        # ── 5. Paraboloid surface z = x^2 + y^2 ─────────────────────────────
        # u/v_range ±1.7 - acopera toti punctele B (max radii_B=1.4) cu margin.
        paraboloid = Surface(
            lambda u, v: axes.c2p(u, v, u ** 2 + v ** 2),
            u_range=[-1.7, 1.7],
            v_range=[-1.7, 1.7],
            resolution=(28, 28),
            fill_color=Palette.ACCENT,
            fill_opacity=0.22,
            stroke_color=Palette.INK_MUTED,
            stroke_width=0.6,
        )
        # Clip the surface visually by hiding where z > z_range max (3.5).
        # ManiCE supports checkerboard_colors for shading.
        paraboloid.set_style(stroke_opacity=0.6)

        # ── 6. Separating plane at z = Z_PLANE ──────────────────────────────
        # Disc plane of radius PLANE_R_DISPLAY (extended past BOUNDARY_R=0.85
        # so the viewer sees the disc is part of a wider hyperplane), centered
        # at z=Z_PLANE. The `intersection_ring` at r=BOUNDARY_R sits prominently
        # inside the disc, marking the geometric intersection with the
        # paraboloid bowl. The old +-1.5 square hung outside the bowl cross-
        # section and read as floating at z~0 instead of at the intersection
        # level.
        PLANE_R_DISPLAY = 1.4
        r_plane_screen = np.linalg.norm(
            axes.c2p(PLANE_R_DISPLAY, 0, 0) - axes.c2p(0, 0, 0)
        )
        sep_plane = Circle(
            radius=r_plane_screen,
            color=Palette.ACCENT_ON_DARK,
            stroke_width=1.8,
            fill_color=Palette.ACCENT,
            fill_opacity=0.28,
        )
        sep_plane.move_to(axes.c2p(0, 0, Z_PLANE))

        # ── 6b. Intersection ring (plane ∩ paraboloid) ──────────────────────
        # Where the separating plane cuts the paraboloid, we get a circle of
        # radius BOUNDARY_R at height Z_PLANE. Its projection onto xy is the
        # boundary circle - this is the preimage phi^-1(plane).
        intersection_ring = ParametricFunction(
            lambda t: axes.c2p(
                BOUNDARY_R * np.cos(t),
                BOUNDARY_R * np.sin(t),
                Z_PLANE,
            ),
            t_range=[0, 2 * np.pi],
            color=Palette.ACCENT,
            stroke_width=5.5,
        )
        # Vertical dashed drop-lines from intersection ring down to xy-plane.
        # Show that the 3D ring projects onto the 2D boundary circle.
        N_DROPS = 16
        drop_lines = VGroup(*[
            DashedLine(
                axes.c2p(BOUNDARY_R * np.cos(t),
                         BOUNDARY_R * np.sin(t), Z_PLANE),
                axes.c2p(BOUNDARY_R * np.cos(t),
                         BOUNDARY_R * np.sin(t), 0.0),
                color=Palette.ACCENT, stroke_width=1.3,
                dash_length=0.10, dashed_ratio=0.55,
            )
            for t in np.linspace(0, 2 * np.pi, N_DROPS, endpoint=False)
        ])
        # Preimage circle in xy-plane (sits ON TOP of the existing dashed
        # boundary so the viewer sees them overlap). Solid + accent stroke.
        preimage_circle = ParametricFunction(
            lambda t: axes.c2p(
                BOUNDARY_R * np.cos(t),
                BOUNDARY_R * np.sin(t),
                0.0,
            ),
            t_range=[0, 2 * np.pi],
            color=Palette.ACCENT,
            stroke_width=4.0,
        )
        preimage_lbl = MathTex(
            r"\varphi^{-1}(H) = \{x : \|x\| = R\}",
            font_size=24, color=Palette.ACCENT,
        )

        # ── 7. Screen-fixed headers + kernel formula ────────────────────────
        # Eyebrow stays at the very top as a small tag (tiny, no risk of
        # paraboloid collision). EVERYTHING else lives in the bottom band
        # at y=-2.85 - below the xy plane at phi=0 (axes extends to y=-2.4)
        # and below the paraboloid rim at phi=65 (top ~y=+1.6, front ~y=-1.4).
        from src.slides._tex_helpers import tex_safe as _ts
        from manim import Tex as _Tex
        eyebrow = _Tex(_ts(r"\textbf{KERNEL TRICK}"),
                       color=Palette.INK_SOFT, font_size=22)
        eyebrow.move_to((0.0, Layout.TOP_EDGE - 0.35, 0.0))

        BOTTOM_BAND_Y = -3.20

        # Captions narative (fade-swap intre beats). LaTeX pentru kerning curat.
        cap_question = _Tex(
            _ts(r"\textit{Nu putem separa liniar. Ce graniță am putea trage?}"),
            color=Palette.INK_MUTED, font_size=30,
        )
        cap_question.move_to((0.0, BOTTOM_BAND_Y, 0.0))

        cap_answer = _Tex(
            _ts(r"\textit{Un cerc - dar e o graniță liniară în alt spațiu?}"),
            color=Palette.INK_MUTED, font_size=30,
        )
        cap_answer.move_to((0.0, BOTTOM_BAND_Y, 0.0))

        cap_feature = MathTex(
            r"\text{Spatiul de trasaturi: } \varphi(x) = (x_1, x_2, \|x\|^2)"
            r" \;\Longrightarrow\; \text{linear separabil}",
            font_size=26, color=Palette.INK_MUTED,
        )
        cap_feature.move_to((0.0, BOTTOM_BAND_Y, 0.0))

        # phi label - small badge near the dots during lift
        phi_lbl = MathTex(r"\varphi", font_size=40, color=Palette.ACCENT)
        phi_inv_lbl = MathTex(r"\varphi^{-1}", font_size=40,
                               color=Palette.ACCENT)

        # Kernel formula block - same bottom-band slot as cap_feature.
        # cap_feature fades out as kernel_block fades in (beat 6).
        kernel_eq = MathTex(
            r"K(x, x') = \langle \varphi(x), \varphi(x') \rangle "
            r"= \exp\!\big(-\gamma \|x - x'\|^2\big)",
            font_size=30, color=Palette.INK,
        )
        kernel_note = MathTex(
            r"\text{Calculam direct } K(x, x'),"
            r"\; \text{nu construim } \varphi.",
            font_size=20, color=Palette.INK_MUTED,
        )
        kernel_block = VGroup(kernel_eq, kernel_note).arrange(DOWN, buff=0.15)
        kernel_block.move_to((0.0, BOTTOM_BAND_Y, 0.0))

        # ── BEAT 1a: Provocare 2D ───────────────────────────────────────────
        # Doar puncte + axe pe fundal neutru. NU disc/ring colorate, NU cerc.
        # Invitam spectatorul sa intrebe "ce granita am putea trage?"
        self.set_camera_orientation(phi=0 * DEGREES, theta=-90 * DEGREES,
                                    zoom=1.0)
        self.add_fixed_in_frame_mobjects(eyebrow, cap_question)
        self.play(FadeIn(eyebrow), FadeIn(cap_question), run_time=0.6)
        self.play(FadeIn(axes), run_time=0.5)
        self.play(LaggedStart(*[FadeIn(d) for d in [*dots_A, *dots_B]],
                              lag_ratio=0.04), run_time=1.4)
        self.wait(1.2)  # pauza narativa pt gandire
        self.next_slide()

        # ── BEAT 1b: Raspuns - apare cercul ────────────────────────────────
        # Cercul dashed e prima propunere. Discul + inelul ne-colorate (faint)
        # ca sa nu strice fundalul neutru; doar boundary subliniat.
        self.add_fixed_in_frame_mobjects(cap_answer)
        self.play(FadeOut(cap_question), FadeIn(cap_answer), run_time=0.4)
        self.play(Create(boundary_dashed), run_time=1.0)
        self.next_slide()

        # ── BEAT 2: Tilt camera + paraboloid creste ────────────────────────
        # frame_center=UP*0.6 shifteaza focal-ul camerei in sus => xy-plane
        # apare in jumatatea inferioara a ecranului, lasand spatiu sus pt
        # paraboloid. AICI E "transitia planului mai jos" - via camera, nu
        # via shift axes (mentine alinierea dots/axes).
        self.move_camera(phi=65 * DEGREES, theta=-65 * DEGREES,
                         frame_center=UP * 0.6,
                         run_time=1.6, rate_func=rate_functions.smooth)
        self.add_fixed_in_frame_mobjects(cap_feature)
        self.play(FadeOut(cap_answer), FadeIn(cap_feature),
                  Create(paraboloid),
                  run_time=1.4)
        self.next_slide()

        # ── BEAT 3: forward phi (lift onto paraboloid) ──────────────────────
        # Compute target positions on paraboloid.
        targets_A = [axes.c2p(x, y, x ** 2 + y ** 2) for x, y in pts_A]
        targets_B = [axes.c2p(x, y, x ** 2 + y ** 2) for x, y in pts_B]
        # phi label in the upper-right corner, above the paraboloid silhouette
        # (paraboloid top ~y=+1.6, eyebrow at y=+3.65, so y=+2.6 sits in the
        # narrow band between them on the right edge).
        phi_lbl.move_to((Layout.RIGHT_EDGE - 1.8, 2.6, 0.0))
        self.add_fixed_in_frame_mobjects(phi_lbl)

        lift_anims = []
        for d, t in zip(dots_A, targets_A):
            lift_anims.append(d.animate.move_to(t))
        for d, t in zip(dots_B, targets_B):
            lift_anims.append(d.animate.move_to(t))

        self.play(
            FadeIn(phi_lbl),
            LaggedStart(*lift_anims, lag_ratio=0.02),
            FadeIn(sep_plane),
            run_time=2.6, rate_func=rate_functions.smooth,
        )
        self.next_slide()

        # ── BEAT 3b: intersect-then-map-back ────────────────────────────────
        # The story this beat tells: feature-space separator (plane H) cuts
        # the paraboloid in a circle. That circle, mapped back to original
        # 2D space via phi^-1, IS the decision boundary. Sequence:
        #   1. intersection_ring appears on the paraboloid at z = Z_PLANE
        #   2. drop_lines fan down as radial projection rays
        #   3. TransformFromCopy(intersection_ring, preimage_circle) - a copy
        #      of the 3D ring physically descends onto the xy-plane (the
        #      original stays at z=Z_PLANE so both are visible)
        #   4. Flash on the landed boundary anchors the eye
        self.add_fixed_in_frame_mobjects(preimage_lbl)
        # Just below phi_lbl (y=+2.6), still above the paraboloid silhouette.
        preimage_lbl.move_to((Layout.RIGHT_EDGE - 2.0, 2.0, 0.0))
        self.play(Create(intersection_ring), run_time=1.0)
        self.play(
            LaggedStart(*[Create(d) for d in drop_lines], lag_ratio=0.04),
            run_time=1.8,
        )
        self.play(
            TransformFromCopy(intersection_ring, preimage_circle),
            FadeIn(preimage_lbl),
            run_time=1.2,
        )
        self.play(Flash(preimage_circle, color=Palette.ACCENT,
                         line_length=0.18, num_lines=18,
                         flash_radius=r_disc + 0.25),
                  run_time=0.8)
        self.next_slide()

        # ── BEAT 4: inverse phi^-1 (drop back) ──────────────────────────────
        # IMPORTANT: do NOT call remove_fixed_in_frame_mobjects on phi_lbl or
        # preimage_lbl before fading them - stripping the screen-fixed status
        # mid-animation causes the mobject to revert to a 3D-positioned
        # object that the camera tilt then distorts. They're about to fade
        # out anyway, so just FadeOut them while they stay fixed-in-frame.
        phi_inv_lbl.move_to((Layout.RIGHT_EDGE - 1.8, 2.6, 0.0))
        self.add_fixed_in_frame_mobjects(phi_inv_lbl)

        drop_anims = []
        for d, p in zip(dots_A, pts_A):
            drop_anims.append(d.animate.move_to(axes.c2p(*p, 0)))
        for d, p in zip(dots_B, pts_B):
            drop_anims.append(d.animate.move_to(axes.c2p(*p, 0)))

        self.play(
            FadeOut(phi_lbl), FadeIn(phi_inv_lbl),
            LaggedStart(*drop_anims, lag_ratio=0.02),
            FadeOut(sep_plane),
            FadeOut(intersection_ring),
            FadeOut(drop_lines),
            FadeOut(preimage_circle),
            FadeOut(preimage_lbl),
            run_time=2.0, rate_func=rate_functions.smooth,
        )
        self.next_slide()

        # ── BEAT 5: loop one more time (faster) ─────────────────────────────
        # Both phi_lbl and phi_inv_lbl are already fixed-in-frame from beats 3
        # and 4 (we never removed that status). Just FadeOut / FadeIn to swap.
        lift_anims2 = []
        for d, t in zip(dots_A, targets_A):
            lift_anims2.append(d.animate.move_to(t))
        for d, t in zip(dots_B, targets_B):
            lift_anims2.append(d.animate.move_to(t))
        self.play(
            FadeOut(phi_inv_lbl), FadeIn(phi_lbl),
            LaggedStart(*lift_anims2, lag_ratio=0.015),
            FadeIn(sep_plane),
            run_time=1.5, rate_func=rate_functions.smooth,
        )
        # Second inverse - quicker
        drop_anims2 = []
        for d, p in zip(dots_A, pts_A):
            drop_anims2.append(d.animate.move_to(axes.c2p(*p, 0)))
        for d, p in zip(dots_B, pts_B):
            drop_anims2.append(d.animate.move_to(axes.c2p(*p, 0)))
        self.play(
            FadeOut(phi_lbl), FadeIn(phi_inv_lbl),
            LaggedStart(*drop_anims2, lag_ratio=0.015),
            FadeOut(sep_plane),
            run_time=1.5, rate_func=rate_functions.smooth,
        )
        self.next_slide()

        # ── BEAT 6: camera back top-down + kernel formula ───────────────────
        self.move_camera(phi=0 * DEGREES, theta=-90 * DEGREES,
                         run_time=1.4, rate_func=rate_functions.smooth)
        # Hide paraboloid + phi label. cap_feature fades out, kernel_block
        # takes the bottom-band slot at y=-2.85 as the closing conclusion.
        # No cap_original return - the kernel formula IS the conclusion.
        self.add_fixed_in_frame_mobjects(kernel_block)
        self.play(
            FadeOut(paraboloid),
            FadeOut(phi_inv_lbl),
            FadeOut(cap_feature),
            FadeIn(kernel_block, shift=0.2 * UP),
            run_time=1.4,
        )
        self.wait(2.0)

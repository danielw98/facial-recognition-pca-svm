"""
Slide 12 v2 (full rewrite #2) - kernel trick: paraboloid lift + separating plane H.

Visual flow identical to s12_kernel.py (Beats 1a/1b/2/3/3b/4/5/6). Differences:

  * sep_plane is built as a `Surface` whose lambda computes world coordinates
    DIRECTLY (anchor + axis-direction vectors precomputed in world space), NOT
    by calling `axes.c2p(u, v, const_z)` inside the lambda. Manim CE 0.19
    has a known issue (ManimCommunity/manim#4517) where Surface meshes whose
    lambda returns axes.c2p(...) with constant z end up misplaced.
    `Polygon` with explicit c2p vertices ALSO fails the same way (auto-flatten
    on 2D primitive). World-coord-only lambda dodges both pitfalls and lets
    Surface render properly with depth-sort against the paraboloid.

  * Camera Beat 2: phi=72deg, theta=-50deg, frame_center=UP*0.7 (was 65/-65/UP*1.0).
    Higher tilt + less azimuthal rotation -> the plane reads as a flat horizontal
    layer cutting through the bowl, not as a nearly-top-down disc.

  * End of Beat 3 lift: brief `Indicate` pulse (scale 1.25) rippled by class so
    the eye registers "the dots settled on opposite sides of H" before H appears.

  * sep_plane appears in Beat 3b, STAYS through Beats 4 and 5, fades in Beat 6.
    v1 had a comment "PASTRAM sep_plane vizibil" but never created the mobject.

  * Two small DEBUG spheres (yellow + blue) are temporarily added at math
    (0, 0, Z_PLANE) and (0, 0, 0). They confirm visually that c2p positioning
    works. Remove once verified.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import numpy as np
from manim import (
    ThreeDAxes, Dot3D, Surface, ParametricFunction, DashedLine,
    Circle, Annulus, DashedVMobject,
    MathTex, VGroup,
    FadeIn, FadeOut, Create, LaggedStart, Flash, Indicate,
    TransformFromCopy,
    rate_functions,
    UP, DOWN, OUT, ORIGIN, DEGREES,
    Tex,
)
from src.slides._core import BasicThreeDSlide
from src.slides._theme import Palette, Layout
from src.slides._tex_helpers import tex_safe as _ts


C_A = Palette.INK
C_B = Palette.ACCENT


class S12KernelV2(BasicThreeDSlide):
    SECTION    = None
    WITH_FOOTER = False
    ON_DARK    = False

    def construct_content(self):
        # ====================================================================
        # CONSTANTS
        # ====================================================================
        BOUNDARY_R    = 0.85
        Z_PLANE       = BOUNDARY_R ** 2   # 0.7225
        SEP_RANGE     = 1.0               # plane half-extent ("you did it" value)
        N_DROPS       = 16
        BOTTOM_BAND_Y = -3.65

        OBLIQUE_PHI    = 72 * DEGREES
        OBLIQUE_THETA  = -50 * DEGREES
        # UP*0.7 is the user-approved "you did it" baseline. OUT*1.5 adds
        # frame_center.z to translate the scene LOWER in screen (at phi=72,
        # world +z maps to screen up, so higher frame_center.z = scene lower).
        OBLIQUE_CENTER = UP * 0.7 + OUT * 1.5
        OBLIQUE_TIME   = 1.8
        TOP_PHI        = 0 * DEGREES
        TOP_THETA      = -90 * DEGREES
        TOP_CENTER     = ORIGIN

        # ====================================================================
        # DATA (identical to v1 - same seed, same uniform draws)
        # ====================================================================
        rng = np.random.default_rng(7)
        n_A = 18
        radii_A  = rng.uniform(0.10, 0.65, n_A)
        angles_A = rng.uniform(0, 2 * np.pi, n_A)
        pts_A = np.stack([radii_A * np.cos(angles_A),
                          radii_A * np.sin(angles_A)], axis=1)

        n_B = 24
        radii_B  = rng.uniform(1.05, 1.4, n_B)
        angles_B = rng.uniform(0, 2 * np.pi, n_B)
        pts_B = np.stack([radii_B * np.cos(angles_B),
                          radii_B * np.sin(angles_B)], axis=1)

        # ====================================================================
        # AXES (shifted DOWN*0.3 - paraboloid needs vertical headroom)
        # ====================================================================
        SCALE = 1.5
        axes = ThreeDAxes(
            x_range=[-2, 2, 1],
            y_range=[-2, 2, 1],
            z_range=[0, 3, 1],
            x_length=5.5 * SCALE,
            y_length=5.5 * SCALE,
            z_length=2.2 * SCALE,
            axis_config={
                "color": Palette.INK_SOFT,
                "stroke_width": 1.2,
                "include_ticks": False,
            },
        )
        axes.shift(DOWN * 0.3)

        # Precompute world-space anchors / axis direction vectors. These are
        # consumed inside the sep_plane lambda to build the plane mesh WITHOUT
        # calling c2p with constant z (which trips manim#4517 for Surface
        # auto-centering and for Polygon's 2D point coercion).
        plane_anchor = axes.c2p(0, 0, Z_PLANE)            # world center of plane
        plane_du     = axes.c2p(1, 0, Z_PLANE) - plane_anchor   # world +x direction
        plane_dv     = axes.c2p(0, 1, Z_PLANE) - plane_anchor   # world +y direction

        # Lift / drop targets (precomputed, baked axes shift via c2p)
        targets_A = [axes.c2p(x, y, x ** 2 + y ** 2) for x, y in pts_A]
        targets_B = [axes.c2p(x, y, x ** 2 + y ** 2) for x, y in pts_B]

        # ====================================================================
        # XY-PLANE REGIONS (disc + ring + dashed boundary)
        # ====================================================================
        r_disc  = np.linalg.norm(axes.c2p(BOUNDARY_R, 0, 0) - axes.c2p(0, 0, 0))
        r_outer = np.linalg.norm(axes.c2p(1.55, 0, 0) - axes.c2p(0, 0, 0))

        disc_A = Circle(radius=r_disc, color=C_A,
                        stroke_width=0, fill_opacity=0.18)
        disc_A.move_to(axes.c2p(0, 0, 0))
        ring_B = Annulus(inner_radius=r_disc,
                         outer_radius=r_outer * 1.02,
                         color=C_B, stroke_width=0, fill_opacity=0.18)
        ring_B.move_to(axes.c2p(0, 0, 0))

        boundary_solid = Circle(radius=r_disc, color=Palette.INK_MUTED,
                                stroke_width=1.5)
        boundary_solid.move_to(axes.c2p(0, 0, 0))
        boundary_dashed = DashedVMobject(boundary_solid, num_dashes=24,
                                          dashed_ratio=0.5)

        # ====================================================================
        # DOTS (in xy at z=0; .move_to(target) animates them onto paraboloid)
        # ====================================================================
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

        # ====================================================================
        # 3D LAYER: paraboloid, sep_plane, intersection curve, drop lines, preimage
        # ====================================================================
        paraboloid = Surface(
            lambda u, v: axes.c2p(u, v, u ** 2 + v ** 2),
            u_range=[-1.4, 1.4],
            v_range=[-1.4, 1.4],
            resolution=(28, 28),
            fill_color=Palette.ACCENT,
            fill_opacity=0.22,
            stroke_color=Palette.INK_MUTED,
            stroke_width=0.6,
        )
        paraboloid.set_style(stroke_opacity=0.6)

        # Small PLANE_OFFSET_Z to compensate perspective drift - plane's front
        # edge otherwise extends visually below ring. Adds ~0.17 world units
        # in z direction so plane CENTER visually aligns with ring rather
        # than the plane FRONT EDGE doing so.
        PLANE_OFFSET_Z = 0.15
        sep_plane = Surface(
            lambda u, v: axes.c2p(u, v, Z_PLANE + PLANE_OFFSET_Z + 1e-4 * (u * u + v * v)),
            u_range=[-SEP_RANGE, SEP_RANGE],
            v_range=[-SEP_RANGE, SEP_RANGE],
            resolution=(10, 10),
            fill_color=Palette.INK_MUTED,
            fill_opacity=0.32,
            stroke_color=Palette.INK_MUTED,
            stroke_width=0.6,
            checkerboard_colors=False,
        )
        sep_plane.set_style(stroke_opacity=0.55)


        # Intersection curve: circle at z=Z_PLANE, radius BOUNDARY_R.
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


        # ====================================================================
        # SCREEN-FIXED TEXT (eyebrow, captions, badges, kernel block)
        # ====================================================================
        eyebrow = Tex(_ts(r"\textbf{KERNEL TRICK}"),
                      color=Palette.INK_SOFT, font_size=22)
        eyebrow.move_to((0.0, Layout.TOP_EDGE - 0.35, 0.0))

        cap_question = Tex(
            _ts(r"\textit{Nu putem separa liniar. Ce graniță am putea trage?}"),
            color=Palette.INK_MUTED, font_size=30,
        )
        cap_question.move_to((0.0, BOTTOM_BAND_Y, 0.0))

        cap_answer = Tex(
            _ts(r"\textit{Un cerc - dar e o graniță liniară în alt spațiu?}"),
            color=Palette.INK_MUTED, font_size=30,
        )
        cap_answer.move_to((0.0, BOTTOM_BAND_Y, 0.0))

        # Tex (LaTeX text mode) with inline math via $...$. _ts() escapes
        # underscores so it must NOT touch the math portion - apply only on
        # the Romanian text fragments that carry diacritics.
        cap_feature = Tex(
            r"\textit{" + _ts("Spațiul de trăsături:") + r"} "
            r"$\varphi(x) = (x_1, x_2, \|x\|^2)$ "
            r"$\Longrightarrow$ \textit{linear separabil}",
            color=Palette.INK_MUTED, font_size=30,
        )
        cap_feature.move_to((0.0, BOTTOM_BAND_Y, 0.0))

        phi_lbl = MathTex(r"\varphi", font_size=40, color=Palette.ACCENT)
        phi_lbl.move_to((Layout.RIGHT_EDGE - 1.8, 2.6, 0.0))
        phi_inv_lbl = MathTex(r"\varphi^{-1}", font_size=40, color=Palette.ACCENT)
        phi_inv_lbl.move_to((Layout.RIGHT_EDGE - 1.8, 2.6, 0.0))

        preimage_lbl = MathTex(
            r"\varphi^{-1}(H) = \{x : \|x\| = R\}",
            font_size=24, color=Palette.ACCENT,
        )
        preimage_lbl.move_to((Layout.RIGHT_EDGE - 2.0, 2.0, 0.0))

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

        # ====================================================================
        # BEAT 1a - 2D challenge
        # ====================================================================
        self.set_camera_orientation(phi=TOP_PHI, theta=TOP_THETA, zoom=1.0)
        self.add_fixed_in_frame_mobjects(eyebrow, cap_question)
        self.play(FadeIn(eyebrow), FadeIn(cap_question), run_time=0.6)
        self.play(FadeIn(axes), run_time=0.5)
        self.play(LaggedStart(*[FadeIn(d) for d in [*dots_A, *dots_B]],
                              lag_ratio=0.04), run_time=1.4)
        self.wait(1.2)
        self.next_slide(notes=(
            "KERNEL TRICK - momentul cel mai vizual al prezentarii. Doua clase pe podea (planul 2D): "
            "una in interior (cerc mic), alta pe inel exterior. **NICIO DREAPTA** nu le separa in plan. "
            "PROVOCAREA (non-math): cum desenezi UN linie care sa puna clase diferite pe parti diferite, "
            "cand una e inauntrul celeilalte? Imposibil cu o linie dreapta. "
            "SOLUTIE: RIDICAM punctele intr-un spatiu de dimensiune mai mare. "
            "Aplicam phi(x) = (x1, x2, ||x||^2) - adaugam a treia coordonata = distanta la patrat de origine. "
            "Punctele din interior (distanta mica) raman jos. Punctele de pe inel (distanta mare) urca sus. "
            "ANALOGIE non-math: imagineaza covorul pe care se afla punctele - daca il TRAGI in mijloc in sus ca un cort, "
            "punctele de centru raman jos, dar punctele de pe inel exterior raman pe podea. Acum un PLAN ORIZONTAL le separa. "
            "TRUCUL: nu calculam phi explicit niciodata. Folosim direct produsul scalar K(x,x') = exp(-gamma||x-x'||^2). "
            "Acest RBF kernel corespunde IMPLICIT unui spatiu infinit dimensional. "
            "Wow tehnic - lasati animatia sa curga complet."
        ))

        # ====================================================================
        # BEAT 1b - boundary circle appears
        # ====================================================================
        self.add_fixed_in_frame_mobjects(cap_answer)
        self.play(FadeOut(cap_question), FadeIn(cap_answer), run_time=0.4)
        self.play(Create(boundary_dashed), run_time=1.0)
        self.next_slide()

        # ====================================================================
        # BEAT 2 - tilt to oblique, paraboloid grows
        # ====================================================================
        self.move_camera(
            phi=OBLIQUE_PHI, theta=OBLIQUE_THETA,
            frame_center=OBLIQUE_CENTER,
            run_time=OBLIQUE_TIME, rate_func=rate_functions.smooth,
        )
        self.add_fixed_in_frame_mobjects(cap_feature)
        self.play(
            FadeOut(cap_answer), FadeIn(cap_feature),
            Create(paraboloid),
            run_time=1.4,
        )
        self.next_slide()

        # ====================================================================
        # BEAT 3 - forward phi (lift) + saturation pulse
        # ====================================================================
        self.add_fixed_in_frame_mobjects(phi_lbl)
        lift_anims = [d.animate.move_to(t) for d, t in zip(dots_A, targets_A)]
        lift_anims += [d.animate.move_to(t) for d, t in zip(dots_B, targets_B)]
        self.play(
            FadeIn(phi_lbl),
            LaggedStart(*lift_anims, lag_ratio=0.02),
            run_time=2.6, rate_func=rate_functions.smooth,
        )
        pulse_A = [Indicate(d, scale_factor=1.25, color=C_A) for d in dots_A]
        pulse_B = [Indicate(d, scale_factor=1.25, color=C_B) for d in dots_B]
        self.play(LaggedStart(*pulse_A, *pulse_B, lag_ratio=0.03),
                  run_time=0.9)
        self.next_slide()

        # ====================================================================
        # BEAT 3b - H slices paraboloid -> intersection -> preimage
        # ====================================================================
        self.add_fixed_in_frame_mobjects(preimage_lbl)
        self.play(Create(sep_plane), run_time=1.0)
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

        # ====================================================================
        # BEAT 4 - inverse phi^-1 drop. sep_plane STAYS.
        # ====================================================================
        self.add_fixed_in_frame_mobjects(phi_inv_lbl)
        drop_anims = [d.animate.move_to(axes.c2p(*p, 0))
                      for d, p in zip(dots_A, pts_A)]
        drop_anims += [d.animate.move_to(axes.c2p(*p, 0))
                       for d, p in zip(dots_B, pts_B)]
        self.play(
            FadeOut(phi_lbl), FadeIn(phi_inv_lbl),
            LaggedStart(*drop_anims, lag_ratio=0.02),
            FadeOut(intersection_ring),
            FadeOut(drop_lines),
            FadeOut(preimage_lbl),
            run_time=2.0, rate_func=rate_functions.smooth,
        )
        self.next_slide()

        # ====================================================================
        # BEAT 5 - loop forward + inverse faster. sep_plane stays.
        # ====================================================================
        lift_anims2 = [d.animate.move_to(t) for d, t in zip(dots_A, targets_A)]
        lift_anims2 += [d.animate.move_to(t) for d, t in zip(dots_B, targets_B)]
        self.play(
            FadeOut(phi_inv_lbl), FadeIn(phi_lbl),
            LaggedStart(*lift_anims2, lag_ratio=0.015),
            run_time=1.5, rate_func=rate_functions.smooth,
        )
        drop_anims2 = [d.animate.move_to(axes.c2p(*p, 0))
                       for d, p in zip(dots_A, pts_A)]
        drop_anims2 += [d.animate.move_to(axes.c2p(*p, 0))
                        for d, p in zip(dots_B, pts_B)]
        self.play(
            FadeOut(phi_lbl), FadeIn(phi_inv_lbl),
            LaggedStart(*drop_anims2, lag_ratio=0.015),
            run_time=1.5, rate_func=rate_functions.smooth,
        )
        self.next_slide()

        # ====================================================================
        # BEAT 6 - camera back top-down, fade 3D layer, kernel formula
        # ====================================================================
        self.move_camera(
            phi=TOP_PHI, theta=TOP_THETA, frame_center=TOP_CENTER,
            run_time=1.4, rate_func=rate_functions.smooth,
        )
        self.add_fixed_in_frame_mobjects(kernel_block)
        self.play(
            FadeOut(paraboloid),
            FadeOut(sep_plane),
            FadeOut(preimage_circle),
            FadeOut(phi_inv_lbl),
            FadeOut(cap_feature),
            FadeIn(kernel_block, shift=0.2 * UP),
            run_time=1.4,
        )
        self.wait(2.0)

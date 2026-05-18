"""
Slide 09 - Eigenfaces + Scree + Reconstrucție (MERGED narrative).

Trei zone verticale, sincronizate pe `k`:

  TOP    | Reconstrucția feței la k componente vs. originalul
  MIDDLE | Strip cu primele 32 eigenfaces; cele "active" sunt opace, restul dim.
         | Cand k > 32, strip-ul devine SLIDING WINDOW: arata fereastra [k-31, k]
  BOTTOM | Scree plot: bare individuale + curba cumulativa; bar k+1 se umple,
         | curba se intinde la pozitia k.

Timing per cererea utilizatorului:
  - k = 0..32: pace LINIAR, 1 component per "tick" (lent)
  - k = 33..150: sliding window, tot 1 component per tick, dar mai rapid
  - ultimele 30: cel mai rapid (acceleratie spre final)
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import numpy as np
from manim import (
    Axes, Rectangle, Line, DashedLine, ImageMobject, VGroup, Group,
    Text, Tex, MathTex, DecimalNumber, VMobject,
    ManimColor,
    FadeIn, FadeOut, Write, Create, Transform,
    LaggedStart, smooth, rate_functions,
    ValueTracker, always_redraw,
    UP, DOWN, LEFT, RIGHT,
)
from src.slides._core import SceneSlide
from src.slides._theme import Palette, Fonts, Sizes, Layout
from src.slides._tex_helpers import tex_safe


# Scree plot colors (mirror static/generated/scree_plot.png reference):
# bars in matplotlib steel-blue, cumulative line in orange (existing ACCENT),
# 95% threshold marker in muted red dashed.
SCREE_BAR_COLOR  = ManimColor("#5b9bd5")  # steel blue, matches matplotlib default C0 tint
SCREE_95_COLOR   = ManimColor("#c44e52")  # muted red, matches reference dashed line


N_STRIP = 32   # numarul de eigenfaces afisate in strip
N_TOTAL = 150  # numarul total de componente in PCA


class S09Eigenfaces(SceneSlide):
    SECTION    = "II  ·  Reducerea dimensionalității"
    WITH_FOOTER = True

    def construct_content(self):
        # manim-slides issue #540: this scene has ~150 plays in the
        # reconstruction loop (one per k step), well above the LQ concat
        # threshold that's been crashing av's mux step. Skip reverse-video
        # generation as the first line of defense. If LQ still fails,
        # fallback options are (a) add one next_slide() at k~75 to split
        # the loop into two segments, or (b) refactor the loop into a
        # single play() via ValueTracker + always_redraw updaters.
        self.skip_reversing = True

        # ── 1. Load model + data ────────────────────────────────────────────
        try:
            import joblib
            from src.dataset import load_dataset, DATA_HOME, PROJECT_ROOT
            from src.model import reconstruct_from_pca
        except ImportError as e:
            raise RuntimeError(f"Cannot import project modules: {e}") from e

        model_path = PROJECT_ROOT / "models" / "pca_svm_model.pkl"
        if not model_path.exists():
            raise RuntimeError(
                f"Model not found at {model_path}. Run python train.py first."
            )

        model = joblib.load(str(model_path))
        pca   = model.named_steps["pca"]
        comps = pca.components_

        _, X_test, _, y_test, target_names, image_shape = load_dataset(
            data_home=DATA_HOME, equalize=True
        )
        bush_cls  = list(target_names).index("George W Bush")
        bush_idxs = np.where(y_test == bush_cls)[0]
        # Bush within-class idx 5 (abs idx 9 in X_test). Was originally picked
        # because per-image variance captured at k=150 is 95.03% (to match a
        # "~95%" claim). We've since reverted to global cumvar (~90.3% at
        # k=150) for monotone bars + bar-curve consistency, so any clean
        # Bush face works - this index is just kept for stability.
        face_flat = X_test[bush_idxs[5]]

        # Precompute reconstructions (flat float arrays, all 150 components)
        rec_flat = {0: pca.mean_.copy()}
        for k in range(1, N_TOTAL + 1):
            rec_flat[k] = reconstruct_from_pca(
                model, face_flat[np.newaxis], k, image_shape
            )[0].reshape(-1)

        def gray_rgb(arr):
            u = (np.clip(arr, 0, 1) * 255).astype(np.uint8)
            return np.stack([u, u, u], axis=-1)

        def rec_at(k):
            return gray_rgb(rec_flat[k].reshape(image_shape))

        # PCA spectrum. User cere bars in MAGNITUDE (valori proprii reale,
        # nu normalizate). `explained_variance_` returneaza lambda_i =
        # sigma_i^2 / (n - 1) - magnitudinea reala a fiecarei componente.
        # `explained_variance_ratio_` ramane pentru calculul cumulativ %.
        var_eig   = pca.explained_variance_              # magnitudine reala
        var_ratio = pca.explained_variance_ratio_        # ramane pt cumvar
        cumvar    = np.concatenate([[0.0], np.cumsum(var_ratio)])
        EIG_MAX   = float(var_eig.max())                  # ~lambda_1

        # Precompute eigenface arrays (all 150)
        def eigenface_rgb(vec):
            face = vec.reshape(image_shape).astype(float)
            vmin, vmax = face.min(), face.max()
            if vmax > vmin:
                face = (face - vmin) / (vmax - vmin)
            u = (face * 255).astype(np.uint8)
            return np.stack([u, u, u], axis=-1)

        eigen_arrs = [eigenface_rgb(comps[i]) for i in range(N_TOTAL)]

        orig_rgb = gray_rgb(face_flat.reshape(image_shape))

        # ── 2. Layout zones ─────────────────────────────────────────────────
        TOP_Y = 1.85
        IMG_H_TOP = 1.6

        rec_img_holder = ImageMobject(rec_at(0)).set_height(IMG_H_TOP)
        rec_img_holder.move_to((-2.0, TOP_Y, 0.0))
        orig_img = ImageMobject(orig_rgb).set_height(IMG_H_TOP)
        orig_img.move_to((2.0, TOP_Y, 0.0))

        rec_caption = Tex(tex_safe(r"\textbf{Reconstrucție}"),
                          color=Palette.INK_SOFT, font_size=24)
        rec_caption.next_to(rec_img_holder, DOWN, buff=0.10)
        orig_caption = Tex(tex_safe(r"\textbf{Original}"),
                           color=Palette.INK_SOFT, font_size=24)
        orig_caption.next_to(orig_img, DOWN, buff=0.10)

        k_label = MathTex("k = 0", font_size=42, color=Palette.INK)
        k_label.move_to((0.0, TOP_Y, 0.0))

        # Middle zone: strip of 32 slots (pre-positioned). We swap images per slot.
        STRIP_Y = -0.05
        STRIP_HEIGHT = 0.50
        STRIP_TOTAL_W = 12.0
        ef_width = STRIP_HEIGHT * (image_shape[1] / image_shape[0])
        spacing = (STRIP_TOTAL_W - N_STRIP * ef_width) / (N_STRIP - 1)
        x0 = -STRIP_TOTAL_W / 2 + ef_width / 2

        slot_positions = [x0 + i * (ef_width + spacing) for i in range(N_STRIP)]

        # Initialize each slot with the i-th eigenface, dimmed
        slot_imgs = []
        for i in range(N_STRIP):
            im = ImageMobject(eigen_arrs[i]).set_height(STRIP_HEIGHT)
            im.move_to((slot_positions[i], STRIP_Y, 0.0))
            im.set_opacity(0.18)
            slot_imgs.append(im)
        slots_grp = Group(*slot_imgs)

        strip_caption = Tex(
            tex_safe(r"\textit{Eigenfaces (vectori proprii ai matricii de covarianță)}"),
            color=Palette.INK_SOFT, font_size=26,
        )
        strip_caption.next_to(slots_grp, DOWN, buff=0.20)

        # Strip range indicator (right-aligned, shows "1..32" or "120..150" etc.)
        range_indicator = Tex(tex_safe(r"\textbf{1--32}"),
                              color=Palette.INK_SOFT, font_size=20)
        range_indicator.next_to(strip_caption, RIGHT, buff=0.5)
        # actually put it right-aligned at the right edge of the strip
        range_indicator.move_to((STRIP_TOTAL_W / 2 - 0.5,
                                  strip_caption.get_y(), 0.0))

        # Bottom zone: scree plot in MAGNITUDE
        SCREE_Y = -2.5
        # y-axis: 0 ... lambda_1 cu pas vizibil. Numere pe axa = valorile
        # proprii reale (e.g. 4, 8, 12 - depinde de dataset).
        Y_MAX = EIG_MAX * 1.05
        # Step: aleg pas ~ EIG_MAX / 4, round la o cifra semnificativa
        import math
        _raw_step = Y_MAX / 4
        _mag = 10 ** math.floor(math.log10(max(_raw_step, 1e-6)))
        Y_STEP = max(round(_raw_step / _mag) * _mag, _mag)
        y_ticks = [round(Y_STEP * k, 1) for k in range(1, int(Y_MAX / Y_STEP) + 1)]
        scree_ax = Axes(
            x_range=[0, N_TOTAL, 25], y_range=[0, Y_MAX, Y_STEP],
            x_length=11.0, y_length=1.4,
            axis_config={
                "color": Palette.INK_SOFT, "stroke_width": 1.0,
                "include_tip": False, "include_ticks": True,
                "tick_size": 0.04,
                "font_size": 18,
            },
            x_axis_config={
                "numbers_to_include": [1, 50, 100, 150],
                "decimal_number_config": {"color": Palette.INK_SOFT,
                                          "num_decimal_places": 0},
            },
            y_axis_config={
                "numbers_to_include": y_ticks,
                "decimal_number_config": {"color": SCREE_BAR_COLOR,
                                          "num_decimal_places": 1},
            },
        )
        scree_ax.move_to([0, SCREE_Y, 0])

        # Right y-axis (cumulative %): labels manuale 0, 25, 50, 75, 100
        # mapate pe acelasi y_range fizic. Cumulative line va folosi acest
        # mapping (cumvar in [0,1] -> y_pos = cumvar * Y_MAX pe scree_ax).
        x_right_screen = scree_ax.c2p(N_TOTAL, 0)[0]
        y_right_axis = VGroup()
        for pct in [0, 25, 50, 75, 100]:
            y_screen = scree_ax.c2p(0, pct / 100 * Y_MAX)[1]
            tick = Line(
                (x_right_screen, y_screen, 0.0),
                (x_right_screen + 0.08, y_screen, 0.0),
                color=Palette.ACCENT, stroke_width=1.0,
            )
            # LaTeX label aliniat la stanga (numar urmat de "%" daca e ultimul)
            txt = rf"\textbf{{{pct}\%}}"
            lbl = Tex(tex_safe(txt), color=Palette.ACCENT, font_size=14)
            lbl.next_to(tick, RIGHT, buff=0.08)
            y_right_axis.add(tick, lbl)
        # pct_unit reset - acum label-urile au "%" inclus, nu mai e nevoie de
        # suffix separat (Tex empty placeholder ca sa nu spargem self.add).
        pct_unit = Tex(r"", color=Palette.ACCENT, font_size=12)
        pct_unit.move_to((x_right_screen + 1.0, scree_ax.c2p(0, Y_MAX)[1] + 0.05, 0.0))

        bar_width = (scree_ax.x_axis.length / N_TOTAL) * 0.7
        bars = []
        # Bars la magnitudinea reala. fill_opacity=0 INITIAL - barele
        # invizibile la inceput. Pe parcursul loop-ului k=1..150, fiecare
        # bar k-1 face animate.set_fill(opacity=0.70) -> apare progresiv.
        for i in range(N_TOTAL):
            x_pos = scree_ax.c2p(i + 1, 0)[0]
            h_unit = float(var_eig[i])
            h_screen = float(scree_ax.y_axis.unit_size * h_unit)
            bar = Rectangle(
                width=bar_width, height=max(h_screen, 0.005),
                fill_color=SCREE_BAR_COLOR, fill_opacity=0.0,
                stroke_color=None, stroke_width=0,
            )
            bar.move_to((x_pos, scree_ax.c2p(0, 0)[1] + h_screen / 2, 0.0))
            bars.append(bar)
        bars_grp = VGroup(*bars)

        # Scree label sters (user request). Chart-ul se descurca singur cu
        # axele +λ₁ annotation + 95% line.

        # λ_k annotation - se actualizeaza la fiecare iteratie. MathTex direct
        # (NU tex_safe - acela escapeaza _ in subscript-uri si rupe rendering-ul).
        top_lbl = MathTex(
            rf"\lambda_{{1}} \approx {EIG_MAX:.2f}",
            color=SCREE_BAR_COLOR, font_size=20,
        )
        top_lbl.move_to((bars[0].get_center()[0] + 1.4,
                         bars[0].get_top()[1] + 0.18, 0.0))
        TOP_LBL_POS = top_lbl.get_center()

        # 95% threshold line (dashed red, like matplotlib reference)
        y95_screen = scree_ax.c2p(0, 0.95 * Y_MAX)[1]
        x_left_screen = scree_ax.c2p(0, 0)[0]
        line_95 = DashedLine(
            (x_left_screen,  y95_screen, 0.0),
            (x_right_screen, y95_screen, 0.0),
            color=SCREE_95_COLOR, stroke_width=1.4,
            dash_length=0.10, dashed_ratio=0.55,
        )
        label_95 = Tex(tex_safe(r"\textbf{95\%}"),
                       color=SCREE_95_COLOR, font_size=16)
        # Mut deasupra liniei dashed, aliniat la stanga.
        label_95.next_to(line_95, UP, buff=0.10).align_to(line_95, LEFT)

        # VARIANTA cumulativa - bara orizontala compacta, plasata in spatiul
        # gol dintre original-face si marginea dreapta (top-right zone).
        # Anterior era pe dreapta scree-ului, dar acolo se suprapune cu
        # axa y dreapta (0-100%) si label-urile pct_unit.
        var_pct = DecimalNumber(0.0, num_decimal_places=1, font_size=36,
                                color=Palette.ACCENT, unit=r"\%")
        var_pct_lbl = Tex(tex_safe(r"\MakeUppercase{VARIANȚĂ}"),
                          color=Palette.INK_SOFT, font_size=22)
        var_pct_grp = VGroup(var_pct_lbl, var_pct).arrange(RIGHT, buff=0.20,
                                                            aligned_edge=DOWN)
        var_pct_grp.move_to((Layout.RIGHT_EDGE - Layout.MARGIN_X - 1.2,
                             Layout.TOP_EDGE - 1.6, 0.0))

        # ── 3. Initial reveal ───────────────────────────────────────────────
        self.add(rec_img_holder, orig_img, rec_caption, orig_caption, k_label)
        self.add(slots_grp, strip_caption, range_indicator)
        self.add(scree_ax, bars_grp, var_pct_grp, top_lbl,
                 y_right_axis, pct_unit, line_95, label_95)

        self.play(
            FadeIn(rec_img_holder), FadeIn(orig_img),
            FadeIn(rec_caption), FadeIn(orig_caption), FadeIn(k_label),
            run_time=0.7,
        )
        self.play(FadeIn(slots_grp), FadeIn(strip_caption),
                  FadeIn(range_indicator), run_time=0.5)
        self.play(FadeIn(scree_ax), FadeIn(bars_grp),
                  FadeIn(var_pct_grp), FadeIn(top_lbl),
                  FadeIn(y_right_axis), FadeIn(pct_unit),
                  FadeIn(line_95), FadeIn(label_95),
                  run_time=0.5)
        self.next_slide()

        # Cumulative curve - back on cu dual y-axis: cumvar (0..1) e mapat
        # pe y_range [0, Y_MAX] inmultind cu Y_MAX. Vizual e identic cu un
        # plot care are right y-axis 0-100% si stanga 0-EIG_MAX.
        k_curve = ValueTracker(0.0)
        cum_line = always_redraw(
            lambda: self._partial_cum_line_scaled(
                scree_ax, cumvar, k_curve.get_value(), Y_MAX,
            )
        )
        self.add(cum_line)

        # ── 4. Iterate k = 1..N_TOTAL one component at a time ───────────────
        rec_img = rec_img_holder

        # Pacing: very slow at start (k=1..8), linear-ish 8..32, faster after,
        # fastest for last 30
        for k in range(1, N_TOTAL + 1):
            new_rec = ImageMobject(rec_at(k)).set_height(IMG_H_TOP).move_to(rec_img)
            new_k_label = MathTex(f"k = {k}", font_size=42,
                                   color=Palette.INK).move_to(k_label)

            # Strip update: which slot to highlight
            anims_strip = self._strip_update(slot_imgs, eigen_arrs, slot_positions,
                                             STRIP_Y, STRIP_HEIGHT, k)
            # Range indicator update
            new_range = self._range_text(k).move_to(range_indicator)

            # Bar k-1 to full opacity (we lit bars 0..k-1)
            bar_anims = []
            if k <= N_TOTAL:
                bar_anims.append(bars[k - 1].animate.set_fill(opacity=0.85))

            # Update top_lbl: lambda_k cu valoarea curenta var_eig[k-1].
            new_top_lbl = MathTex(
                rf"\lambda_{{{k}}} \approx {float(var_eig[k - 1]):.2f}",
                color=SCREE_BAR_COLOR, font_size=20,
            ).move_to(TOP_LBL_POS)

            # Variance % updates (global cumvar, matches bars + curve)
            new_pct_value = float(cumvar[k] * 100)

            # Determine pace for this step
            rt = self._step_runtime(k)

            self.play(
                FadeOut(rec_img, run_time=rt * 0.4),
                FadeIn(new_rec, run_time=rt * 0.6),
                Transform(k_label, new_k_label),
                Transform(range_indicator, new_range),
                Transform(top_lbl, new_top_lbl),
                k_curve.animate.set_value(float(k)),
                var_pct.animate.set_value(new_pct_value),
                *anims_strip,
                *bar_anims,
                run_time=rt,
                rate_func=rate_functions.smooth,
            )
            rec_img = new_rec

            # Pause-and-look at key milestones (kept - rhythm cue, not a
            # slide-step break). User confirmed pacing curve stays as-is.
            if k in (1, 8, 32, 100):
                self.wait(0.15)

            # End of "load all 32" phase: stop the animation as its own slide
            # step so the presenter can call out how much variance the first
            # 32 components already capture before continuing into the
            # sliding-window phase.
            if k == 32:
                self.next_slide()

        self.next_slide()

        # ── 5. Final emphasis ───────────────────────────────────────────────
        # Pastram scree-ul vizibil la final (slide-ul se inchide cu spectrul
        # complet, nu cu o linie text). var_pct in dreapta arata cumulativul
        # final ~90%, top_lbl arata lambda_1, restul bar-urilor sunt deja
        # opacizate la full opacity din pasul ultim.
        self.wait(2.0)

    # ── Helpers ─────────────────────────────────────────────────────────────

    def _step_runtime(self, k: int) -> float:
        """
        Adaptive timing per step (~40% faster than initial calibration):
          k = 1..8:    moderately slow (0.40s/step)  - "vedem cum apare fata"
          k = 9..32:   linear (0.22s/step)
          k = 33..120: fast (0.10s/step)
          k = 121..150: very fast (0.06s/step)
        """
        if k <= 8:
            return 0.40
        if k <= 32:
            return 0.22
        if k <= 120:
            return 0.10
        return 0.06

    def _range_text(self, k: int) -> Text:
        """Show which window of components is currently in the strip."""
        if k <= N_STRIP:
            label = f"1 - {N_STRIP}"
        else:
            lo = k - N_STRIP + 1
            label = f"{lo} - {k}"
        return Text(label, font=Fonts.SANS, font_size=Sizes.CAPTION,
                    color=Palette.INK_SOFT, weight="MEDIUM")

    def _strip_update(self, slot_imgs, eigen_arrs, slot_positions,
                      strip_y, strip_height, k):
        """
        Animation list to update strip slots.
        - For k <= N_STRIP: light up slot[k-1] to full opacity
        - For k > N_STRIP: sliding window. Slots show eigenfaces [k-N_STRIP+1 ... k]
          We update by replacing the LAST slot's image with the new one and dimming the
          first one (visually: window slides right).

        Implementation: for sliding window we build new ImageMobjects per slot (since the
        underlying eigenface array changes). Then animate via Transform on each slot.
        """
        anims = []

        if k <= N_STRIP:
            # Just light up the (k-1)-th slot
            anims.append(slot_imgs[k - 1].animate.set_opacity(1.0))
            return anims

        # Sliding window: window covers eigenfaces [k - N_STRIP, k - 1] (0-indexed)
        # i.e. eigenface index = (k - N_STRIP) + slot_idx
        # Replace each slot's image with the corresponding eigenface and animate fade
        for slot_idx in range(N_STRIP):
            ef_idx = (k - N_STRIP) + slot_idx
            new_im = ImageMobject(eigen_arrs[ef_idx]).set_height(strip_height)
            new_im.move_to((slot_positions[slot_idx], strip_y, 0.0))
            new_im.set_opacity(1.0)
            # Keep last slot dimmer briefly to highlight it as "newest"
            # But for simplicity just set opacity to 1 for the whole window
            anims.append(Transform(slot_imgs[slot_idx], new_im))
        return anims

    def _partial_cum_line_scaled(self, scree_ax, cumvar_arr, k_float: float,
                                  y_scale: float):
        """Polyline cu cumvar (0..1) mapat pe y_range [0, y_scale].

        Pe scree-ul nostru axa y reprezinta MAGNITUDINEA valorilor proprii
        [0, Y_MAX]. Cumvar e fractie [0, 1], deci o inmultim cu Y_MAX ca
        sa o vizualizam pe acelasi grafic cu o second-axis interpretation
        (right y-axis labels 0% ... 100%).
        """
        k_floor = int(k_float)
        pts = [scree_ax.c2p(0, 0)]
        for i in range(1, min(k_floor, N_TOTAL) + 1):
            pts.append(scree_ax.c2p(i, float(cumvar_arr[i]) * y_scale))
        if 0 <= k_floor < N_TOTAL:
            frac = float(k_float) - k_floor
            if frac > 0:
                y0 = float(cumvar_arr[k_floor])
                y1 = float(cumvar_arr[k_floor + 1])
                y_interp = (y0 + frac * (y1 - y0)) * y_scale
                pts.append(scree_ax.c2p(k_floor + frac, y_interp))
        if len(pts) < 2:
            pts.append(pts[0])
        vm = VMobject(color=Palette.ACCENT, stroke_width=2.8)
        vm.set_points_as_corners(pts)
        return vm

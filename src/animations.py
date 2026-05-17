"""
Animations for the PCA+SVM presentation.
Output: web/static/generated/animations/*.mp4  (H.264, 1280x720, 30 fps)

Usage (from project root):
    python -m src.animations           # render all three
    python -m src.animations diag      # diagonalization only
    python -m src.animations recon     # reconstruction only
    python -m src.animations preproc   # preprocessing only
    python -m src.animations svm       # SVM margin (optional, not implemented)
"""

import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.animation as manim
from matplotlib.lines import Line2D
import scipy.ndimage

_OUT = Path("web/static/generated/animations")
_FPS = 30
_W, _H = 12.8, 7.2   # 1280 x 720 at 100 dpi
_DPI   = 100

plt.rcParams.update({"font.family": "DejaVu Sans"})


def _writer():
    return manim.FFMpegWriter(
        fps=_FPS, codec="libx264",
        extra_args=["-pix_fmt", "yuv420p"],
    )


def _ss(t):
    """Ease-in-out quint: slow start, explosive middle, slow settle."""
    t = float(np.clip(t, 0.0, 1.0))
    if t < 0.5:
        return 16.0 * t ** 5
    return 1.0 - (-2.0 * t + 2.0) ** 5 / 2.0


def _lerp(a, b, t):
    return (1.0 - t) * a + t * b


# Animation 2: Diagonalization

def animation_diagonalization() -> None:
    """
    30 s, 900 frames.
    Proper smooth motion: angle interpolation for rotations, scalar
    interpolation for Lambda scaling (not matrix lerp, which shears).
    Layout: top band = permanent equation + step text, middle = axes,
    bottom = legend. Nothing overlaps.
    """
    _OUT.mkdir(parents=True, exist_ok=True)
    out = _OUT / "diagonalization.mp4"

    theta = np.pi / 4
    Q   = np.array([[np.cos(theta), -np.sin(theta)],
                    [np.sin(theta),  np.cos(theta)]])
    lam = np.diag([3.0, 2.0])
    A   = Q @ lam @ Q.T   # [[2.5, 0.5], [0.5, 2.5]]
    M_Qt = Q.T
    M_LQ = lam @ Q.T

    N = 900   # 30 s

    def _rot(a):
        c, s = np.cos(a), np.sin(a)
        return np.array([[c, -s], [s, c]])

    # Each phase returns (M, phase_key).
    # Rotations use angle interpolation; Lambda uses scale interpolation.
    # Phases: intro(2s) | Q^T tween(2s) | hold(5s) | Lam tween(2s) | hold(5s) | Q tween(2s) | final(12s)
    def _state(f):
        if f < 60:
            return np.eye(2), "intro"
        elif f < 120:
            t = _ss((f - 60) / 60.0)
            return _rot(-np.pi / 4 * t), "tween_qt"
        elif f < 270:
            return M_Qt, "hold_qt"
        elif f < 330:
            t = _ss((f - 270) / 60.0)
            sx = _lerp(1.0, 3.0, t)
            sy = _lerp(1.0, 2.0, t)
            return np.diag([sx, sy]) @ Q.T, "tween_lam"
        elif f < 480:
            return M_LQ, "hold_lam"
        elif f < 540:
            t = _ss((f - 480) / 60.0)
            return _rot(np.pi / 4 * t) @ M_LQ, "tween_q"
        else:
            return A, "final"

    # Text shown in the top band per phase
    TEXTS = {
        "intro":     (r"$A = Q\,\Lambda\,Q^T$",
                      r"$Q = R(45^\circ)$,   $\Lambda = \mathrm{diag}(3,\,2)$,   "
                      r"$A_{11}{=}A_{22}{=}2.5,\ A_{12}{=}A_{21}{=}0.5$"),
        "tween_qt":  (r"Step 1: apply $Q^T$",
                      r"rotate the frame $-45^\circ$"),
        "hold_qt":   (r"Step 1: $Q^T$ applied",
                      r"$v_1$ now aligned with $\hat{e}_1$,   $v_2$ now aligned with $\hat{e}_2$"),
        "tween_lam": (r"Step 2: apply $\Lambda$",
                      r"scale along the coordinate axes"),
        "hold_lam":  (r"Step 2: $\Lambda$ applied",
                      r"$v_1$ stretched to length 3,   $v_2$ stretched to length 2"),
        "tween_q":   (r"Step 3: apply $Q$",
                      r"rotate back $+45^\circ$"),
        "final":     (r"Result:  $A\,\mathbf{v}_i = \lambda_i\,\mathbf{v}_i$",
                      r"eigenvectors return to their original directions, scaled by $\lambda_i$"),
    }

    RED  = "#dc2626"
    BLUE = "#2563eb"
    GREY = "#94a3b8"
    TEAL = "#0d9488"
    LIM  = 4.2
    INTS = np.arange(-4, 5)
    LP   = np.linspace(-LIM, LIM, 90)
    t_c  = np.linspace(0, 2 * np.pi, 360)
    UNIT = np.c_[np.cos(t_c), np.sin(t_c)].T   # (2, 360)

    fig = plt.figure(figsize=(_W, _H), facecolor="white")
    # Visualization axes in the middle band
    ax = fig.add_axes([0.05, 0.15, 0.90, 0.68])

    # Permanent figure-level text (top band), updated each frame via set_text
    txt_title = fig.text(0.5, 0.96, "", ha="center", va="top",
                          fontsize=17, color="#1e293b", fontweight="bold")
    txt_sub   = fig.text(0.5, 0.89, "", ha="center", va="top",
                          fontsize=12, color="#475569")

    # Legend built once at the bottom, never re-created
    fig.legend(
        handles=[
            Line2D([0], [0], color=RED,  lw=2.8,
                   label=r"$v_1$, eigenvalue $\lambda_1 = 3$"),
            Line2D([0], [0], color=BLUE, lw=2.8,
                   label=r"$v_2$, eigenvalue $\lambda_2 = 2$"),
            Line2D([0], [0], color=TEAL, lw=1.8,
                   label="image of unit circle"),
        ],
        loc="lower center", ncol=3, fontsize=11,
        framealpha=0.92, bbox_to_anchor=(0.5, 0.01),
    )

    def _update(f):
        ax.cla()
        ax.set_xlim(-LIM, LIM)
        ax.set_ylim(-LIM, LIM)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)

        M, phase = _state(f)
        title, subtitle = TEXTS[phase]
        txt_title.set_text(title)
        txt_sub.set_text(subtitle)

        # Grid drawn in the eigenvector basis so v1, v2 always lie on grid lines.
        # Mv[:,0] = transformed v1,  Mv[:,1] = transformed v2.
        # Lines parallel to Mv[:,0] at offsets c*Mv[:,1], and vice versa.
        Mv = M @ Q
        for c in INTS:
            pts0 = Mv[:, 0:1] * LP + Mv[:, 1:2] * c
            pts1 = Mv[:, 1:2] * LP + Mv[:, 0:1] * c
            ax.plot(pts0[0], pts0[1], color=GREY, lw=0.7, alpha=0.6, zorder=0)
            ax.plot(pts1[0], pts1[1], color=GREY, lw=0.7, alpha=0.6, zorder=0)

        # Image of unit circle
        ax.plot(*(M @ UNIT), color=TEAL, lw=1.8, alpha=0.9, zorder=2)

        # Axis lines
        ax.axhline(0, color="#475569", lw=0.7, zorder=1)
        ax.axvline(0, color="#475569", lw=0.7, zorder=1)

        # Eigenvectors (Mv already computed above)
        for col, color in ((0, RED), (1, BLUE)):
            v = Mv[:, col]
            ax.annotate("", xy=(v[0], v[1]), xytext=(0, 0),
                        arrowprops=dict(arrowstyle="-|>", color=color,
                                        lw=2.8, shrinkA=0, shrinkB=0,
                                        mutation_scale=22))

        # Final phase: label the vectors
        if phase == "final":
            v1, v2 = Mv[:, 0], Mv[:, 1]
            ax.text(v1[0] + 0.18, v1[1] - 0.05, r"$A\,v_1 = 3\,v_1$",
                    color=RED,  fontsize=13, ha="left",  va="center")
            ax.text(v2[0] - 0.18, v2[1] + 0.12, r"$A\,v_2 = 2\,v_2$",
                    color=BLUE, fontsize=13, ha="right", va="bottom")
        return []

    anim = manim.FuncAnimation(fig, _update, frames=N,
                               interval=1000 / _FPS, blit=False)
    print(f"  Rendering diagonalization ({N} frames)...", flush=True)
    anim.save(str(out), writer=_writer(), dpi=_DPI)
    plt.close(fig)
    print(f"  Saved {out}")


# Animation 3: Reconstruction

def animation_reconstruction() -> None:
    """
    20 s, 600 frames.
    Face reconstructed from k = 0 .. 150 eigenfaces, shown next to original.
    """
    _OUT.mkdir(parents=True, exist_ok=True)
    out = _OUT / "reconstruction.mp4"

    from src.model   import load_model, get_pca, reconstruct_from_pca
    from src.dataset import load_dataset

    pipeline = load_model()
    _, X_test, _, y_test, target_names, image_shape = load_dataset()
    h, w = image_shape

    sample   = X_test[0:1]
    original = sample[0].reshape(image_shape)

    pca      = get_pca(pipeline)
    mean_img = pca.mean_.reshape(image_shape)
    max_k    = 150

    print("  Pre-computing reconstructions...", flush=True)
    recs = {0: mean_img}
    for k in range(1, max_k + 1):
        recs[k] = reconstruct_from_pca(pipeline, sample, k, image_shape)[0]

    N = 600
    # Frame -> k:  0-90 = mean, 90-510 = 1..150, 510-600 = hold 150

    fig, axes = plt.subplots(1, 2, figsize=(_W, _H), facecolor="white")
    fig.subplots_adjust(left=0.06, right=0.94, wspace=0.10, top=0.88, bottom=0.05)

    for ax in axes:
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)

    im_rec  = axes[0].imshow(mean_img, cmap="gray", vmin=0, vmax=1)
    im_orig = axes[1].imshow(original, cmap="gray", vmin=0, vmax=1)
    axes[1].set_title("Original", fontsize=16, pad=8)
    tl_rec  = axes[0].set_title("", fontsize=16, pad=8)
    suptitle = fig.suptitle("", fontsize=17, y=0.96)

    def _frame_k(f):
        if f < 90:
            return 0
        if f < 510:
            t = (f - 90) / 420.0
            # Ease-out: face forms quickly in the first third, refinement slows down
            t_eased = 1.0 - (1.0 - t) ** 2.5
            return max(1, int(round(t_eased * max_k)))
        return max_k

    def _update(f):
        k = _frame_k(f)
        im_rec.set_data(recs[k])
        if k == 0:
            tl_rec.set_text("Fata medie  (k = 0)")
            suptitle.set_text("Reconstructie din componente principale PCA")
        else:
            mse = float(np.mean((recs[k] - original) ** 2))
            tl_rec.set_text(f"k = {k}")
            suptitle.set_text(
                f"Reconstructie: k = {k} componente,   MSE = {mse:.4f}"
            )
        return [im_rec, tl_rec, suptitle]

    anim = manim.FuncAnimation(fig, _update, frames=N,
                               interval=1000 / _FPS, blit=True)
    print(f"  Rendering reconstruction ({N} frames)...", flush=True)
    anim.save(str(out), writer=_writer(), dpi=_DPI)
    plt.close(fig)
    print(f"  Saved {out}")


# Animation 1: Preprocessing

def animation_preprocessing() -> None:
    """
    20 s, 600 frames.
    Pipeline: color face -> grayscale -> downscale 50x37 -> CLAHE -> flatten to R^1850.
    """
    _OUT.mkdir(parents=True, exist_ok=True)
    out = _OUT / "preprocessing.mp4"

    from src.dataset import load_dataset

    _, X_test, _, _, _, image_shape = load_dataset()
    h, w = image_shape          # 50, 37
    sample = X_test[0].reshape(image_shape)

    # Upscaled versions for "original photo" stages
    img_250 = np.clip(scipy.ndimage.zoom(sample, (5, 5), order=3), 0, 1)  # ~250x185
    img_100 = np.clip(scipy.ndimage.zoom(sample, (2, 2), order=1), 0, 1)  # 100x74
    img_50  = np.clip(sample, 0, 1)                                        # 50x37

    # Fake "color" image: warm tint
    def _tint(gray):
        return np.clip(
            np.stack([gray * 1.08, gray * 0.92, gray * 0.82], axis=-1), 0, 1
        )

    img_color = _tint(img_250)
    img_grey3 = np.stack([img_250] * 3, axis=-1)

    # Low-contrast "before CLAHE" version
    img_before_clahe = np.clip(img_50 * 0.45 + 0.28, 0, 1)
    img_after_clahe  = np.clip((img_50 - img_50.mean()) * 1.5 + 0.5, 0, 1)

    pixels  = img_50.ravel()   # (1850,) row-major
    N_PIX   = h * w            # 1850
    N       = 600

    # Phase ranges
    PH_COLOR   = (  0,  90)   # 3 s: color image
    PH_GREY    = ( 90, 210)   # 4 s: fade to grey
    PH_SCALE   = (210, 360)   # 5 s: downscale stages
    PH_CLAHE   = (360, 450)   # 3 s: CLAHE effect
    PH_FLATTEN = (450, 570)   # 4 s: flatten to vector
    PH_FINAL   = (570, 600)   # 1 s: final label

    fig, ax = plt.subplots(figsize=(_W, _H), facecolor="white")

    def _update(f):
        ax.cla()
        ax.set_xticks([])
        ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)

        # Color image phase
        if PH_COLOR[0] <= f < PH_COLOR[1]:
            t = _ss((f - PH_COLOR[0]) / (PH_COLOR[1] - PH_COLOR[0]))
            inner = ax.inset_axes([0.2, 0.05, 0.6, 0.85])
            inner.imshow(img_color, aspect="equal")
            inner.set_xticks([])
            inner.set_yticks([])
            for sp in inner.spines.values():
                sp.set_color("#475569")
                sp.set_linewidth(1.5)
            inner.set_title(f"{img_250.shape[1]} x {img_250.shape[0]} px  (color)",
                            fontsize=11, pad=4)
            ax.set_title("Imagine originala", fontsize=16, pad=10)

        # Grey fade phase
        elif PH_GREY[0] <= f < PH_GREY[1]:
            t = _ss((f - PH_GREY[0]) / (PH_GREY[1] - PH_GREY[0]))
            blended = np.clip(_lerp(img_color, img_grey3, t), 0, 1)
            inner = ax.inset_axes([0.2, 0.05, 0.6, 0.85])
            inner.imshow(blended, aspect="equal")
            inner.set_xticks([])
            inner.set_yticks([])
            for sp in inner.spines.values():
                sp.set_color("#475569")
                sp.set_linewidth(1.5)
            lbl = "Grayscale" if t > 0.85 else "Conversie la tonuri de gri..."
            ax.set_title(lbl, fontsize=16, pad=10)

        # Downscale stages phase
        elif PH_SCALE[0] <= f < PH_SCALE[1]:
            t = (f - PH_SCALE[0]) / (PH_SCALE[1] - PH_SCALE[0])
            # Show up to 3 stages based on t
            stages = [
                (img_250, f"{img_250.shape[1]}x{img_250.shape[0]}"),
                (img_100, f"{img_100.shape[1]}x{img_100.shape[0]}"),
                (img_50,  f"{w}x{h}  = {N_PIX} px"),
            ]
            n_show = 1 + int(t * 2.99)
            n_show = min(n_show, 3)
            pad_l = 0.04
            box_w = (1.0 - pad_l * (n_show + 1)) / n_show
            for i in range(n_show):
                img_i, lbl_i = stages[i]
                x0 = pad_l + i * (box_w + pad_l)
                axi = ax.inset_axes([x0, 0.1, box_w, 0.75])
                interp = "bilinear" if i == 0 else "nearest"
                axi.imshow(img_i, cmap="gray", vmin=0, vmax=1,
                           aspect="equal", interpolation=interp)
                axi.set_xticks([])
                axi.set_yticks([])
                for sp in axi.spines.values():
                    sp.set_color("#475569")
                    sp.set_linewidth(1.2)
                axi.set_title(lbl_i, fontsize=11, pad=4)
                if i < n_show - 1:
                    ax.annotate(
                        "", xytext=(x0 + box_w + 0.005, 0.5),
                        xy=(x0 + box_w + pad_l - 0.005, 0.5),
                        arrowprops=dict(arrowstyle="-|>", color="#1e293b",
                                        lw=2.0, mutation_scale=18),
                        xycoords="axes fraction", textcoords="axes fraction",
                    )
            ax.set_title("Redimensionare  (factor 0.4)", fontsize=16, pad=10)

        # CLAHE phase
        elif PH_CLAHE[0] <= f < PH_CLAHE[1]:
            t = _ss((f - PH_CLAHE[0]) / (PH_CLAHE[1] - PH_CLAHE[0]))
            enhanced = np.clip(_lerp(img_before_clahe, img_after_clahe, t), 0, 1)

            ax_l = ax.inset_axes([0.05, 0.1, 0.42, 0.75])
            ax_r = ax.inset_axes([0.53, 0.1, 0.42, 0.75])
            ax_l.imshow(img_before_clahe, cmap="gray", vmin=0, vmax=1, aspect="equal")
            ax_r.imshow(enhanced, cmap="gray", vmin=0, vmax=1, aspect="equal")
            for a, lbl in ((ax_l, "Inainte CLAHE"), (ax_r, "Dupa CLAHE")):
                a.set_xticks([])
                a.set_yticks([])
                for sp in a.spines.values():
                    sp.set_color("#475569")
                    sp.set_linewidth(1.2)
                a.set_title(lbl, fontsize=12, pad=4)
            ax.annotate(
                "", xy=(0.515, 0.5), xytext=(0.485, 0.5),
                arrowprops=dict(arrowstyle="-|>", color="#1e293b",
                                lw=2.2, mutation_scale=20),
                xycoords="axes fraction", textcoords="axes fraction",
            )
            ax.set_title("CLAHE: egalizare adaptiva a histogramei", fontsize=16, pad=10)

        # Flatten phase
        elif PH_FLATTEN[0] <= f < PH_FLATTEN[1]:
            t = _ss((f - PH_FLATTEN[0]) / (PH_FLATTEN[1] - PH_FLATTEN[0]))
            n_done = int(t * N_PIX)

            # Image panel (top 60% of axes)
            ax_img = ax.inset_axes([0.25, 0.3, 0.5, 0.62])
            ax_img.imshow(img_50, cmap="gray", vmin=0, vmax=1,
                          aspect="equal", interpolation="nearest")
            ax_img.set_xticks([])
            ax_img.set_yticks([])
            for sp in ax_img.spines.values():
                sp.set_color("#475569")
                sp.set_linewidth(1.2)
            # Scan row highlight
            row_now = min(n_done // w, h - 1)
            ax_img.axhline(row_now - 0.5, color="#f59e0b", lw=3, alpha=0.85)

            # Vector strip (bottom 12%)
            strip = np.zeros((1, N_PIX))
            if n_done > 0:
                strip[0, :n_done] = pixels[:n_done]
            ax_vec = ax.inset_axes([0.05, 0.08, 0.9, 0.15])
            ax_vec.imshow(strip, cmap="gray", vmin=0, vmax=1, aspect="auto")
            ax_vec.set_xticks([])
            ax_vec.set_yticks([])
            for sp in ax_vec.spines.values():
                sp.set_visible(False)

            pct = int(t * 100)
            ax.set_title(
                f"Flatten: {n_done}/{N_PIX} pixeli ({pct}%)",
                fontsize=16, pad=10,
            )
            ax.text(0.5, 0.04,
                    r"$\mathbf{x} \in \mathbb{R}^{1850}$",
                    ha="center", va="bottom", transform=ax.transAxes,
                    fontsize=14, color="#1e293b")

        # Final label phase
        else:
            ax.axis("off")
            ax.text(0.5, 0.58,
                    r"$\mathbf{x} \in \mathbb{R}^{1850}$",
                    ha="center", va="center", transform=ax.transAxes,
                    fontsize=52, color="#1e293b", fontweight="bold")
            ax.text(0.5, 0.38,
                    f"d  =  {h}  x  {w}  =  {h * w}  componente",
                    ha="center", va="center", transform=ax.transAxes,
                    fontsize=20, color="#64748b")
            ax.set_title("Reprezentarea imaginii ca vector", fontsize=16, pad=10)

        return []

    anim = manim.FuncAnimation(fig, _update, frames=N,
                               interval=1000 / _FPS, blit=False)
    print(f"  Rendering preprocessing ({N} frames)...", flush=True)
    anim.save(str(out), writer=_writer(), dpi=_DPI)
    plt.close(fig)
    print(f"  Saved {out}")


# Animation 4: SVM margin (optional, not yet implemented)

def animation_svm_margin() -> None:
    pass  # not implemented
    print("  animation_svm_margin: not implemented, skipping.")


# Entry point

def _all():
    animation_diagonalization()
    animation_reconstruction()
    animation_preprocessing()


if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else "all"
    _dispatch = {
        "all":     _all,
        "diag":    animation_diagonalization,
        "recon":   animation_reconstruction,
        "preproc": animation_preprocessing,
        "svm":     animation_svm_margin,
    }
    fn = _dispatch.get(arg)
    if fn is None:
        print(f"Unknown argument '{arg}'. Choose from: {list(_dispatch)}")
        sys.exit(1)
    fn()

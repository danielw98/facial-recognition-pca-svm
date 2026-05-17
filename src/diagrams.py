"""
Diagram generation for conceptual figures used on the site and in the LaTeX paper.

Each function produces:
  - A PNG in web/static/generated/  (for the site)
  - A PDF in referat/figures/        (for LaTeX \\includegraphics)

Run via train.py or standalone:
    python -m src.diagrams
"""

from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

_WEB_OUT   = Path("web/static/generated")
_LATEX_OUT = Path("referat/figures")

# Shared style
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def _save(fig: plt.Figure, stem: str, *, web: bool = True, latex: bool = True) -> None:
    """Save figure as PNG (web) and/or PDF (LaTeX)."""
    paths = []
    if web:
        _WEB_OUT.mkdir(parents=True, exist_ok=True)
        fig.savefig(_WEB_OUT / f"{stem}.png", dpi=130, bbox_inches="tight", facecolor="white")
        paths.append(f"{stem}.png")
    if latex:
        _LATEX_OUT.mkdir(parents=True, exist_ok=True)
        fig.savefig(_LATEX_OUT / f"{stem}.pdf", bbox_inches="tight", facecolor="white")
        paths.append(f"{stem}.pdf")
    plt.close(fig)
    print(f"  Saved {' / '.join(paths)}")


# 1. Pipeline flow

_PIPELINE_LABELS = {
    "en": [
        ("Raw\nimage",          "#64748b"),
        ("Grayscale\n+ CLAHE",  "#3b82f6"),
        ("PCA\n150 comp.",      "#6366f1"),
        ("SVM\nRBF",            "#0d9488"),
        ("Predicted\nidentity", "#059669"),
    ],
    "ro": [
        ("Imagine\nbruta",         "#64748b"),
        ("Tonuri de gri\n+ CLAHE", "#3b82f6"),
        ("PCA\n150 componente",    "#6366f1"),
        ("SVM\nkernel RBF",        "#0d9488"),
        ("Identitate\nprezisa",    "#059669"),
    ],
}


def _draw_pipeline(language: str) -> plt.Figure:
    """Render the horizontal pipeline figure with labels in the requested language."""
    steps = _PIPELINE_LABELS[language]

    fig, ax = plt.subplots(figsize=(10, 2.2))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    n = len(steps)
    box_w = 0.14
    box_h = 0.52
    gap   = (1.0 - n * box_w) / (n + 1)
    y_center = 0.5

    for i, (label, color) in enumerate(steps):
        x_left = gap + i * (box_w + gap)
        x_center = x_left + box_w / 2

        rect = FancyBboxPatch(
            (x_left, y_center - box_h / 2), box_w, box_h,
            boxstyle="round,pad=0.015",
            facecolor=color, edgecolor="white", linewidth=1.5,
        )
        ax.add_patch(rect)

        ax.text(
            x_center, y_center, label,
            ha="center", va="center", color="white",
            fontsize=8.5, fontweight="bold", linespacing=1.4,
        )

        if i < n - 1:
            x_arrow_start = x_left + box_w + 0.004
            x_arrow_end   = x_left + box_w + gap - 0.004
            ax.annotate(
                "", xy=(x_arrow_end, y_center),
                xytext=(x_arrow_start, y_center),
                arrowprops=dict(
                    arrowstyle="->, head_width=0.25, head_length=0.18",
                    color="#94a3b8", lw=1.5,
                ),
            )

    fig.tight_layout(pad=0.3)
    return fig


def diagram_pipeline() -> None:
    """
    Horizontal pipeline diagram. Generates two variants:
      - Romanian PNG (`pipeline.png`)  → web/index.html
      - English PDF  (`pipeline.pdf`)  → referat/aplicatie.tex
    The paper is written in Romanian but its plots stay in English for consistency
    with the rest of the figures.
    """
    _save(_draw_pipeline("ro"), "pipeline", web=True,  latex=False)
    _save(_draw_pipeline("en"), "pipeline", web=False, latex=True)


# 2. SVM hyperplane

def diagram_svm_hyperplane() -> None:
    """
    2D illustration: separating hyperplane, margin lines (+1/-1), support vectors.
    Used in svm.tex.
    """
    rng = np.random.default_rng(42)

    # Clusters symmetric around hyperplane x+y=0, both at distance ~1.8 from it.
    # This ensures support vectors (on margin lines x+y=±sqrt(2)) look like
    # natural boundary points rather than extreme outliers.
    A = rng.normal([1.4, 1.4], 0.45, (20, 2))   # positive class
    B = rng.normal([-1.4, -1.4], 0.45, (20, 2))  # negative class

    # Decision boundary: w = [1,1]/sqrt(2), b = 0  =>  x + y = 0
    # Margin lines: x + y = ±sqrt(2)
    x_range = np.array([-3.0, 3.5])
    hyp        = -x_range
    margin_pos = -x_range + np.sqrt(2)
    margin_neg = -x_range - np.sqrt(2)

    # Support vectors - EXACTLY on the margin lines (y_i(w^T x_i + b) = 1),
    # chosen along the direction toward each cluster center.
    # sv_A on y = -x + sqrt(2), x-values near A cluster lower-left edge
    sv_A_x = np.array([0.5, 1.0])
    sv_A = np.c_[sv_A_x, -sv_A_x + np.sqrt(2)]
    # sv_B on y = -x - sqrt(2), x-values near B cluster upper-right edge
    sv_B_x = np.array([-0.5, -1.0])
    sv_B = np.c_[sv_B_x, -sv_B_x - np.sqrt(2)]

    fig, ax = plt.subplots(figsize=(6.0, 5.5))
    ax.scatter(A[:, 0], A[:, 1], color="#3b82f6", s=45, alpha=0.75, zorder=3, label="Class +1")
    ax.scatter(B[:, 0], B[:, 1], color="#f97316", s=45, alpha=0.75, zorder=3, label="Class -1")

    ax.plot(x_range, hyp,        color="#1e293b", lw=2,   label="Decision hyperplane")
    ax.plot(x_range, margin_pos, color="#64748b", lw=1.3, linestyle="--", label=r"Margin $\pm 1$")
    ax.plot(x_range, margin_neg, color="#64748b", lw=1.3, linestyle="--")

    # Support vectors - highlighted with larger marker + dark border
    ax.scatter(sv_A[:, 0], sv_A[:, 1], color="#3b82f6", s=130, zorder=4,
               edgecolors="#1e293b", linewidths=2.0)
    ax.scatter(sv_B[:, 0], sv_B[:, 1], color="#f97316", s=130, zorder=4,
               edgecolors="#1e293b", linewidths=2.0)

    # Margin annotation - arrow perpendicular to hyperplane (in direction [1,1]).
    # Start on negative margin line, end on positive margin line, along normal direction.
    x_start = -1.5
    y_start = -x_start - np.sqrt(2)  # on margin line x+y = -√2
    x_end = -1.5 + np.sqrt(2)         # move distance √2 in direction [1,1]/√2 → [1, 1]
    y_end = -x_end + np.sqrt(2)       # on margin line x+y = +√2

    ax.annotate(
        "", xy=(x_end, y_end), xytext=(x_start, y_start),
        arrowprops=dict(arrowstyle="<->", color="#0d9488", lw=1.8),
    )
    # Label sits inside the margin band to the left of the teal arrow -
    # both dashed lines miss this point (verified: at x=-2.3 the neg-margin
    # is at y=0.886 and pos-margin at y=3.714, well clear of y=1.5).
    ax.text(-2.3, 1.5, "Margin\n$2/\\|\\mathbf{w}\\|$",
            fontsize=10, color="#0d9488", ha="center", va="center", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="none", alpha=0.9))

    ax.set_xlabel("$z_1$", fontsize=11)
    ax.set_ylabel("$z_2$", fontsize=11)
    ax.set_title("SVM: Maximum Margin Classifier", fontsize=12, pad=10)
    ax.legend(fontsize=8.5, framealpha=0.85)
    ax.set_xlim(-2.8, 3.2)
    ax.set_ylim(-2.8, 3.2)
    ax.set_aspect("equal")
    fig.tight_layout()
    _save(fig, "svm_hyperplane")


# 3. Kernel trick

def diagram_kernel_trick() -> None:
    """
    Side-by-side: non-separable 2D data (left) -> linearly separable after phi (right).
    Used in svm.tex.
    """
    rng = np.random.default_rng(7)

    # XOR-like pattern in 2D
    theta_inner = rng.uniform(0, 2 * np.pi, 20)
    r_inner = rng.uniform(0, 0.7, 20)
    inner = np.c_[r_inner * np.cos(theta_inner), r_inner * np.sin(theta_inner)]

    theta_outer = rng.uniform(0, 2 * np.pi, 20)
    r_outer = rng.uniform(1.1, 1.8, 20)
    outer = np.c_[r_outer * np.cos(theta_outer), r_outer * np.sin(theta_outer)]

    # In feature space phi: use ||x||^2 as the lifted feature
    inner_feat = np.c_[inner[:, 0], inner[:, 1], np.sum(inner ** 2, axis=1)]
    outer_feat = np.c_[outer[:, 0], outer[:, 1], np.sum(outer ** 2, axis=1)]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.4))
    fig.subplots_adjust(wspace=0.38)

    # Left: original space
    ax1.scatter(inner[:, 0], inner[:, 1], color="#3b82f6", s=45, alpha=0.8, label="Class A")
    ax1.scatter(outer[:, 0], outer[:, 1], color="#f97316", s=45, alpha=0.8, label="Class B")
    theta_circ = np.linspace(0, 2 * np.pi, 300)
    r_sep = np.sqrt(0.85)
    ax1.plot(r_sep * np.cos(theta_circ), r_sep * np.sin(theta_circ),
             color="#1e293b", lw=1.5, linestyle="--", label="Boundary (circle)")
    ax1.set_title("Original space", fontsize=11)
    ax1.set_xlabel("$x_1$"); ax1.set_ylabel("$x_2$")
    ax1.legend(fontsize=8.5, framealpha=0.85, loc="upper right")
    ax1.set_aspect("equal")
    ax1.set_xlim(-2.2, 2.2)
    ax1.set_ylim(-2.5, 2.2)
    ax1.text(0, -2.28, "Not linearly separable", ha="center", fontsize=9,
             color="#64748b", style="italic")

    # Right: feature space - project to (x1, ||x||^2).
    # inner class: r^2 in [0, ~0.49]; outer class: r^2 in [~1.21, ~3.24].
    # A horizontal hyperplane at r^2 = 0.85 cleanly separates the two classes.
    r2_inner = inner_feat[:, 2]
    r2_outer = outer_feat[:, 2]

    ax2.scatter(inner_feat[:, 0], r2_inner,
                color="#3b82f6", s=45, alpha=0.85, label="Class A")
    ax2.scatter(outer_feat[:, 0], r2_outer,
                color="#f97316", s=45, alpha=0.85, label="Class B")

    sep_val = 0.85
    ax2.axhline(sep_val, color="#1e293b", lw=1.5, linestyle="--", label="Hyperplane")
    ax2.fill_between([-2, 2], -0.2, sep_val, alpha=0.07, color="#3b82f6")
    ax2.fill_between([-2, 2], sep_val, 3.7, alpha=0.07, color="#f97316")
    ax2.set_title(r"Feature space after $\varphi$:  $\varphi(\mathbf{x}) = (x_1,\, \|\mathbf{x}\|^2)$",
                  fontsize=10)
    ax2.set_xlabel("$x_1$")
    ax2.set_ylabel(r"$\|\mathbf{x}\|^2$", fontsize=11)
    ax2.set_xlim(-2.0, 2.0)
    ax2.set_ylim(-0.2, 3.7)
    ax2.legend(fontsize=8.5, framealpha=0.85, loc="upper right")
    # Label each region inside its band
    ax2.text(0, 0.97, r"Linearly separable $\downarrow$", ha="center", fontsize=8.5,
             color="#059669", style="italic", fontweight="bold")

    fig.suptitle(
        "Kernel Trick - $K(\\mathbf{x}_i, \\mathbf{x}_j) = \\exp(-\\gamma \\|\\mathbf{x}_i - \\mathbf{x}_j\\|^2)$",
        fontsize=11, y=1.02,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.97])
    _save(fig, "kernel_trick")


# 4. Diagonalization geometry

def diagram_diagonalization() -> None:
    """
    A = Q Lambda Q^T as four snapshots of the action on the eigenvectors
    v1, v2 (columns of Q). Concrete numbers: Q = R(45 deg),
    Lambda = diag(3, 2), so A = [[2.5, 0.5], [0.5, 2.5]].

    The eigenvectors are tracked (not the standard basis), so the figure
    actually illustrates what diagonalization buys you: in the rotated
    frame the action is pure axis-aligned scaling, and the eigenvectors
    return to their original directions stretched by their eigenvalues.
    """
    fig, axes_grid = plt.subplots(2, 2, figsize=(9, 9))
    axes = list(axes_grid.flat)

    theta = np.pi / 4
    Q = np.array([[np.cos(theta), -np.sin(theta)],
                  [np.sin(theta),  np.cos(theta)]])
    lam = np.diag([3.0, 2.0])
    A = Q @ lam @ Q.T          # [[2.5, 0.5], [0.5, 2.5]]

    # Cumulative transform at each snapshot
    I = np.eye(2)
    Ms      = [I,    Q.T,         lam @ Q.T,   A]
    Ms_prev = [I,    I,           Q.T,         lam @ Q.T]
    titles = [
        (r"start",                     r"$v_1, v_2$ at $\pm 45^\circ$"),
        (r"step 1: apply $Q^{T}$",     r"eigenvectors snap onto axes"),
        (r"step 2: apply $\Lambda$",   r"axis-aligned scaling: $\times 3,\ \times 2$"),
        (r"step 3: apply $Q$ $\;\Rightarrow\; A\mathbf{v}$", r"$v_i$ back along its direction, length $\lambda_i$"),
    ]

    t = np.linspace(0, 2 * np.pi, 200)
    circle = np.c_[np.cos(t), np.sin(t)].T

    red          = "#dc2626"
    blue         = "#2563eb"
    grid_c       = "#94a3b8"
    ell_prev     = "#cbd5e1"   # faint dashed: state entering the panel
    ell_current  = "#0d9488"   # bold solid:   state after the panel's operation

    def _arrow(ax, vec, color):
        ax.annotate(
            "", xy=(vec[0], vec[1]), xytext=(0, 0),
            arrowprops=dict(arrowstyle="-|>", color=color, lw=2.4,
                            shrinkA=0, shrinkB=0, mutation_scale=16),
        )

    def _draw_grid(ax, M, *, extent=4, step=1):
        coords = np.arange(-extent, extent + 0.001, step)
        line_pts = np.linspace(-extent, extent, 60)
        for c in coords:
            pts = M @ np.vstack([np.full_like(line_pts, c), line_pts])
            ax.plot(pts[0], pts[1], color=grid_c, lw=0.7, alpha=0.85, zorder=0)
        for c in coords:
            pts = M @ np.vstack([line_pts, np.full_like(line_pts, c)])
            ax.plot(pts[0], pts[1], color=grid_c, lw=0.7, alpha=0.85, zorder=0)
        ii, jj = np.meshgrid(coords, coords)
        grid_pts = M @ np.vstack([ii.ravel(), jj.ravel()])
        ax.scatter(grid_pts[0], grid_pts[1], s=7, color="#64748b",
                   alpha=0.9, zorder=1)

    for ax, M, M_prev, (op, desc) in zip(axes, Ms, Ms_prev, titles):
        _draw_grid(ax, M)

        # Two ellipses per panel: dashed = state entering the panel,
        # solid  = state after the panel's operation. Same idea as the
        # earlier screenshot, but only on the unit-circle trace, so the
        # grid and arrows stay single-state and uncluttered.
        ell_before = M_prev @ circle
        ell_after  = M @ circle
        ax.plot(ell_before[0], ell_before[1], color=ell_prev, lw=1.1,
                linestyle="--", alpha=0.85, zorder=2)
        ax.plot(ell_after[0],  ell_after[1],  color=ell_current, lw=1.6,
                alpha=0.95, zorder=2.5)

        ax.axhline(0, color="#475569", lw=0.5, zorder=1.5)
        ax.axvline(0, color="#475569", lw=0.5, zorder=1.5)

        # Track the eigenvectors v1, v2 (columns of Q), not the standard basis.
        # M @ Q gives their image at each cumulative step.
        Vt = M @ Q
        _arrow(ax, Vt[:, 0], red)
        _arrow(ax, Vt[:, 1], blue)

        ax.set_xlim(-4.0, 4.0)
        ax.set_ylim(-4.0, 4.0)
        ax.set_aspect("equal")
        ax.set_title(f"{op}\n{desc}", fontsize=10, pad=6)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)

    # Annotate the final panel: eigenvectors stretched by their eigenvalues
    ax_final = axes[-1]
    Av1 = A @ Q[:, 0]   # = 3 * v1
    Av2 = A @ Q[:, 1]   # = 2 * v2
    ax_final.text(Av1[0] + 0.1, Av1[1] - 0.05, r"$A v_1 = 3\,v_1$",
                  color=red, fontsize=9, ha="left", va="top")
    ax_final.text(Av2[0] - 0.1, Av2[1] + 0.1, r"$A v_2 = 2\,v_2$",
                  color=blue, fontsize=9, ha="right", va="bottom")

    from matplotlib.lines import Line2D
    legend_handles = [
        Line2D([0], [0], color=red,  lw=2.4, label=r"$v_1$ (eigenvalue $\lambda_1=3$)"),
        Line2D([0], [0], color=blue, lw=2.4, label=r"$v_2$ (eigenvalue $\lambda_2=2$)"),
    ]
    fig.legend(handles=legend_handles, loc="lower center", ncol=2,
               fontsize=9, frameon=False, bbox_to_anchor=(0.5, -0.01))

    fig.suptitle(
        r"$A = Q\,\Lambda\,Q^{T}$  applied to the eigenvectors $v_1, v_2$",
        fontsize=12, y=0.99,
    )
    fig.tight_layout(rect=[0, 0.04, 1, 0.96])
    _save(fig, "diagonalization")


# 5. PCA 2D intuition

def diagram_pca_intuition() -> None:
    """
    2D point cloud with PC1/PC2 axes, projection dotted lines onto PC1.
    Used in pca.tex.
    """
    rng = np.random.default_rng(3)
    n = 40

    # Elongated cloud at 35 degrees
    angle = np.radians(35)
    cov_aligned = np.array([[3.0, 0.0], [0.0, 0.3]])
    R = np.array([[np.cos(angle), -np.sin(angle)],
                  [np.sin(angle),  np.cos(angle)]])
    cov = R @ cov_aligned @ R.T
    pts = rng.multivariate_normal([0, 0], cov, n)

    # True PC1 direction (max variance eigenvector)
    eigvals, eigvecs = np.linalg.eigh(np.cov(pts.T))
    pc1 = eigvecs[:, np.argmax(eigvals)]
    pc2 = eigvecs[:, np.argmin(eigvals)]

    # Match slide palette: ACCENT (#8a3b1f sienna) for PC1, INK_MUTED gray
    # (#5a564f) for PC2, INK on a PAPER_WARM (#efe9dc) background. No title
    # (slide owns the title), no tick labels, no axis spines, no axis labels:
    # pure visual.
    PAPER     = "#efe9dc"
    ACCENT    = "#8a3b1f"
    INK_SOFT  = "#8b8579"
    DOT_BLUE  = "#3b82f6"
    DOT_LIGHT = "#cbd5e1"

    fig, ax = plt.subplots(figsize=(7.5, 5.5), facecolor=PAPER)
    ax.set_facecolor(PAPER)

    # Projections of first 8 points onto PC1 (shown as dotted lines)
    for p in pts[:8]:
        proj_len = p @ pc1
        proj_pt = proj_len * pc1
        ax.plot([p[0], proj_pt[0]], [p[1], proj_pt[1]],
                color=DOT_LIGHT, lw=1.1, linestyle=":")

    ax.scatter(pts[:, 0], pts[:, 1], color=DOT_BLUE, s=55, alpha=0.80, zorder=3)

    # PC1 and PC2 axes
    scale = 3.2
    ax.annotate("", xy=scale * pc1, xytext=-scale * pc1,
                arrowprops=dict(arrowstyle="->, head_width=0.32, head_length=0.26",
                                color=ACCENT, lw=2.8))
    ax.annotate("", xy=scale * 0.6 * pc2, xytext=-scale * 0.6 * pc2,
                arrowprops=dict(arrowstyle="->, head_width=0.26, head_length=0.22",
                                color=INK_SOFT, lw=2.0))

    # Labels placed at the tip end of each arrow - bigger and bolder so they
    # read at slide size (image ~6 units wide in Manim scene).
    pc1_tip = scale * pc1  # arrow head end (lower-left)
    ax.text(pc1_tip[0] + 1.05, pc1_tip[1] + 0.10, "PC1 (varianta maxima)",
            fontsize=15, color=ACCENT, fontweight="bold",
            ha="left", va="top")
    pc2_tip = scale * 0.6 * pc2  # arrow head end (lower-right)
    ax.text(pc2_tip[0] + 0.18, pc2_tip[1] + 0.05, "PC2",
            fontsize=15, color=INK_SOFT, fontweight="bold",
            ha="left", va="center")

    ax.set_aspect("equal")
    ax.axhline(0, color="#d9d3c6", lw=0.9, zorder=0)
    ax.axvline(0, color="#d9d3c6", lw=0.9, zorder=0)
    # Strip all chrome: tick numbers, spines, frame.
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    fig.tight_layout()
    # Bypass _save (which forces facecolor=white) so the PAPER background
    # is preserved in both PNG (slide) and PDF (referat).
    _WEB_OUT.mkdir(parents=True, exist_ok=True)
    _LATEX_OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(_WEB_OUT / "pca_intuition.png", dpi=130,
                bbox_inches="tight", facecolor=PAPER)
    fig.savefig(_LATEX_OUT / "pca_intuition.pdf",
                bbox_inches="tight", facecolor=PAPER)
    plt.close(fig)
    print("  Saved pca_intuition.png / pca_intuition.pdf")


# 6. Confusion matrix schematic (binary, TP/FN/FP/TN)

def diagram_confusion_schematic() -> None:
    """
    2x2 schematic of binary confusion matrix quadrants for class c.
    Color-coded: green for correct (TP, TN), red for errors (FN, FP).
    Used in aplicatie.tex, replacing the LaTeX table version.
    """
    fig, ax = plt.subplots(figsize=(5.5, 3.6))
    ax.set_xlim(0.2, 3.2)
    ax.set_ylim(0.95, 3.65)
    ax.axis("off")

    cells = [
        (1.5, 2.5, "TP", "true positives",  "#bbf7d0"),
        (2.5, 2.5, "FN", "false negatives", "#fecaca"),
        (1.5, 1.5, "FP", "false positives", "#fecaca"),
        (2.5, 1.5, "TN", "true negatives",  "#bbf7d0"),
    ]

    cell_w, cell_h = 1.0, 1.0
    for cx, cy, main, sub, color in cells:
        rect = FancyBboxPatch(
            (cx - cell_w / 2, cy - cell_h / 2), cell_w, cell_h,
            boxstyle="round,pad=0.01",
            facecolor=color, edgecolor="#1e293b", linewidth=1.2,
        )
        ax.add_patch(rect)
        ax.text(cx, cy + 0.18, main, ha="center", va="center",
                fontsize=20, fontweight="bold", color="#1e293b")
        ax.text(cx, cy - 0.27, sub, ha="center", va="center",
                fontsize=12, style="italic", color="#475569")

    # Column labels (Prezis)
    ax.text(2.0, 3.50, "Prezis", ha="center", va="center",
            fontsize=14, fontweight="bold", color="#1e293b")
    ax.text(1.5, 3.18, r"$c$", ha="center", va="center",
            fontsize=15, color="#1e293b")
    ax.text(2.5, 3.18, r"$\neg c$", ha="center", va="center",
            fontsize=15, color="#1e293b")

    # Row labels (Adevarat)
    ax.text(0.45, 2.0, "Adevarat", ha="center", va="center",
            fontsize=14, fontweight="bold", color="#1e293b", rotation=90)
    ax.text(0.92, 2.5, r"$c$", ha="right", va="center",
            fontsize=15, color="#1e293b")
    ax.text(0.92, 1.5, r"$\neg c$", ha="right", va="center",
            fontsize=15, color="#1e293b")

    fig.tight_layout()
    _save(fig, "confusion_schematic")


# Orchestrator

def generate_all_diagrams() -> None:
    """Generate all conceptual diagrams. Call from train.py or standalone."""
    print("\nGenerating diagrams...")
    diagram_pipeline()
    diagram_svm_hyperplane()
    diagram_kernel_trick()
    diagram_diagonalization()
    diagram_pca_intuition()
    diagram_confusion_schematic()
    print("All diagrams saved.")


if __name__ == "__main__":
    generate_all_diagrams()

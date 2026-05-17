"""
Visualization utilities: eigenfaces, progressive reconstruction,
confusion matrix, scree plot, PCA 2D scatter, per-class accuracy.

All functions save their output to `out_dir` (default: web/static/generated/).
"""

from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")  # non-interactive backend (safe for Flask / headless)
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.pipeline import Pipeline

_DEFAULT_OUT = Path("web/static/generated")


def _save(fig: plt.Figure, filename: str, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / filename
    fig.savefig(path, dpi=120, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  Saved {path}")
    return path


def plot_eigenfaces(
    pipeline: Pipeline,
    image_shape: tuple,
    n_faces: int = 16,
    out_dir: Path = _DEFAULT_OUT,
) -> Path:
    """
    Plot the top n_faces eigenfaces as a grid.

    Eigenfaces are the principal components of the face image space.
    Each one is reshaped from a 1D vector back to image dimensions.
    """
    from src.model import get_pca
    pca = get_pca(pipeline)
    eigenfaces = pca.components_[:n_faces].reshape(n_faces, *image_shape)

    cols = 4
    rows = (n_faces + cols - 1) // cols
    fig, axes = plt.subplots(rows, cols, figsize=(cols * 2.2, rows * 2.5))
    fig.suptitle("Top Eigenfaces (Principal Components)", fontsize=14, y=1.01)

    for i, ax in enumerate(axes.flat):
        if i < n_faces:
            ax.imshow(eigenfaces[i], cmap="bone")
            ax.set_title(f"PC {i+1}", fontsize=9)
        ax.axis("off")

    fig.tight_layout()
    return _save(fig, "eigenfaces_grid.png", out_dir)


def plot_reconstruction(
    pipeline: Pipeline,
    X_sample: np.ndarray,
    image_shape: tuple,
    k_values: list = None,
    out_dir: Path = _DEFAULT_OUT,
) -> Path:
    """
    Show progressive face reconstruction with increasing number of PCA components.

    Parameters
    ----------
    X_sample : ndarray, shape (1, n_features) - one normalized face image
    k_values : list of int - number of components to use at each step
    """
    from src.model import reconstruct_from_pca
    if k_values is None:
        k_values = [10, 25, 50, 100, 150]

    original = X_sample[0].reshape(image_shape)
    n_plots = len(k_values) + 1  # +1 for original

    fig, axes = plt.subplots(1, n_plots, figsize=(n_plots * 2.6, 3.2))
    fig.suptitle("Progressive Reconstruction from PCA Components", fontsize=13)

    axes[0].imshow(original, cmap="gray")
    axes[0].set_title("Original", fontsize=11, pad=8)
    axes[0].axis("off")

    for ax, k in zip(axes[1:], k_values):
        rec = reconstruct_from_pca(pipeline, X_sample, k, image_shape)
        ax.imshow(rec[0], cmap="gray")
        ax.set_title(f"k={k}", fontsize=11, pad=8)
        ax.axis("off")

    fig.subplots_adjust(wspace=0.35)
    fig.tight_layout()
    return _save(fig, "reconstruction.png", out_dir)


def plot_confusion_matrix(
    confusion_mat: np.ndarray,
    target_names: list,
    out_dir: Path = _DEFAULT_OUT,
) -> Path:
    """Heatmap of the confusion matrix."""
    n = len(target_names)
    fig, ax = plt.subplots(figsize=(max(8, n * 1.4), max(6.5, n * 1.1)))
    sns.heatmap(
        confusion_mat,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=target_names,
        yticklabels=target_names,
        ax=ax,
        linewidths=0.5,
        annot_kws={"size": 14},
    )
    ax.set_xlabel("Predicted", fontsize=15)
    ax.set_ylabel("True", fontsize=15)
    ax.set_title("Confusion Matrix", fontsize=16)
    plt.xticks(rotation=30, ha="right", fontsize=13)
    plt.yticks(rotation=0, fontsize=13)
    cbar = ax.collections[0].colorbar
    if cbar is not None:
        cbar.ax.tick_params(labelsize=12)
    fig.tight_layout()
    return _save(fig, "confusion_matrix.png", out_dir)


def plot_scree(
    pipeline: Pipeline,
    out_dir: Path = _DEFAULT_OUT,
) -> Path:
    """
    Scree plot: cumulative explained variance ratio vs number of PCA components.
    Shows how many components are needed to capture a given fraction of variance.
    """
    from src.model import get_pca
    pca = get_pca(pipeline)
    cumvar = np.cumsum(pca.explained_variance_ratio_) * 100
    individual = pca.explained_variance_ratio_ * 100
    n = len(cumvar)

    fig, ax1 = plt.subplots(figsize=(9, 4))
    ax1.bar(range(1, n + 1), individual, alpha=0.4, color="steelblue", label="Individual")
    ax1.set_xlabel("Principal Component", fontsize=11)
    ax1.set_ylabel("Explained Variance (%)", color="steelblue", fontsize=11)
    ax1.tick_params(axis="y", labelcolor="steelblue")

    ax2 = ax1.twinx()
    ax2.plot(range(1, n + 1), cumvar, color="darkorange", linewidth=2, label="Cumulative")
    ax2.axhline(95, color="red", linestyle="--", linewidth=1, alpha=0.7, label="95%")
    ax2.set_ylabel("Cumulative Variance (%)", color="darkorange", fontsize=11)
    ax2.tick_params(axis="y", labelcolor="darkorange")
    ax2.set_ylim(0, 102)

    # Combined legend
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc="center right", fontsize=9)
    ax1.set_title("PCA Explained Variance (Scree Plot)", fontsize=13)
    fig.tight_layout()
    return _save(fig, "scree_plot.png", out_dir)


def plot_pca_scatter(
    pipeline: Pipeline,
    X: np.ndarray,
    y: np.ndarray,
    target_names: list,
    out_dir: Path = _DEFAULT_OUT,
) -> Path:
    """
    Scatter plot of the first 2 PCA components, colored by class.
    Illustrates how classes separate (or don't) in the reduced space.
    """
    from src.model import project_to_pca
    X_pca = project_to_pca(pipeline, X)

    sns.set_style("white")
    fig, ax = plt.subplots(figsize=(10, 6.5))
    ax.set_facecolor("white")
    fig.patch.set_facecolor("white")
    colors = plt.cm.tab10(np.linspace(0, 1, len(target_names)))

    for i, (name, color) in enumerate(zip(target_names, colors)):
        mask = y == i
        ax.scatter(
            X_pca[mask, 0], X_pca[mask, 1],
            label=name, color=color,
            s=30, alpha=0.70, linewidths=0,
        )

    ax.set_xlabel("PC 1", fontsize=12)
    ax.set_ylabel("PC 2", fontsize=12)
    ax.set_title("PCA Projection - First 2 Components", fontsize=14)
    ax.legend(fontsize=10, markerscale=1.8, loc="best", framealpha=0.9)
    fig.tight_layout()
    return _save(fig, "pca_scatter.png", out_dir)


def plot_accuracy_per_class(
    per_class_accuracy: dict,
    out_dir: Path = _DEFAULT_OUT,
) -> Path:
    """Bar chart of accuracy per person."""
    names = list(per_class_accuracy.keys())
    accs = [per_class_accuracy[n] * 100 for n in names]

    fig, ax = plt.subplots(figsize=(max(7, len(names) * 1.6), 5.5))
    bars = ax.bar(names, accs, color="steelblue", edgecolor="white")
    ax.set_ylim(0, 110)
    ax.set_ylabel("Accuracy (%)", fontsize=15)
    ax.set_title("Per-Person Classification Accuracy", fontsize=16)
    ax.tick_params(axis="y", labelsize=13)
    plt.xticks(rotation=35, ha="right", fontsize=15)

    for bar, acc in zip(bars, accs):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1.5,
            f"{acc:.1f}%", ha="center", va="bottom", fontsize=12,
        )

    ax.axhline(np.mean(accs), color="darkorange", linestyle="--",
               linewidth=1.5, label=f"Mean: {np.mean(accs):.1f}%")
    ax.legend(fontsize=12)
    fig.subplots_adjust(bottom=0.32)
    fig.tight_layout()
    return _save(fig, "accuracy_per_class.png", out_dir)


def plot_sample_faces(
    images: np.ndarray,
    names: list,
    out_dir: Path = _DEFAULT_OUT,
    cols: int = 5,
) -> Path:
    """
    Grid of sample face images with their names.
    Used on the website home page.
    """
    n = len(images)
    rows = (n + cols - 1) // cols
    fig, axes = plt.subplots(rows, cols, figsize=(cols * 2, rows * 2.5))

    for i, ax in enumerate(axes.flat):
        if i < n:
            ax.imshow(images[i], cmap="gray")
            # Show only last name to save space
            short = names[i].split()[-1] if names[i] else ""
            ax.set_title(short, fontsize=8)
        ax.axis("off")

    fig.tight_layout()
    return _save(fig, "sample_faces.png", out_dir)


def plot_mean_face(
    pipeline: Pipeline,
    image_shape: tuple,
    out_dir: Path = _DEFAULT_OUT,
) -> Path:
    """
    Save the PCA mean face (the average of all training images) as a PNG.
    This is the 'base' that eigenface coefficients modify - important for
    understanding the reconstruction formula f ≈ μ + Σ αᵢuᵢ.
    """
    from src.model import get_pca
    pca = get_pca(pipeline)
    mean = pca.mean_.reshape(image_shape)

    fig, ax = plt.subplots(figsize=(2.5, 3))
    ax.imshow(mean, cmap="gray", vmin=0, vmax=1)
    ax.set_title(r"Mean face ($\mu$)", fontsize=10)
    ax.axis("off")
    fig.tight_layout(pad=0.3)
    return _save(fig, "mean_face.png", out_dir)


def plot_class_distribution(
    y_train: np.ndarray,
    target_names: list,
    out_dir: Path = _DEFAULT_OUT,
) -> Path:
    """
    Horizontal bar chart showing number of training images per person.
    Makes class imbalance immediately visible.
    """
    counts = [(target_names[i], int((y_train == i).sum())) for i in range(len(target_names))]
    # Sort descending for readability
    counts.sort(key=lambda x: x[1], reverse=True)
    names, vals = zip(*counts)

    fig, ax = plt.subplots(figsize=(7, max(3.5, len(names) * 0.65)))
    bars = ax.barh(names, vals, color="#3b82f6", edgecolor="white", height=0.6)
    ax.set_xlabel("Training images", fontsize=11)
    ax.set_title("Class distribution in training set", fontsize=13)

    for bar, v in zip(bars, vals):
        ax.text(v + 5, bar.get_y() + bar.get_height() / 2,
                str(v), va="center", fontsize=9)

    ax.invert_yaxis()
    ax.set_xlim(0, max(vals) * 1.15)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    return _save(fig, "class_distribution.png", out_dir)


def plot_reconstruction_error(
    pipeline: Pipeline,
    X_test: np.ndarray,
    image_shape: tuple,
    k_values: list = None,
    out_dir: Path = _DEFAULT_OUT,
) -> Path:
    """
    Line chart: mean squared reconstruction error vs number of PCA components.
    Complements the scree plot by showing the error side (decreasing MSE).
    """
    from src.model import reconstruct_from_pca
    if k_values is None:
        # Sample a range of k values up to max components
        pca = pipeline.named_steps["pca"]
        max_k = pca.n_components_
        k_values = sorted(set(
            list(range(1, 11)) + list(range(10, 51, 5)) +
            list(range(50, max_k + 1, 10))
        ))
        k_values = [k for k in k_values if k <= max_k]

    sample = X_test[:30]  # 30 test images is enough for a stable MSE estimate
    mse_values = []
    for k in k_values:
        rec = reconstruct_from_pca(pipeline, sample, k, image_shape)
        mse = np.mean((sample - rec.reshape(len(sample), -1)) ** 2)
        mse_values.append(mse)

    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(k_values, mse_values, color="#6366f1", linewidth=2.2, marker="o",
            markersize=3.5, markerfacecolor="white", markeredgewidth=1.5)
    ax.fill_between(k_values, mse_values, alpha=0.08, color="#6366f1")
    ax.set_xlabel("Number of PCA components ($k$)", fontsize=11)
    ax.set_ylabel("Mean squared error (MSE)", fontsize=11)
    ax.set_title("Reconstruction error vs number of PCA components", fontsize=13)
    ax.axvline(150, color="#dc2626", linestyle="--", linewidth=1.2, alpha=0.7,
               label="$k=150$ (chosen)")
    ax.legend(fontsize=9)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    return _save(fig, "reconstruction_error.png", out_dir)


def generate_all(
    pipeline: Pipeline,
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_test: np.ndarray,
    results: dict,
    target_names: list,
    image_shape: tuple,
    out_dir: Path = _DEFAULT_OUT,
) -> None:
    """
    Generate and save all visualization plots.
    Call this from train.py after training is complete.
    """
    print("\nGenerating visualizations...")
    plot_eigenfaces(pipeline, image_shape, out_dir=out_dir)
    # Pick a random test image for reconstruction demo
    plot_reconstruction(pipeline, X_test[:1], image_shape, out_dir=out_dir)
    plot_confusion_matrix(results["confusion_matrix"], target_names, out_dir=out_dir)
    plot_scree(pipeline, out_dir=out_dir)
    plot_pca_scatter(pipeline, X_train, y_train, target_names, out_dir=out_dir)
    plot_accuracy_per_class(results["per_class_accuracy"], out_dir=out_dir)
    plot_mean_face(pipeline, image_shape, out_dir=out_dir)
    plot_class_distribution(y_train, target_names, out_dir=out_dir)
    plot_reconstruction_error(pipeline, X_test, image_shape, out_dir=out_dir)
    print("All plots saved.")

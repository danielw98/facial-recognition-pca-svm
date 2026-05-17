"""
Data extraction for the interactive eigenface visualizer.
Pre-computed at train time so the API endpoint has no runtime model dependency.
"""

import json
from pathlib import Path

import numpy as np


_OUT_PATH = Path("web/static/generated/eigenfaces_data.json")


def build_eigenfaces_data(
    pipeline,
    X_train: np.ndarray,
    y_train: np.ndarray,
    target_names: list,
    image_shape: tuple,
    n_components: int = 20,
) -> None:
    # Whitening note: pca.transform() returns whitened coefficients and
    # pca.components_ are already scaled. Un-whiten to get display-ready eigenvectors
    # where: face = mean + sum(alpha_i * display_component_i)
    #   display_components[i] = sqrt(explained_variance[i]) * components[i]
    # Then alpha_i from pca.transform() satisfies the standard reconstruction formula.
    pca = pipeline.named_steps["pca"]
    n = min(n_components, pca.n_components_)

    # Un-whiten: multiply each component by sqrt of its explained variance.
    # Result: a display-ready eigenvector that can be summed with pca.transform() coeffs.
    sqrt_var = np.sqrt(pca.explained_variance_[:n])                       # (n,)
    display_components = (sqrt_var[:, np.newaxis] * pca.components_[:n])  # (n, d)

    mean_face = pca.mean_                                                   # (d,)

    # One representative image per person: pick the median (by first PCA coord)
    samples = []
    for class_idx, name in enumerate(target_names):
        mask = y_train == class_idx
        if not mask.any():
            continue
        X_class = X_train[mask]
        coeffs_all = pca.transform(X_class)          # (n_class, n_components)
        median_pc1 = np.median(coeffs_all[:, 0])
        rep_idx = np.argmin(np.abs(coeffs_all[:, 0] - median_pc1))
        coeffs = coeffs_all[rep_idx, :n]             # first n whitened coefficients
        samples.append({
            "name":         name,
            "coefficients": _round(coeffs.tolist()),
        })

    data = {
        "mean_face":               _round(mean_face.tolist()),
        "components":              [_round(c.tolist()) for c in display_components],
        "explained_variance_ratio": _round(pca.explained_variance_ratio_[:n].tolist()),
        "image_shape":             list(image_shape),   # [h, w]
        "n_total_components":      int(pca.n_components_),
        "samples":                 samples,
    }

    _OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(_OUT_PATH, "w") as f:
        json.dump(data, f, separators=(",", ":"))  # compact JSON

    kb = _OUT_PATH.stat().st_size / 1024
    print(f"  Saved eigenfaces_data.json ({kb:.0f} KB, {n} components, "
          f"{len(samples)} sample persons)")


def _round(lst: list, decimals: int = 4) -> list:
    """Round floats to reduce JSON size without losing visual precision."""
    return [round(float(v), decimals) for v in lst]

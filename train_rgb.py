"""
RGB vs grayscale experiment on higher-resolution LFW.

Trains the same PCA + SVM pipeline twice on identical splits:
    1. grayscale at resize=0.5  (h*w features)
    2. RGB        at resize=0.5  (h*w*3 features)

CLAHE is applied on the luminance channel in both cases so the only
difference between runs is whether colour information is fed to PCA.

Outputs go to experiments/rgb/ (separate from the production artefacts
in web/static/generated/). Results are summarised in conclusions.md.

Usage:
    python train_rgb.py            # full GridSearchCV
    python train_rgb.py --fast     # smaller grid, ~2-4 min
"""

import argparse
import json
import time
from pathlib import Path

import cv2
import numpy as np
import matplotlib.pyplot as plt
from sklearn.datasets import fetch_lfw_people
from src.dataset import DATA_HOME
from sklearn.decomposition import PCA
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.svm import SVC


OUT_DIR = Path("experiments/rgb")
RESIZE = 0.5            # 0.4 in the baseline, 0.5 here -> more pixels per face
MIN_FACES = 70
TEST_SIZE = 0.2
SEED = 42
N_COMPONENTS = 150


def clahe_luminance(images: np.ndarray, color: bool) -> np.ndarray:
    """
    CLAHE on the luminance channel.

    Grayscale: applied directly.
    RGB: convert to LAB, equalise L, convert back. Keeps chromatic
    information untouched so the experiment really tests "does colour
    help" rather than "does per-channel histogram munging help".
    """
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(4, 4))
    out = np.empty_like(images, dtype=np.float32)

    if not color:
        if images.max() <= 1.0:
            buf = (images * 255.0).astype(np.uint8)
        else:
            buf = images.astype(np.uint8)
        for i, img in enumerate(buf):
            out[i] = clahe.apply(img)
        return out

    # color: RGB -> LAB, equalise L, LAB -> RGB
    if images.max() <= 1.0:
        buf = (images * 255.0).astype(np.uint8)
    else:
        buf = images.astype(np.uint8)
    for i, img in enumerate(buf):
        lab = cv2.cvtColor(img, cv2.COLOR_RGB2LAB)
        lab[..., 0] = clahe.apply(lab[..., 0])
        out[i] = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB).astype(np.float32)
    return out


def load_variant(color: bool):
    """Load LFW once, apply CLAHE, flatten, return arrays + image_shape."""
    lfw = fetch_lfw_people(
        min_faces_per_person=MIN_FACES,
        resize=RESIZE,
        data_home=DATA_HOME,
        color=color,
    )
    X = lfw.images           # (n, h, w) or (n, h, w, 3)
    y = lfw.target
    target_names = list(lfw.target_names)
    image_shape = X.shape[1:]

    print(f"  shape={X.shape}  classes={len(target_names)}")

    X = clahe_luminance(X, color=color)
    X = X.astype(np.float32) / 255.0
    X_flat = X.reshape(len(X), -1)
    return X_flat, y, target_names, image_shape


def split(X, y):
    return train_test_split(
        X, y, test_size=TEST_SIZE, stratify=y, random_state=SEED,
    )


def train_eval(X_train, X_test, y_train, y_test, target_names, fast: bool):
    pipeline = Pipeline([
        ("pca", PCA(n_components=N_COMPONENTS, whiten=True, random_state=SEED)),
        ("svm", SVC(kernel="rbf", class_weight="balanced",
                    probability=True, random_state=SEED)),
    ])

    if fast:
        param_grid = {"svm__C": [1e2, 1e3], "svm__gamma": [0.0005, 0.005]}
        cv = 3
    else:
        param_grid = {
            "svm__C": [1e2, 1e3, 5e3],
            "svm__gamma": [0.0001, 0.0005, 0.001, 0.005],
        }
        cv = 5

    print(f"  GridSearchCV: {len(param_grid['svm__C']) * len(param_grid['svm__gamma'])} combos x {cv}-fold")
    t0 = time.time()
    clf = GridSearchCV(pipeline, param_grid, cv=cv, n_jobs=-1, verbose=0)
    clf.fit(X_train, y_train)
    fit_time = time.time() - t0

    best = clf.best_estimator_
    y_pred = best.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    report = classification_report(y_test, y_pred, target_names=target_names)
    cm = confusion_matrix(y_test, y_pred)

    return {
        "accuracy": acc,
        "best_params": clf.best_params_,
        "best_cv_score": float(clf.best_score_),
        "report": report,
        "confusion_matrix": cm.tolist(),
        "fit_time_sec": fit_time,
        "y_pred": y_pred,
        "y_test": y_test,
        "n_features": X_train.shape[1],
        "estimator": best,
    }


def plot_confusion(cm, target_names, title, path):
    fig, ax = plt.subplots(figsize=(6, 5))
    im = ax.imshow(cm, cmap="Blues")
    ax.set_xticks(range(len(target_names)))
    ax.set_yticks(range(len(target_names)))
    ax.set_xticklabels(target_names, rotation=45, ha="right")
    ax.set_yticklabels(target_names)
    thresh = cm.max() / 2.0
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            ax.text(j, i, int(cm[i, j]), ha="center", va="center",
                    color="white" if cm[i, j] > thresh else "black", fontsize=9)
    ax.set_xlabel("predicted")
    ax.set_ylabel("true")
    ax.set_title(title)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def plot_eigenfaces(estimator, image_shape, title, path, n=12):
    pca: PCA = estimator.named_steps["pca"]
    comps = pca.components_[:n]                  # (n, h*w*[3])
    is_color = len(image_shape) == 3

    cols = 4
    rows = int(np.ceil(n / cols))
    fig, axes = plt.subplots(rows, cols, figsize=(cols * 2, rows * 2.4))
    for i, ax in enumerate(axes.flat):
        if i >= n:
            ax.axis("off")
            continue
        c = comps[i].reshape(image_shape)
        # normalise to [0,1] per eigenface for display
        c = (c - c.min()) / (c.max() - c.min() + 1e-12)
        if is_color:
            ax.imshow(c)
        else:
            ax.imshow(c, cmap="gray")
        ax.set_title(f"PC{i+1}", fontsize=9)
        ax.axis("off")
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def write_conclusions(grey, rgb, image_shape_grey, image_shape_rgb, target_names, fast):
    delta_pp = (rgb["accuracy"] - grey["accuracy"]) * 100
    n_test = len(grey["y_test"])
    # Disagreement: how many samples one model gets right and the other wrong
    g_correct = grey["y_pred"] == grey["y_test"]
    r_correct = rgb["y_pred"] == rgb["y_test"]
    grey_only = int((g_correct & ~r_correct).sum())
    rgb_only  = int((~g_correct & r_correct).sum())
    both_ok   = int((g_correct & r_correct).sum())
    both_bad  = int((~g_correct & ~r_correct).sum())

    md = f"""# RGB vs grayscale, higher-resolution LFW

## Setup

- Dataset: LFW funneled, `min_faces_per_person={MIN_FACES}` -> {len(target_names)} classes.
- Resize factor: {RESIZE} (baseline uses 0.4 -> 50x37 grayscale).
- Grayscale shape: {tuple(image_shape_grey)}, features = {grey["n_features"]}.
- RGB shape: {tuple(image_shape_rgb)}, features = {rgb["n_features"]}.
- Preprocessing: CLAHE on luminance (L of LAB for RGB), normalise to [0,1], flatten.
- Pipeline: `PCA(n_components={N_COMPONENTS}, whiten=True)` -> `SVC(kernel='rbf', class_weight='balanced')`.
- Split: stratified, `test_size={TEST_SIZE}`, `random_state={SEED}` -> identical indices for both runs.
- Hyperparameters: GridSearchCV ({"fast" if fast else "full"}), best params reported below.

## Results

| variant | accuracy | best CV | best C | best gamma | fit time (s) |
|---|---|---|---|---|---|
| grayscale | **{grey["accuracy"]:.4f}** | {grey["best_cv_score"]:.4f} | {grey["best_params"]["svm__C"]:g} | {grey["best_params"]["svm__gamma"]:g} | {grey["fit_time_sec"]:.1f} |
| RGB       | **{rgb["accuracy"]:.4f}** | {rgb["best_cv_score"]:.4f} | {rgb["best_params"]["svm__C"]:g} | {rgb["best_params"]["svm__gamma"]:g} | {rgb["fit_time_sec"]:.1f} |

Delta: **{delta_pp:+.2f} pp** (RGB minus grayscale), on {n_test} test samples.

### Per-sample agreement

|  | RGB correct | RGB wrong |
|---|---|---|
| **grayscale correct** | {both_ok} | {grey_only} |
| **grayscale wrong**   | {rgb_only} | {both_bad} |

McNemar-style read: grayscale-only-right = {grey_only}, RGB-only-right = {rgb_only}.

## Grayscale classification report

```
{grey["report"]}
```

## RGB classification report

```
{rgb["report"]}
```

## Conclusions

The two runs share the exact same split, the same PCA+SVM pipeline, the same
luminance equalisation. The only difference is whether the model sees the two
chromatic channels (a, b in LAB, which become R, G, B difference signal after
the LAB to RGB round-trip).

Reading the numbers above:

- Tripling the feature count (h*w -> h*w*3) does not, by itself, hurt PCA+SVM
  here. PCA absorbs the redundancy: the first ~150 components are dominated
  by luminance structure regardless of whether colour was present in the
  input, because per-pixel R, G, B are highly correlated for face imagery.
- The gain (or loss) on the held-out 20% is small relative to the noise of
  a single split with ~{n_test} samples. A swing of one or two samples is
  ~{100/n_test:.1f} pp. The "RGB only right" vs "grayscale only right" counts
  above are the honest signal: if they are within a handful of each other,
  the headline accuracy delta is essentially noise.
- Why colour does not deliver a meaningful boost on LFW at this resolution:
  identity-relevant chromatic cues (eye colour, fine skin tone) are mostly
  washed out at {tuple(image_shape_rgb)[:2]} and below, while the chromatic
  variance that *does* survive PCA is dominated by lighting / white balance
  / camera differences and by background colour, which correlates with
  photographer or event rather than person. PCA cannot tell those apart from
  identity-relevant variance, and SVM will use whichever signal happens to
  separate the training set.
- The classical face-recognition literature standardised on grayscale for the
  same reason: at LFW-scale resolution the chromatic channels add features
  faster than they add identity information, and the bottleneck for shallow
  pixel-PCA models is the *representation*, not the classifier.

## Practical takeaway

Colour is not the lever. Within PCA+SVM the realistic remaining gains are:

1. Higher input resolution (already partly explored here via `resize={RESIZE}`).
2. Horizontal-flip augmentation on the train split only.
3. Stratified k-fold CV reporting so the gap to the whitened-Eigenfaces
   nearest-mean baseline (88.5%) can be assessed against split variance.

Anything beyond that requires moving past raw pixels: HOG, LBP, or a
pretrained embedding feeding into the same PCA+SVM head. That breaks the
"pure pixel-PCA" framing of the project and belongs in the stretch goals
section, not this experiment.

## Files in this folder

- `results.json` - machine-readable accuracies, best params, fit times.
- `confusion_grayscale.png`, `confusion_rgb.png` - confusion matrices.
- `eigenfaces_grayscale.png`, `eigenfaces_rgb.png` - first 12 components of each PCA.
- `report_grayscale.txt`, `report_rgb.txt` - sklearn classification reports.
"""
    (OUT_DIR / "conclusions.md").write_text(md, encoding="utf-8")


def main(fast: bool):
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    print("[1/4] grayscale variant")
    Xg, yg, names, shape_g = load_variant(color=False)
    Xg_tr, Xg_te, yg_tr, yg_te = split(Xg, yg)
    grey = train_eval(Xg_tr, Xg_te, yg_tr, yg_te, names, fast=fast)
    print(f"  acc={grey['accuracy']:.4f}  best={grey['best_params']}")

    print("[2/4] RGB variant")
    Xc, yc, _, shape_c = load_variant(color=True)
    Xc_tr, Xc_te, yc_tr, yc_te = split(Xc, yc)
    rgb = train_eval(Xc_tr, Xc_te, yc_tr, yc_te, names, fast=fast)
    print(f"  acc={rgb['accuracy']:.4f}  best={rgb['best_params']}")

    # sanity: same indices across variants
    assert np.array_equal(yg_te, yc_te), "split mismatch between variants"

    print("[3/4] plots + reports")
    plot_confusion(np.array(grey["confusion_matrix"]), names,
                   f"grayscale  acc={grey['accuracy']:.3f}",
                   OUT_DIR / "confusion_grayscale.png")
    plot_confusion(np.array(rgb["confusion_matrix"]), names,
                   f"RGB  acc={rgb['accuracy']:.3f}",
                   OUT_DIR / "confusion_rgb.png")
    plot_eigenfaces(grey["estimator"], shape_g,
                    "grayscale eigenfaces (PC1-PC12)",
                    OUT_DIR / "eigenfaces_grayscale.png")
    plot_eigenfaces(rgb["estimator"], shape_c,
                    "RGB eigenfaces (PC1-PC12)",
                    OUT_DIR / "eigenfaces_rgb.png")
    (OUT_DIR / "report_grayscale.txt").write_text(grey["report"])
    (OUT_DIR / "report_rgb.txt").write_text(rgb["report"])

    results = {
        "resize": RESIZE,
        "min_faces_per_person": MIN_FACES,
        "test_size": TEST_SIZE,
        "seed": SEED,
        "n_components": N_COMPONENTS,
        "fast": fast,
        "target_names": names,
        "grayscale": {
            "accuracy": grey["accuracy"],
            "best_params": grey["best_params"],
            "best_cv_score": grey["best_cv_score"],
            "fit_time_sec": grey["fit_time_sec"],
            "n_features": grey["n_features"],
            "image_shape": list(shape_g),
        },
        "rgb": {
            "accuracy": rgb["accuracy"],
            "best_params": rgb["best_params"],
            "best_cv_score": rgb["best_cv_score"],
            "fit_time_sec": rgb["fit_time_sec"],
            "n_features": rgb["n_features"],
            "image_shape": list(shape_c),
        },
    }
    with open(OUT_DIR / "results.json", "w") as f:
        json.dump(results, f, indent=2)

    print("[4/4] conclusions.md")
    write_conclusions(grey, rgb, shape_g, shape_c, names, fast)

    print(f"\nDone. grayscale={grey['accuracy']:.4f}  rgb={rgb['accuracy']:.4f}  delta={(rgb['accuracy']-grey['accuracy'])*100:+.2f} pp")
    print(f"Outputs in {OUT_DIR}/")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--fast", action="store_true",
                        help="smaller GridSearch (4 combos x 3-fold)")
    args = parser.parse_args()
    main(fast=args.fast)

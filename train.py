"""
Main training script.

Usage:
    python train.py           # with GridSearchCV tuning (slow, ~5-10 min)
    python train.py --fast    # mini GridSearch (4 combos x 3-fold, ~1-2 min)
"""

import argparse
import json
from pathlib import Path

from src.dataset import load_dataset, get_sample_images, DATA_HOME
from src.model import train, evaluate, save_model
from src.visualize import generate_all, plot_sample_faces
from src.diagrams import generate_all_diagrams
from src.api import build_eigenfaces_data


def main(fast: bool = False):
    # 1. Load data
    X_train, X_test, y_train, y_test, target_names, image_shape = load_dataset(
        min_faces_per_person=70,
        data_home=DATA_HOME,
    )

    # 2. Train
    pipeline = train(X_train, y_train, n_components=150, tune=not fast)

    # 3. Evaluate
    results = evaluate(pipeline, X_test, y_test, target_names)

    # 4. Save model
    save_model(pipeline, "models/pca_svm_model.pkl")

    # 5a. Save classification report (text + JSON for styled table)
    out_dir = Path("web/static/generated")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "report.txt").write_text(results["report"])
    with open(out_dir / "report.json", "w") as f:
        json.dump(results["per_class_metrics"], f, indent=2)

    # 5b. Save metadata (for web app)
    Path("models").mkdir(exist_ok=True)
    meta = {
        "target_names": target_names,
        "image_shape": list(image_shape),
        "accuracy": results["accuracy"],
        "n_train": int(len(X_train)),
        "n_test": int(len(X_test)),
        "n_components": 150,
    }
    with open("models/meta.json", "w") as f:
        json.dump(meta, f, indent=2)
    print(f"Metadata saved to models/meta.json")

    # 6. Generate visualizations
    out_dir = Path("web/static/generated")
    generate_all(
        pipeline, X_train, y_train, X_test,
        results, target_names, image_shape,
        out_dir=out_dir,
    )

    # Sample faces for home page
    sample_imgs, sample_names = get_sample_images(n=20, data_home=DATA_HOME)
    plot_sample_faces(sample_imgs, sample_names, out_dir=out_dir)

    # 7. Build eigenface visualizer data (pre-computed for fast API response)
    build_eigenfaces_data(pipeline, X_train, y_train, target_names, image_shape,
                          n_components=50)

    # 8. Generate conceptual diagrams
    generate_all_diagrams()

    print(f"\nDone. Accuracy: {results['accuracy']:.4f}")
    print("Run:  flask --app web/app.py run")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--fast", action="store_true",
                        help="Skip GridSearchCV, use default SVM params")
    args = parser.parse_args()
    main(fast=args.fast)

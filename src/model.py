"""
PCA + SVM pipeline: build, train, evaluate, serialize.
"""

import numpy as np
import joblib
from pathlib import Path
from sklearn.decomposition import PCA
from sklearn.svm import SVC
from sklearn.pipeline import Pipeline
from sklearn.model_selection import GridSearchCV
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score


def build_pipeline(n_components: int = 150) -> Pipeline:
    pca = PCA(n_components=n_components, whiten=True, random_state=42)
    svc = SVC(
        kernel="rbf",
        class_weight="balanced",  # LFW is skewed; largest class has ~8x more images than smallest
        probability=True,         # needed for top-k probabilities in visualizer
        random_state=42,
    )
    return Pipeline([("pca", pca), ("svm", svc)])


def train(
    X_train: np.ndarray,
    y_train: np.ndarray,
    n_components: int = 150,
    tune: bool = True,
) -> Pipeline:
    pipeline = build_pipeline(n_components)

    if tune:
        print("Running GridSearchCV (this may take a while)...")
        param_grid = {
            "svm__C": [1e2, 1e3, 5e3],
            "svm__gamma": [0.0001, 0.0005, 0.001, 0.005],
        }
        n_cv = 5
    else:
        print("Running fast GridSearchCV (4 combos x 3-fold, ~1-2 min)...")
        param_grid = {
            "svm__C": [1e2, 1e3],
            "svm__gamma": [0.0005, 0.005],
        }
        n_cv = 3

    clf = GridSearchCV(
        pipeline,
        param_grid,
        cv=n_cv,
        n_jobs=-1,
        verbose=1,
    )
    clf.fit(X_train, y_train)
    print(f"Best params: {clf.best_params_}")
    print(f"Best CV score: {clf.best_score_:.3f}")
    return clf.best_estimator_


def evaluate(
    pipeline: Pipeline,
    X_test: np.ndarray,
    y_test: np.ndarray,
    target_names: list,
) -> dict:
    y_pred = pipeline.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    report = classification_report(y_test, y_pred, target_names=target_names)
    report_dict = classification_report(y_test, y_pred, target_names=target_names,
                                        output_dict=True)
    cm = confusion_matrix(y_test, y_pred)

    per_class_acc = {}
    for i, name in enumerate(target_names):
        mask = y_test == i
        if mask.sum() > 0:
            per_class_acc[name] = accuracy_score(y_test[mask], y_pred[mask])

    per_class_metrics = {}
    for name in target_names:
        row = report_dict.get(name, {})
        per_class_metrics[name] = {
            "precision": row.get("precision", 0.0),
            "recall":    row.get("recall",    0.0),
            "f1":        row.get("f1-score",  0.0),
            "support":   int(row.get("support", 0)),
        }
    per_class_metrics["weighted avg"] = {
        "precision": report_dict["weighted avg"]["precision"],
        "recall":    report_dict["weighted avg"]["recall"],
        "f1":        report_dict["weighted avg"]["f1-score"],
        "support":   int(report_dict["weighted avg"]["support"]),
    }

    print(f"\nTest accuracy: {acc:.4f}")
    print(report)

    return {
        "accuracy":          acc,
        "report":            report,
        "per_class_metrics": per_class_metrics,
        "confusion_matrix":  cm,
        "y_pred":            y_pred,
        "per_class_accuracy": per_class_acc,
    }


def save_model(pipeline: Pipeline, path: str = "models/pca_svm_model.pkl") -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, path)
    print(f"Model saved to {path}")


def load_model(path: str = "models/pca_svm_model.pkl") -> Pipeline:
    pipeline = joblib.load(path)
    print(f"Model loaded from {path}")
    return pipeline


def get_pca(pipeline: Pipeline) -> PCA:
    """Extract the fitted PCA object from the pipeline."""
    return pipeline.named_steps["pca"]


def get_explained_variance(pipeline: Pipeline) -> np.ndarray:
    """Cumulative explained variance ratio from PCA."""
    return np.cumsum(get_pca(pipeline).explained_variance_ratio_)


def project_to_pca(pipeline: Pipeline, X: np.ndarray) -> np.ndarray:
    """Project raw feature vectors through the PCA step only."""
    return get_pca(pipeline).transform(X)


def reconstruct_from_pca(
    pipeline: Pipeline,
    X: np.ndarray,
    n_components: int,
    image_shape: tuple,
) -> np.ndarray:
    pca = get_pca(pipeline)
    mean = pca.mean_
    components = pca.components_[:n_components]   # (k, n_features)

    # Project: coefficients in reduced space
    X_centered = X - mean
    coords = X_centered @ components.T            # (n, k)

    # Reconstruct in original space
    X_rec = coords @ components + mean            # (n, n_features)
    X_rec = np.clip(X_rec, 0.0, 1.0)
    return X_rec.reshape(-1, *image_shape)

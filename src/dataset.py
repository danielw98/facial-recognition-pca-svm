"""
Dataset loading and preprocessing for LFW (Labeled Faces in the Wild).
"""

from pathlib import Path

import numpy as np
from sklearn.datasets import fetch_lfw_people
from sklearn.model_selection import train_test_split
import cv2


# Absolute path resolved from this file's location, so callers find the LFW
# cache regardless of CWD (e.g. when VS Code Manim Sideview runs the script
# from src/slides/, "data/" used to resolve to a sibling folder and trigger
# a fresh ~200MB download).
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_HOME    = str(PROJECT_ROOT / "data")


def load_dataset(
    min_faces_per_person: int = 70,
    resize: float = 0.4,
    test_size: float = 0.2,
    random_state: int = 42,
    data_home: str = DATA_HOME,
    equalize: bool = True,
):
    print("Loading LFW dataset...")
    lfw = fetch_lfw_people(
        min_faces_per_person=min_faces_per_person,
        resize=resize,
        data_home=data_home,
        color=False,
    )

    X = lfw.images          # shape: (n_samples, h, w), values in [0, 255]
    y = lfw.target
    target_names = list(lfw.target_names)
    image_shape = X.shape[1:]  # (h, w)

    n_samples, h, w = X.shape
    print(f"  {n_samples} images | {len(target_names)} people | {h}x{w} px")
    for i, name in enumerate(target_names):
        count = np.sum(y == i)
        print(f"  [{i}] {name}: {count} images")

    if equalize:
        X = _apply_clahe(X)

    X = X.astype(np.float32) / 255.0
    X_flat = X.reshape(n_samples, -1)  # (n_samples, h*w)

    X_train, X_test, y_train, y_test = train_test_split(
        X_flat, y,
        test_size=test_size,
        stratify=y,
        random_state=random_state,
    )

    print(f"  Train: {len(X_train)} | Test: {len(X_test)}")
    return X_train, X_test, y_train, y_test, target_names, image_shape


def _apply_clahe(images: np.ndarray) -> np.ndarray:
    # sklearn >= 0.24 returns float32 in [0, 1]; older versions use [0, 255].
    # Normalise to uint8 [0, 255] before CLAHE regardless of input range.
    if images.max() <= 1.0:
        images_255 = (images * 255.0).astype(np.uint8)
    else:
        images_255 = images.astype(np.uint8)

    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(4, 4))
    result = np.empty(images.shape, dtype=np.float32)
    for i, img in enumerate(images_255):
        result[i] = clahe.apply(img)   # output is uint8 [0, 255], stored as float32
    return result


def get_sample_images(n: int = 20, random_state: int = 0, **kwargs) -> tuple:
    lfw = fetch_lfw_people(
        min_faces_per_person=kwargs.get("min_faces_per_person", 70),
        resize=kwargs.get("resize", 0.4),
        data_home=kwargs.get("data_home", DATA_HOME),
        color=False,
    )
    rng = np.random.default_rng(random_state)
    indices = rng.choice(len(lfw.images), size=min(n, len(lfw.images)), replace=False)
    images = lfw.images[indices].astype(np.float32) / 255.0
    names = [lfw.target_names[lfw.target[i]] for i in indices]
    return images, names

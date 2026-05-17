"""
Render one or more Manim animation scenes for the PCA+SVM presentation.

Usage:
    python -m src.animations                       # render all five (high quality)
    python -m src.animations diag                  # DiagonalizationScene
    python -m src.animations preproc eigen         # two scenes
    python -m src.animations svm --dev             # low quality (854x480 15fps), fast
    python -m src.animations diag --lastframe      # PNG of final frame only

Scenes:
    diag     DiagonalizationScene   (A = Q Lambda Q^T)
    recon    ReconstructionScene    (progressive reconstruction)
    preproc  PreprocessingScene     (color -> gray -> CLAHE -> flatten)
    svm      SVMMarginScene         (max-margin search)
    eigen    EigenfacesScene        (32-face grid)

Dev workflow:
    MANIM_DEV=1 python -m src.animations svm   # same as --dev but env-based
"""

import os
import sys

from ._core import OUT_DIR, render_scene
from .scene_diag    import DiagonalizationScene
from .scene_recon   import ReconstructionScene
from .scene_preproc import PreprocessingScene
from .scene_svm     import SVMMarginScene
from .scene_eigen   import EigenfacesScene

_SCENES = {
    "diag":    (DiagonalizationScene,  "diagonalization"),
    "recon":   (ReconstructionScene,   "reconstruction"),
    "preproc": (PreprocessingScene,    "preprocessing"),
    "svm":     (SVMMarginScene,        "svm_margin"),
    "eigen":   (EigenfacesScene,       "eigenfaces"),
}

if __name__ == "__main__":
    args  = sys.argv[1:]
    dev   = "--dev"       in args;  args = [a for a in args if a != "--dev"]
    last  = "--lastframe" in args;  args = [a for a in args if a != "--lastframe"]

    if dev:
        os.environ["MANIM_DEV"] = "1"

    keys = args if args else list(_SCENES)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    for key in keys:
        if key not in _SCENES:
            print(f"Unknown target '{key}'. Options: {list(_SCENES)}")
            sys.exit(1)
        SceneClass, outname = _SCENES[key]
        mode = "last frame" if last else ("low quality" if dev else "high quality")
        print(f"Rendering {SceneClass.__name__}  [{mode}]...")
        if last:
            # Render only the final frame as a PNG for instant layout checks.
            from pathlib import Path
            from manim import tempconfig
            tmp = Path("C:/tmp/manim_tmp")
            tmp.mkdir(parents=True, exist_ok=True)
            with tempconfig({
                "quality":           "low_quality",
                "output_file":       outname,
                "media_dir":         str(tmp),
                "disable_caching":   True,
                "save_last_frame":   True,
                "write_to_movie":    False,
            }):
                SceneClass().render()
            pngs = list(tmp.rglob("*.png"))
            if pngs:
                import shutil
                dest = OUT_DIR / f"{outname}_lastframe.png"
                dest.unlink(missing_ok=True)
                shutil.move(str(pngs[0]), str(dest))
                print(f"  Saved {dest}")
        else:
            render_scene(SceneClass, outname)

    print("Done.")

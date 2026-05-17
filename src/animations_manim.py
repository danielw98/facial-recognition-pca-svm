"""
Backward-compatibility shim. The animations have moved to src/animations/.

Use:
    python -m src.animations            # render all five
    python -m src.animations diag
    python -m src.animations recon
    python -m src.animations preproc
    python -m src.animations svm
    python -m src.animations eigen
"""

from src.animations.__main__ import *  # noqa: F401, F403
from src.animations.__main__ import _SCENES

if __name__ == "__main__":
    import sys
    from src.animations._core import OUT_DIR, render_scene
    keys = sys.argv[1:] if len(sys.argv) > 1 else list(_SCENES)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for key in keys:
        if key not in _SCENES:
            print(f"Unknown target '{key}'. Options: {list(_SCENES)}")
            sys.exit(1)
        SceneClass, outname = _SCENES[key]
        print(f"Rendering {SceneClass.__name__}...")
        render_scene(SceneClass, outname)
    print("Done.")

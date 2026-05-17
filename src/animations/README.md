# Animations

Manim CE 0.19.0 scenes for the PCA+SVM presentation. Five MP4s rendered at
1920x1080 60fps (white background) and saved to `web/static/generated/animations/`.

## How to render

```
python -m src.animations                # all five
python -m src.animations diag           # one specific scene
python -m src.animations preproc eigen  # two scenes
```

Each scene is a separate file. Shared constants and the render runner live in
`_core.py`. To change a timing, open the relevant `scene_*.py`, find the
`self.play(...)` call or `self.wait(...)`, and edit the duration in seconds.

---

## Scene 1 - Diagonalization  (`scene_diag.py`, output: `diagonalization.mp4`)

**~30s total.**

Shows A = Q L Q^T as three sequential matrix transformations on a NumberPlane.

| Segment | Time | What happens | Key parameter |
|---|---|---|---|
| Equation + matrices | 0-5s | Write A=QLQ^T, fade in A, Q, Lambda | `run_time=1.5 / 1.2`, `wait=1.8` |
| Fade to plane | 5-7s | Equation shrinks to corner, plane appears with eigenvectors | `run_time=1.2` |
| Step 1: Q^T | 7-12s | Plane rotates -45 deg, v1->e1, v2->e2 | `run_time=3.0`, `wait=2.0` |
| Step 2: Lambda | 12-17s | Plane stretches, v1->(3,0), v2->(0,2) | `run_time=3.0`, `wait=2.0` |
| Step 3: Q | 17-22s | Plane rotates +45 deg back, v1->3*v1, v2->2*v2 | `run_time=3.0`, `wait=1.0` |
| Result | 22-30s | Av_i=lambda_i v_i shown at midpoints of vectors | `run_time=0.8 / 1.2`, `wait=3.0` |

**Colors:** v1 = red (`C_V1`), v2 = blue (`C_V2`), ghost = 28% opacity.

**To change:** slow down a step = increase `run_time` in that `self.play(ApplyMatrix(...))`.
Add more wait = increase `self.wait(2.0)` before/after a step.

---

## Scene 2 - Progressive Reconstruction  (`scene_recon.py`, output: `reconstruction.mp4`)

**~22s total.**

Reconstructed face (left) vs. original (right), k counter and MSE track progress.

| Segment | Time | What happens | Key parameter |
|---|---|---|---|
| Title + initial | 0-2.6s | Title appears, mean face + original shown | `run_time=0.8 / 1.0`, `wait=0.8` |
| k steps: 1..24 | 2.6-~12s | Fast transitions at rt=0.35 each | `rt = 0.35 if k < 25` |
| k steps: 25..150 | ~12-19s | Slower transitions at rt=0.65 each | `rt = 0.65` |
| Final hold | 19-22.1s | "k = 150 vs original" label appears | `run_time=0.6`, `wait=2.5` |

**k_steps** list controls which reconstructions are shown:
`[0, 1, 2, 4, 6, 10, 15, 22, 35, 50, 75, 100, 130, 150]`
To add more intermediate steps, insert into this list (rendering takes proportionally longer).

To make all transitions the same speed, change `rt = 0.35 if k < 25 else 0.65` to a fixed value like `rt = 0.5`.

---

## Scene 3 - Preprocessing Pipeline  (`scene_preproc.py`, output: `preprocessing.mp4`)

**~28s total.**

Walks through all 5 preprocessing steps on a George W. Bush LFW image.

| Segment | Time | What happens | Key parameter |
|---|---|---|---|
| Stage 1: color | 0-2.5s | Full-size LFW color image fades in | `run_time=1.0`, `wait=1.5` |
| Stage 2: grayscale | 2.5-5.2s | Color -> gray crossfade | `run_time=1.2`, `wait=1.5` |
| Stage 3: downscale | 5.2-7.9s | Gray -> 50x37 pixelated crossfade | `run_time=1.2`, `wait=1.5` |
| Stage 4: CLAHE | 7.9-10.6s | CLAHE result fades in | `run_time=1.2`, `wait=1.5` |
| Stage 5 start | 10.6-11.8s | Image scales to 75% and moves up; label changes | `run_time=0.8`, `wait=0.4` |
| Stage 5 grid | 11.8-12.4s | 10x7 pixel grid fades in over image | `run_time=0.6`, `wait=0.3` |
| Stage 5 fly | 12.4-15.6s | 70 squares fly to horizontal row (wave effect) | `run_time=2.8`, `lag_ratio=0.04` |
| Stage 5 label | 15.6-16.6s | Brace + x in R^1850 appear | `run_time=1.0` |
| Hold | 16.6-19.1s | Static final frame | `wait=2.5` |

**Flatten parameters:**
- `GRID_C=10, GRID_R=7` - number of representative pixel squares (total: 70)
- `SQ=0.26` - size of each pixel square in Manim units on the image overlay
- `ROW_Y=-2.3` - vertical position of the target row (more negative = lower)
- `ROW_TOTAL=9.5` - total width of the row in Manim units
- `lag_ratio=0.04` - delay between consecutive square animations (smaller = faster wave)
- `run_time=2.8` - total duration of the fly animation

To slow down the wave: increase `run_time` or `lag_ratio`.
To move the row lower: decrease `ROW_Y` (minimum safe: about -3.2).
To show more pixels: increase `GRID_C` and `GRID_R` (more squares = longer render).

---

## Scene 4 - SVM Max-Margin  (`scene_svm.py`, output: `svm_margin.mp4`)

**~19s total.**

Initial wrong hyperplane (y=x) rotates -90 deg to the optimal max-margin
separator (y=-x). Support vectors and margin annotation appear at the end.

| Segment | Time | What happens | Key parameter |
|---|---|---|---|
| Axes + points | 0-2.5s | Grid appears, 20 blue (+1) and 20 orange (-1) dots | `run_time=0.5 / 1.5`, `wait=0.5` |
| Wrong separator | 2.5-5s | Initial y=x line + two dashed margin lines | `run_time=1.5`, `wait=1.0` |
| Rotation | 5-12.5s | All three lines rotate -90 deg simultaneously | `run_time=5.5`, `rate_func=smooth` |
| Hold post-rotation | 12.5-13.5s | Optimal position | `wait=1.0` |
| Support vectors | 12.5-15s | Circles appear on 4 support vectors + label | `run_time=1.5`, `wait=0.5` |
| Margin annotation | 15-19s | Double arrow + 2/||w|| label | `run_time=1.5`, `wait=2.5` |

**Rotation math:** Initial lines y=x, y=x+sqrt(2), y=x-sqrt(2) all pass through
the origin (b=0 for boundary, intercepts for margin). Applying Rotate(-pi/2)
around the origin maps them exactly to y=-x, y=-x+sqrt(2), y=-x-sqrt(2).
The endpoints are pre-clipped so the rotation is geometrically exact.

To slow down the rotation: increase `run_time=5.5` in the Rotate block.
To change data point density: change `(20, 2)` to `(N, 2)` in `rng.normal(...)`.
To change class spread: change `0.45` (std) to a larger/smaller value.

---

## Scene 5 - Eigenfaces Grid  (`scene_eigen.py`, output: `eigenfaces.mp4`)

**~13s total.**

First 32 PCA eigenvectors reshaped to 50x37 and shown as a 4x8 image grid.
Requires `models/pca_svm_model.pkl` to exist (run `python train.py` first).

| Segment | Time | What happens | Key parameter |
|---|---|---|---|
| Title | 0-0.7s | "Eigenfaces (first 32)" + subtitle fade in | `run_time=0.7` |
| Grid appear | 0.7-5.2s | 32 faces appear left-to-right in wave | `lag_ratio=0.07`, `run_time=4.5` |
| Hold | 5.2-9.2s | Full grid visible | `wait=4.0` |

**Grid parameters:**
- `N_SHOW=32` - how many eigenfaces to show (max: 150)
- `ROWS=4, COLS=8` - grid layout (must satisfy ROWS*COLS == N_SHOW)
- `FACE_H=1.45` - height of each face in Manim units
- `buff=0.12` - gap between faces (in `arrange_in_grid`)
- `lag_ratio=0.07` - delay between consecutive FadeIn animations

To show more eigenfaces: change `N_SHOW` and adjust `ROWS/COLS` accordingly
(e.g., 48 faces in 6x8, or 16 faces in 4x4 with larger `FACE_H=2.0`).
To make them appear faster: decrease `lag_ratio` or `run_time`.

---

## File structure

```
src/animations/
    _core.py          # colors (BG/C_*), helpers (_m3, _gray_rgb, _color_rgb), render_scene()
    scene_diag.py     # DiagonalizationScene
    scene_recon.py    # ReconstructionScene
    scene_preproc.py  # PreprocessingScene
    scene_svm.py      # SVMMarginScene
    scene_eigen.py    # EigenfacesScene
    __main__.py       # _SCENES dict + CLI runner
    README.md         # this file
```

## Adding a new animation

1. Create `scene_<name>.py` with your `class MyScene(Scene)`.
2. Import shared colors/helpers: `from ._core import BG, C_INK, ...`
3. Add to `__main__.py`: import the class and add `"key": (MyScene, "output_name")` to `_SCENES`.
4. Run: `python -m src.animations key`
5. Embed in the HTML presentation using the same first-child overlay pattern as
   the other slides (see `C:\tmp\embed_eigenfaces.py` for the template).

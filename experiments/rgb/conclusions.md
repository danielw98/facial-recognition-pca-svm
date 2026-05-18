# RGB vs grayscale, higher-resolution LFW

## Setup

- Dataset: LFW funneled, `min_faces_per_person=70` -> 6 classes, 1218 images.
- Resize factor: 0.5 (production baseline uses 0.4 -> 50x37 grayscale).
- Grayscale shape: (62, 47), 2914 features.
- RGB shape: (62, 47, 3), 8742 features.
- Preprocessing: CLAHE on the L channel of LAB (so the chromatic channels a, b
  are not touched), normalise to [0, 1], flatten.
- Pipeline: `PCA(n_components=150, whiten=True)` -> `SVC(kernel='rbf', class_weight='balanced')`.
- Split: stratified, `test_size=0.2`, `random_state=42`. Identical indices for
  both runs, verified by `assert np.array_equal(yg_te, yc_te)`.
- Hyperparameters: `--fast` GridSearchCV (4 combos x 3-fold).

## Results

| variant | test accuracy | CV best | best C | best gamma | fit time |
|---|---|---|---|---|---|
| grayscale | **0.8607** | 0.8120 | 100 | 0.005 | 4.4 s |
| RGB       | **0.8607** | 0.8304 | 100 | 0.005 | 4.5 s |

Test delta: **+0.00 pp** on 244 samples.
CV delta: **+1.84 pp** for RGB.

### Per-sample agreement on the test set

|  | RGB correct | RGB wrong |
|---|---|---|
| **grayscale correct** | 205 | 5 |
| **grayscale wrong**   | 5 | 29 |

The two models are not making identical predictions. There are 10 disagreements
on the test set, perfectly split (5 grey-only-right, 5 RGB-only-right). The
identical headline accuracy is a coincidence at this sample size, not a sign
that adding chromatic channels is a no-op inside the model.

## Reading the numbers honestly

Three things are true at once and they need to be held simultaneously:

1. **On test, colour adds nothing.** 244 samples, +0/-0. With ~5 swaps per
   direction, a confidence band wider than the disagreement is appropriate:
   one resampling could push either variant ~2 pp in either direction.
2. **In CV, colour is mildly helpful** (+1.84 pp on the 3-fold CV score). This
   is consistent with the RGB pipeline finding *some* additional separating
   signal in chromatic features that the training folds reward. The fact that
   the gain does not transfer to the held-out 20% suggests the CV gain is
   either within fold variance, or the chromatic signal it found is correlated
   with photographer / event / lighting rather than identity, which is exactly
   the spurious-cue concern that motivated the experiment.
3. **The grid optimum landed at the same `(C, gamma)` for both.** That is a
   weak signal that the SVM's job did not change shape between the two
   feature spaces. PCA-with-whitening compresses both into the same kind of
   150-dimensional, unit-variance representation; whether the input had 2914
   or 8742 raw features, the downstream geometry is comparable.

## Why colour does not pay off here

- **Per-pixel R, G, B are highly correlated** for face imagery. The first
  principal components of the colour input still encode mostly luminance
  structure, because that is where the variance lives. After 150 whitened
  components the chromatic-only directions show up far down the spectrum,
  carrying limited variance and limited identity signal.
- **At 62x47, identity-relevant chromatic cues are mostly washed out.** Eye
  colour spans a few pixels; fine skin tone is dominated by lighting and
  white-balance differences across LFW's "in the wild" sources.
- **Background and lighting confound chromatic identity signal.** LFW images
  for one person often share a venue / photographer / camera, so background
  colour correlates with class. PCA does not separate spurious from useful
  variance, and SVM will use whichever direction separates the training set.
  This is the most likely source of the small CV-only gain.
- **Classical face recognition literature standardised on grayscale** for
  exactly these reasons. Eigenfaces, Fisherfaces, LBP variants - all run on
  luminance. The bottleneck for shallow pixel-PCA models is the
  *representation*, not the colour vs grayscale choice.

## Practical takeaway

Colour is not the lever. Within PCA+SVM, the realistic remaining gains, in
order of expected effect:

1. **Horizontal-flip augmentation on the train split only.** Faces are
   roughly symmetric. Cheap, no overfitting risk, typically +1-2 pp.
2. **Higher input resolution** (already partially probed here, 0.4 -> 0.5
   did not move test accuracy meaningfully on this split).
3. **Stratified k-fold CV reporting on the production pipeline,** so the
   gap to the whitened-Eigenfaces nearest-mean baseline (88.5% in
   `internal/eigenfaces_baseline.py`) can be judged against split variance
   rather than against a single number.

Anything beyond that requires moving past raw pixels (HOG, LBP, pretrained
embeddings feeding into the same PCA+SVM head). That breaks the pure
pixel-PCA framing of the project and belongs in stretch goals.

## What the project should claim

The current referat reports SVM 87.3% vs Turk-Pentland nearest-mean 88.5%
(with whitening) and concludes that whitening is the dominant factor. This
RGB experiment reinforces that conclusion: the classifier choice and the
colour choice are both downstream of the representation. The interesting
mathematical lever in this project is the eigendecomposition / SVD step and
the variance whitening, not the input modality.

## Files in this folder

- `results.json` - machine-readable accuracies, best params, fit times.
- `confusion_grayscale.png`, `confusion_rgb.png` - confusion matrices.
- `eigenfaces_grayscale.png`, `eigenfaces_rgb.png` - first 12 PCA components.
- `report_grayscale.txt`, `report_rgb.txt` - sklearn classification reports.
- `train_rgb.py` (project root) - the experiment script. Re-run with
  `python train_rgb.py` for the full GridSearch (5-fold, 12 combos).

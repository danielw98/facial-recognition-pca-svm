# Eigenfaces + SVM

Face recognition pipeline: PCA whitening for dimensionality reduction,
RBF-kernel SVM for classification, trained on Labeled Faces in the Wild (LFW).

**Live site:** <https://marv.danielwagner.ro>
**Paper (PDF):** [`recunoastere-faciala-cu-pca-si-svm.pdf`](referat/recunoastere-faciala-cu-pca-si-svm.pdf)
**Talk slides:** <https://marv.danielwagner.ro/slides> (Manim Community deck, 19 scenes, source under [`src/slides/`](src/slides/))

Master's research project, *Metode Avansate de Reprezentare a Valorilor*, UNSTPB 2025-2026.
Stefan-Daniel Wagner.

---

## Results

| Metric | Value |
|--------|-------|
| Test accuracy | **87.3%** |
| Classifier | SVM, RBF kernel, class-weight balanced |
| Feature space | 150 whitened principal components |
| Dataset | LFW, 6 classes, 50x37 grayscale (1850 features) |
| Train / test split | 973 / 244, stratified 80/20 |

The critical factor is **whitening**: removing it drops accuracy from ~88% to ~64%
while keeping the same SVM hyperparameters.

---

## Figures

**Eigenfaces.** The top 150 principal components learned from LFW.
Each face-shaped basis vector captures a direction of maximum variance in the dataset.

<p align="center"><img src="web/static/generated/eigenfaces_grid.png" width="65%"></p>

**Sample faces.** Six classes from LFW: Colin Powell, Donald Rumsfeld, George W. Bush,
Gerhard Schroeder, Hugo Chavez, Tony Blair. Each shown with CLAHE normalization applied.

<p align="center"><img src="web/static/generated/sample_faces.png" width="65%"></p>

**PCA scatter.** First two principal components, colored by class.
Classes are not linearly separable here; the RBF kernel lifts them into
a higher-dimensional space where the SVM margin is clean.

<p align="center"><img src="web/static/generated/pca_scatter.png" width="55%"></p>

**Confusion matrix.** Per-class predictions on the 244-sample test set.
George W. Bush (largest class) dominates the diagonal; smaller classes benefit
from class-weight balancing.

<p align="center"><img src="web/static/generated/confusion_matrix.png" width="55%"></p>

**Accuracy per class.** Precision, recall, and F1 broken out by person.

<p align="center"><img src="web/static/generated/accuracy_per_class.png" width="70%"></p>

**Reconstruction error vs. components.** Retained variance as a function of
the number of PCA components. The elbow at ~150 components justifies the choice.

<p align="center"><img src="web/static/generated/scree_plot.png" width="72%"></p>

**Pipeline diagram.** CLAHE -> PCA (whiten) -> GridSearchCV -> SVC with probability.

<p align="center"><img src="web/static/generated/pipeline.png" width="65%"></p>

---

## Project layout

```
.
├── train.py                    train the pipeline, save model + generate all plots
├── build.py                    compile LaTeX paper, build site assets
├── src/
│   ├── dataset.py              load and preprocess LFW (CLAHE, flatten)
│   ├── model.py                build pipeline, train, evaluate, save/load
│   ├── visualize.py            generate all PNG figures
│   ├── animations.py           Manim animation helpers
│   └── slides/                 Manim slide source (s01..s19)
├── web/
│   ├── app.py                  Flask app (marv.danielwagner.ro)
│   ├── templates/
│   └── static/
│       ├── css/
│       ├── js/
│       └── generated/          plots (*.png) + Manim bundle (prezentare-manim.html)
├── referat/
│   └── recunoastere-faciala-cu-pca-si-svm.pdf   final paper
└── slides/                     manim-slides JSON output (render state)
```

---

## Run locally

Requires Python 3.10+.

```bash
pip install -r requirements.txt

# Downloads LFW (~50 MB) on first run, trains, saves model, generates all plots
python train.py

# Start Flask app
FLASK_SECRET=dev flask --app web/app.py run
```

Open <http://localhost:5000>.

The trained model (`models/*.pkl`) and generated assets (`web/static/generated/`) are
not committed - run `train.py` to reproduce them from scratch.

### Docker

```bash
docker build -t eigenfaces-svm .
docker run -p 5000:5000 -e FLASK_SECRET=change-me eigenfaces-svm
```

---

## License

MIT.

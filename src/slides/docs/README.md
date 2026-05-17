# Per-slide documentation

Each `s##.md` describes the corresponding `s##_*.py` scene. **When code changes,
docs change in the same edit.**

## Index (21 slides)

| #   | File | Doc | Title |
|-----|------|-----|-------|
| 01  | `s01_titlu.py`              | [s01.md](s01.md)   | Titlu / cover |
| 01b | `s01b_partea_problema.py`   | [s01b.md](s01b.md) | Partea I - Problema (divider) |
| 02  | `s02_problema.py`           | [s02.md](s02.md)   | Problema (preprocessing) |
| 03  | `s03_context.py`            | [s03.md](s03.md)   | Contextul istoric (Turk & Pentland) |
| 04 | `s04_partea_pca.py`    | [s04.md](s04.md) | Partea II - Reducerea dimensionalitatii |
| 05 | `s05_dataset.py`       | [s05.md](s05.md) | Dataset LFW |
| 06 | `s06_fata_medie.py`    | [s06.md](s06.md) | Centrarea datelor (mean face) |
| 07 | `s07_diagonalizare.py` | [s07.md](s07.md) | A = Q Lambda Q^T |
| 07b| `s07b_svd.py`          | -                | In practica: SVD pe X tilda |
| 08 | `s08_pca_lagrange.py`  | [s08.md](s08.md) | Directia de varianta maxima |
| 09 | `s09_eigenfaces.py`    | [s09.md](s09.md) | Eigenfaces + scree + reconstructie (merged) |
| 10 | `s10_partea_svm.py`    | [s10.md](s10.md) | Partea III - SVM |
| 11 | `s11_svm.py`           | [s11.md](s11.md) | Maximizam marginea |
| 12 | `s12_kernel.py`        | [s12.md](s12.md) | Kernel trick |
| 13 | `s13_pipeline.py`      | [s13.md](s13.md) | Pipeline complet |
| 14 | `s14_rezultate.py`     | [s14.md](s14.md) | 87.3% headline |
| 15 | `s15_confuzie.py`      | [s15.md](s15.md) | Matricea de confuzie |
| 16 | `s16_per_clasa.py`     | [s16.md](s16.md) | Performanta per clasa |
| 17 | `s17_concluzie.py`     | [s17.md](s17.md) | Concluzie + aplicatii |
| 18 | `s18_referinte.py`     | [s18.md](s18.md) | Referinte bibliografice (LaTeX) |
| 19 | `s19_multumesc.py`     | [s19.md](s19.md) | Multumim + intrebari (QR demo) |

## Reading order for someone new

1. Read `../README.md` (project overview)
2. Read `_theme.py` and `_layout.py` to understand shared visual conventions
3. Read this doc index
4. Pick a slide doc and the corresponding `s##_*.py` side by side

## Updating a doc

When you change `s##_*.py`:
- If you changed timing: update the **Beats** section
- If you added/removed elements: update **Layout cheie** + **Beats**
- If you changed math: update **Math afisat**
- If you changed dependencies (new functions / models): update **Date / dependinte**
- If you tweaked parameters: add an entry to **Tweaks comune**

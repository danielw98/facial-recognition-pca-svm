"""
Catalog of slides: (key, scene_file, scene_class).

Single source of truth shared by `__main__.py` (render/probe orchestrator) and
`web/app.py` (dev preview routes). Update here when adding/removing slides.
"""
from pathlib import Path


SCENES = [
    ("01",  "src/slides/s01_titlu.py",            "S01Titlu"),
    ("01b", "src/slides/s01b_partea_problema.py", "S01BParteaProblema"),
    ("02",  "src/slides/s02_problema.py",         "S02Problema"),
    ("03",  "src/slides/s03_context.py",          "S03Context"),
    ("04",  "src/slides/s04_partea_pca.py",       "S04PartePCA"),
    ("05",  "src/slides/s05_dataset.py",          "S05Dataset"),
    ("06",  "src/slides/s06_fata_medie.py",       "S06FataMedie"),
    ("07",  "src/slides/s07_diagonalizare.py",    "S07Diagonalizare"),
    ("07b", "src/slides/s07b_svd.py",             "S07BSvd"),
    ("08",  "src/slides/s08_pca_lagrange.py",     "S08PCALagrange"),
    ("09",  "src/slides/s09_eigenfaces.py",       "S09Eigenfaces"),
    ("10",  "src/slides/s10_partea_svm.py",       "S10ParteaSVM"),
    ("11",  "src/slides/s11_svm.py",              "S11SVM"),
    # ("12",  "src/slides/s12_kernel.py",           "S12Kernel"),  # v1 superseded by v2
    ("12v2","src/slides/s12_kernel_v2.py",        "S12KernelV2"),
    ("13",  "src/slides/s13_pipeline.py",         "S13Pipeline"),
    ("14",  "src/slides/s14_rezultate.py",        "S14Rezultate"),
    ("15",  "src/slides/s15_confuzie.py",         "S15Confuzie"),
    ("16",  "src/slides/s16_per_clasa.py",        "S16PerClasa"),
    ("17",  "src/slides/s17_concluzie.py",        "S17Concluzie"),
    ("18",  "src/slides/s18_referinte.py",        "S18Referinte"),
    ("19",  "src/slides/s19_multumesc.py",        "S19Multumesc"),
]


# Pretty titles for the dev preview (kept in sync with docs/s##.md headings).
TITLES = {
    "01":  "Cover (titlu)",
    "01b": "Partea I - Problema",
    "02":  "Pipeline preprocesare",
    "03":  "Context istoric (Turk & Pentland 1991)",
    "04":  "Partea II - Reducerea dimensionalitatii",
    "05":  "Dataset LFW",
    "06":  "Centrarea datelor + matricea de covarianta",
    "07":  "Diagonalizare C = Q Lambda Q^T",
    "07b": "În practică: SVD pe X tilda",
    "08":  "Directia de varianta maxima (Lagrange)",
    "09":  "Eigenfaces + reconstructie",
    "10":  "Partea III - SVM",
    "11":  "Maximizam marginea",
    "12":  "Kernel trick (3D paraboloid)",
    "12v2":"Kernel trick v2 (sep_plane + camera 72/-50)",
    "13":  "Pipeline complet",
    "14":  "Rezultate (87.3%)",
    "15":  "Matricea de confuzie",
    "16":  "Performanta per clasa",
    "17":  "Concluzie + aplicatii",
    "18":  "Referințe bibliografice",
    "19":  "Mulțumim + întrebări (QR demo)",
}


def existing_scenes(project_root: Path) -> list[tuple[str, str, str]]:
    """Filter SCENES to those whose source file exists in the given project root."""
    return [(k, f, c) for k, f, c in SCENES if (project_root / f).exists()]


def lookup(key: str) -> tuple[str, str, str] | None:
    """Return SCENES tuple by key, or None."""
    for k, f, c in SCENES:
        if k == key:
            return (k, f, c)
    return None


def neighbours(key: str) -> tuple[str | None, str | None]:
    """Return (prev_key, next_key) for navigation. None at the ends."""
    keys = [k for k, *_ in SCENES]
    if key not in keys:
        return (None, None)
    i = keys.index(key)
    prev_k = keys[i - 1] if i > 0 else None
    next_k = keys[i + 1] if i < len(keys) - 1 else None
    return (prev_k, next_k)

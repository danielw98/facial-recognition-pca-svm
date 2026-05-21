"""
Slide 05 - Datele (LFW dataset overview).
Layout: title + stats sus stanga; caption + grid LFW pe dreapta.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import numpy as np
from manim import (
    Write, FadeIn, Text, Tex, ImageMobject, Group, VGroup,
    LaggedStart, DOWN, UP, LEFT, RIGHT,
)
from src.slides._core import SceneSlide
from src.slides._layout import slide_title
from src.slides._theme import Palette, Fonts, Sizes, Layout
from src.slides._tex_helpers import tex_safe


class S05Dataset(SceneSlide):
    SECTION = "II  ·  Reducerea dimensionalității"

    def construct_content(self):
        # Title sus stanga
        title = slide_title("Dataset: Labeled Faces in the Wild.",
                            font_size=Sizes.TITLE - 12, with_accent_rule=True)
        title.scale(0.9)
        title.move_to((
            Layout.LEFT_EDGE + Layout.MARGIN_X + title.width / 2,
            Layout.TOP_EDGE - 1.3, 0.0,
        ))

        # Stats sub title - LaTeX (kerning critic la sizes mici)
        def stat(num, label):
            n = Tex(tex_safe(rf"\textbf{{{num}}}"),
                    color=Palette.ACCENT, font_size=56)
            l = Tex(tex_safe(rf"\MakeUppercase{{{label}}}"),
                    color=Palette.INK_SOFT, font_size=22)
            return VGroup(n, l).arrange(DOWN, buff=0.12, aligned_edge=LEFT)

        stats = VGroup(
            stat("1 217", "imagini"),
            stat("6", "persoane"),
            stat(r"$50 \times 37$", "pixeli"),
        ).arrange(RIGHT, buff=0.9, aligned_edge=DOWN)
        stats.move_to((
            Layout.LEFT_EDGE + Layout.MARGIN_X + stats.width / 2,
            Layout.TOP_EDGE - 2.6, 0.0,
        ))

        # Captions - reformulate, doua linii separate
        caption_top = Text(
            "Lideri politici, anii 2000.",
            font=Fonts.SERIF, font_size=Sizes.SUBTITLE - 2,
            color=Palette.INK, slant="ITALIC",
        ).scale(0.85)
        caption_mid = Tex(
            tex_safe(r"Iluminare și unghiuri de pozare variabile."),
            color=Palette.INK_MUTED, font_size=26,
        )
        caption_bot = Tex(
            tex_safe(r"Filtrăm persoanele cu cel puțin 70 de imagini."),
            color=Palette.INK_MUTED, font_size=26,
        )
        cap_grp = VGroup(caption_top, caption_mid, caption_bot).arrange(
            DOWN, buff=0.25, aligned_edge=LEFT)
        cap_grp.move_to((
            Layout.LEFT_EDGE + Layout.MARGIN_X + cap_grp.width / 2,
            -1.0, 0.0,
        ))

        # Real LFW grid pe dreapta - 5 coloane x 4 randuri = 20 fete
        grid = self._build_lfw_grid(rows=4, cols=5, height_per_face=1.10)
        grid.move_to((3.2, -0.5, 0.0))

        # ── Animate ─────────────────────────────────────────────────────────
        self.play(Write(title), run_time=1.0)
        self.next_slide(notes=(
            "Dataset: Labeled Faces in the Wild (LFW), filtrat la persoane cu >=70 imagini. "
            "Rezultat: 6 persoane, 1217 imagini total. In general LIDERI politici din anii 2000 (Bush, Sharon, etc.) "
            "pentru ca jurnalismul le-a fotografiat des. "
            "Iluminare si unghiuri VARIABILE - NU e dataset de studio. Fotografii reale din presa. "
            "ANALOGIE non-math: imagineaza un album de fotografii din ziare - "
            "fiecare persoana e fotografiata in zeci de situatii diferite (zambind, sever, in profil, lumina puternica/slaba). "
            "Modelul trebuie sa invete CINE e persoana, nu in CE conditii e fotografiata. "
            "In dreapta vedeti 20 fete random - ca sa aveti o senzatie despre variabilitate."
        ))
        self.play(FadeIn(stats, shift=0.2 * UP), run_time=0.6)
        self.next_slide()
        self.play(FadeIn(cap_grp, shift=0.1 * UP), run_time=0.5)
        # Grid LaggedStart wave
        self.play(
            LaggedStart(*[FadeIn(im) for im in grid],
                        lag_ratio=0.04),
            run_time=2.0,
        )
        self.wait(1.5)
        self.next_slide()

    # ── Helpers ─────────────────────────────────────────────────────────────

    def _build_lfw_grid(self, rows, cols, height_per_face):
        """Load LFW dataset, take rows*cols faces, return Group arranged in grid."""
        try:
            from src.dataset import load_dataset, DATA_HOME
        except ImportError as e:
            raise RuntimeError(str(e)) from e

        X_train, _, _, _, _, image_shape = load_dataset(
            data_home=DATA_HOME, equalize=True
        )
        # Take a deterministic sample from across the dataset
        rng = np.random.default_rng(13)
        n = rows * cols
        idx = rng.choice(len(X_train), size=n, replace=False)

        def gray_rgb(arr):
            u = (np.clip(arr, 0, 1) * 255).astype(np.uint8)
            return np.stack([u, u, u], axis=-1)

        imgs = Group()
        for i in idx:
            face = X_train[i].reshape(image_shape)
            im = ImageMobject(gray_rgb(face)).set_height(height_per_face)
            imgs.add(im)

        imgs.arrange_in_grid(rows=rows, cols=cols, buff=0.06)
        return imgs

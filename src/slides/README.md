# `src.slides` - build / probe / present

Manim-Slides build orchestrator. Toate comenzile se ruleaza din **project root** (`C:\Daniel\master\an1\sem2\mate\proiect`).

## Comenzi

| Scop | Comanda | Output |
|------|---------|--------|
| Probe rapid (un slide, ultimul cadru) | `python -m src.slides --probe NN --dev` | `internal/probe-frames/probe_NN_lastframe.png` |
| Render un slide (MP4, low quality) | `python -m src.slides NN --dev --no-export` | `media/videos/sNN_*/480p15/SNNClass.mp4` |
| Render un slide (MP4, high quality) | `python -m src.slides NN --no-export` | `media/videos/sNN_*/1080p60/SNNClass.mp4` |
| Render mai multe slide-uri | `python -m src.slides 01 09 11 --no-export` | mai multe MP4-uri |
| Render TOT + export HTML bundle | `python -m src.slides` | `web/static/generated/prezentare-manim.html` (high quality) |
| Render TOT (dev) + HTML | `python -m src.slides --dev` | acelasi HTML, low quality |
| Prezenta interactiv | `python -m src.slides --present` | fereastra fullscreen |
| Acest doc | `python -m src.slides --help` (sau `-h`) | print README.md |

`NN` = cheia numerica din tabelul `SCENES` din `_scenes.py` (`01`..`19`, plus `01b` si `07b`).

## Local preview (no deploy)

Flask app local pe **port 5050** (5000 e ocupat). Bind pe `0.0.0.0` pentru LAN access:

```
$env:FLASK_SECRET="dev"; flask --app web/app.py run --host 0.0.0.0 --port 5050
```

URL-uri:
- Laptop: `http://localhost:5050/slides-dev` (LQ bundle) sau `/slides` (HQ bundle).
- Telefon (LAN): `http://<lan-ip>:5050/slides-dev` - utile pentru scanarea QR-ului din s19. Foloseste `Get-NetIPAddress -AddressFamily IPv4 | Where InterfaceAlias -eq Wi-Fi` ca sa afli adresa LAN.

Bundle deploy `deploy_marv.ps1 --slides` ramane neatins - se ruleaza separat cand deck-ul e gata pentru live.

## Tracker HQ approval

`slides_ok.md` la root-ul proiectului - tabel cu o linie per slide si coloana
`HQ approved`. Cand userul aproba HQ-ul unui slide, marcam `[x]` + data ISO.

## Flag-uri

- `--dev` = `low_quality` (854x480, 15 fps). Default = `high_quality` (1920x1080, 60 fps).
- `--no-export` = render only, sare peste `manim-slides convert --to html`.
- `--probe NN` = randeaza doar ultimul cadru ca PNG (folosind `manim.tempconfig` cu `save_last_frame=True, write_to_movie=False`). **~10s**, ideal pentru iteratii rapide pe layout. NU foloseste manim-slides, deci nu are next_slide() splits.
- `--present` = invoca `manim-slides present` cu toate scenele existente.

## Ce face fiecare comanda intern

1. **Render** (`render()` la `__main__.py:50`): `subprocess.run(["manim-slides", "render", "-q", quality, scene_file, scene_name])`. Quality `l` (low) sau `h` (high).
2. **Convert HTML** (`export_html()` la `__main__.py:58`): `manim-slides convert --to html --one-file <names...> <out>`. Bundleaza intr-un singur HTML cu toate clipurile.
3. **Present** (`present()`): `manim-slides present <names...>`. Necesita ca scenele sa fi fost deja randate (cauta in `slides/files/`).
4. **Probe** (`probe()`): import direct al modulului scena (nu prin manim-slides), `tempconfig({..., save_last_frame: True})`, render -> muta PNG-ul din `C:/tmp/manim_probe/images/` in `internal/probe-frames/`.

## Workflow tipic la editare slide

1. Editezi `s##_*.py` + `docs/s##.md` (sync obligatoriu, vezi `docs/README.md`).
2. `python -m src.slides --probe ## --dev` -> deschide `internal/probe-frames/probe_##_lastframe.png` ca sa vezi layout-ul ultimului cadru.
3. Iteratii pe pozitii / dimensiuni pana arata cum vrei.
4. `python -m src.slides ## --dev --no-export` -> MP4 low quality cu animatia completa, deschide-l ca sa verifici timing-ul si tranzitiile.
5. Cand e gata, `python -m src.slides ##` (sau pe tot `python -m src.slides`) pentru high quality + bundle HTML.

## Adaugare slide nou

1. Creeaza `s##_X.py` cu `class S##X(SceneSlide)` si `construct_content()`.
2. Adauga `(##, "src/slides/s##_X.py", "S##X")` in `SCENES` din `_scenes.py` + linia in `TITLES`.
3. Creeaza `docs/s##.md` (template: Intentie / Beats / Math afisat / Date / Layout / Tweaks - vezi `docs/s06.md` sau `docs/s19.md` ca exemplu).
4. Adauga linia in tabelul din `docs/README.md` si `docs/STATUS.md`.
5. Adauga rand in `slides_ok.md` (HQ tracker).

## Manim-slides splits (`next_slide()`)

`manim-slides` taie un MP4 in cliuri separate la fiecare apel `self.next_slide()` din interiorul `construct_content()`. Bundle-ul HTML pune cliurile inapoi cu navigare keyboard (sageti). `--probe` ignora splits si randeaza doar ultimul frame; `--present` foloseste splits.

## Linkuri rapide

- Skill obligatoriu: `~\.claude\_disabled-skills\prezentare-manim\SKILL.md`
- Conventii vizuale: `_theme.py` (Palette, Fonts, Sizes, Layout)
- Helpers chrome: `_layout.py` (chrome, slide_title, num_badge)
- Base class: `_core.py` (SceneSlide, BasicSlide alias)
- Per-slide docs: `docs/README.md` index + `docs/s##.md`
- Manim docs offline: `C:\Daniel\infra\docs\manim\`
- Reference repos (3b1b/Reducible/Casey-PCA): `inspiration/repos/INDEX.md`

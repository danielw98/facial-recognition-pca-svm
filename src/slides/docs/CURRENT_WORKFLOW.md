# Workflow agreement - marv prezentare manim

Cum colaboram pe deck-ul Manim. Cititi `WORKFLOW.md` pentru starea curenta
in care suntem (state in flux). Acest fisier ramane stabil.

## Ce poate sa-mi ceara user-ul

| Tip cerere | Exemplu | Cum raspund |
|---|---|---|
| **Adaugare slide** | "adauga un slide de multumire cu QR" | Nou `sNN_X.py` + inregistrez in `_scenes.py`, doc `docs/sNN.md`, probe LQ, review |
| **Modificare slide** | "schimba scree-ul sa arate magnitudini" | Edit `sNN_*.py`, probe `--probe NN --dev`, verific PNG, raportez modificari |
| **Modificare globala (font / culoare / paleta)** | "schimba SANS in Calibri" | Edit `_theme.py`, probe sweep TOATE slide-urile, fix overlap-urile cauzate, raport |
| **Layout fix (overlap, text taiat)** | "pe s15 textul iese din frame" | Sub-task: probe slide → identific issue → minimal numeric fix (`.scale()` / `font_size`) → re-probe |
| **Review video** | "vreau sa vad cum arata in animatie" | Render LQ (`python -m src.slides NN --dev --no-export`), copiez in `web/static/generated/videos/`, link `/videos` |
| **Aprobare slide pentru HQ** | "s05 e ok, randeaza HQ" | `python -m src.slides 05` → bifez in `slides_ok.md`, raport size + path bundle |
| **Verificare layout** | "verifica daca toate slide-urile arata bine" | Probe sweep + inspect PNG-uri + raport sumar cu issue-uri per slide |
| **Deploy** | "pune pe live" | NU rulez deploy automat - dau o linie "deploy cu: `deploy_marv.ps1 --slides`" si astept confirmare |
| **Backup live deck** | "fa backup pe server" | `ssh daniel@danielwagner.ro` (fara cheie/parola) → cp curent bundle in `~/data/marv/app/web/static/generated/backups/<timestamp>/` |
| **Pornit / oprit Flask local** | "porneste preview-ul" | `python web/app.py` background pe :5050, deschis Chrome la `/local`, raportez URL LAN |

## Ce voi face MEREU inainte sa scriu cod Manim

**Verifica API-ul manim inainte sa presupui ca o functie/parametru exista.**
Train data poate contine API-uri vechi sau gresite. Inainte de a apela
ceva neclasic (Surface, Dot3D, ApplyMethod kwargs, kwargs pe next_slide,
parametri pentru manim-slides, etc.):

### Ordine de cautare

1. **Local docs** - `C:\Daniel\infra\docs\manim\`
   - `README.md` - cheat sheet rapid (quality flags, tempconfig, common
     mobjects, ValueTracker, animations)
   - `animations.md` - clasele de animatie cu signatura
   - `mobjects.md` - mobjects cu kwargs cunoscute
   - `manim-slides.md` - manim-slides specific (next_slide kwargs, render
     command, convert command, JSON splits)

2. **Inspiration repos clonate** -
   `C:\Daniel\master\an1\sem2\mate\proiect\inspiration\repos\`
   - `3b1b/` - 3blue1brown videos (uses **ManimGL**, not CE - patterns OK,
     imports NU). Cele mai relevante: `_2016/eola/chapter10.py` (eigenvectors),
     `_2021/quick_eigen.py` (modern stil), `_2024/linalg/eigenlecture.py`
     (latest). Index complet in `inspiration/repos/INDEX.md`.
   - `Reducible/` - nipunramk. Relevante: `2022/JPEGImageCompression`,
     `2022/PageRank`. Pattern Manim CE direct.

3. **Web** - cand local nu acopera
   - `WebFetch https://docs.manim.community/en/stable/<path>` - documentatie
     oficiala CE
   - `WebSearch "manim ce <topic>"` cand nu stiu URL-ul exact
   - VERIFICA versiunea - noi rulam **Manim CE 0.19 + manim-slides 5.6**;
     orice API mentionat la 0.18 sau ManimGL e suspect.

4. **Fetch repo nou daca am nevoie de pattern specific** -
   `cd C:\Daniel\master\an1\sem2\mate\proiect\inspiration\repos && git clone <url> <name>` 
   - Apoi update `inspiration/repos/INDEX.md` cu o sectiune noua: ce e
     repo-ul, ce fisiere sunt relevante.
   - Exemple potential utile: `ManimCommunity/manim` (sursa CE pentru
     verify-by-reading), `jeertmans/manim-slides` (pentru next_slide
     internals), `chanind/manim-rubikscube` (3D + interactiune).

### Pyright check imediat dupa edit

Daca am modificat `s##_*.py`, ruleaza implicit pyright pe el. Daca pyright
semneaza necunoasterea unui simbol din `manim.*`, nu e in API si nu il
inventez - cautam alternativa.

## Ce NU fac fara confirmare explicita

- **Deploy** la live (`deploy_marv.ps1 --slides`, `scp`, `ssh ... 'docker
  compose up'`). Mereu astept "da, fa deploy" - nu deduzem din contextul
  "e gata".
- **Force push / branch delete / git reset --hard** pe orice repo.
- **Modificare slide s01** (cover) - cu exceptia: minimal numeric fix
  `.scale()` / `font_size` daca font swap rupe layout-ul; layout-rewrite
  OFF-LIMITS fara intrebare prealabila.
- **Modificare paper LaTeX** (`referat/`) - cu exceptia daca user-ul cere
  explicit.
- **`git commit` / `git push`** - global user rule: las flagging la user.

## Cand starea s-a schimbat - actualizez

- `WORKFLOW.md` (acelasi folder) cand:
  - se schimba pasul activ in pipeline
  - apar issue-uri noi
  - se inchide o decizie tehnica (font, layout, color)
- `slides_ok.md` (root proiect) cand user-ul aproba un slide HQ.
- `docs/sNN.md` cand modific un slide - obligatoriu in acelasi edit cu
  codul.
- `docs/STATUS.md` cand fac sweep gen "toate slide-urile post-font-swap
  re-verificate".

## URL-uri locale de tinut minte (port :5050)

- `http://localhost:5050/local` - landing
- `http://localhost:5050/videos` - per-slide MP4 (LQ)
- `http://localhost:5050/probes` - last-frame PNG gallery
- `http://localhost:5050/slides-dev` - bundle HTML LQ (RevealJS)
- `http://localhost:5050/slides` - bundle HTML HQ (RevealJS)
- LAN (telefon pe acelasi Wi-Fi): `http://192.168.1.134:5050/...`

## Acces server (passwordless)

`ssh daniel@danielwagner.ro` functioneaza fara `-i <key>` si fara parola.
Folosit pentru backup, log inspection, deploy verification. NU folosit
pentru deploy proactiv.

## Daca ma intreaba "ce mai avem"

1. Citesc `WORKFLOW.md` (state curent).
2. Citesc `slides_ok.md` (cati slide-uri sunt aprobate HQ).
3. Verific render in background (cat la `media/videos/`, vs status.json).
4. Raportez sumar in 5 puncte.

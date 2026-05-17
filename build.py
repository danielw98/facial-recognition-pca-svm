"""
build.py - LaTeX paper compilation script.

Checks if any .tex or .bib source file is newer than the compiled PDF.
If yes, compiles the paper (pdflatex + bibtex + pdflatex x2).

Usage:
    python build.py              # compile if sources changed
    python build.py --force      # always recompile
    python build.py --check      # only check, do not compile

Requires pdflatex and bibtex to be on PATH (TeX Live, MiKTeX, etc.).
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

REFERAT_DIR = Path("referat")
TEX_NAME    = "recunoastere-faciala-cu-pca-si-svm"
PDF_OUT     = REFERAT_DIR / f"{TEX_NAME}.pdf"
COPY_TO     = Path("web/static/generated/referat.pdf")


def sources_changed() -> bool:
    """Return True if any .tex or .bib file is newer than the compiled PDF."""
    if not PDF_OUT.exists():
        return True
    pdf_mtime = PDF_OUT.stat().st_mtime
    for pattern in ("*.tex", "chapters/*.tex", "*.bib"):
        for f in REFERAT_DIR.glob(pattern):
            if f.stat().st_mtime > pdf_mtime:
                print(f"  Changed: {f}")
                return True
    return False


def compile_latex() -> bool:
    # Three pdflatex passes: pass 1 generates .aux, bibtex resolves .bbl,
    # passes 2+3 resolve TOC and cross-references.
    if not shutil.which("pdflatex"):
        print("ERROR: pdflatex not found on PATH. Install TeX Live or MiKTeX.")
        return False
    if not shutil.which("bibtex"):
        print("WARNING: bibtex not found. Bibliography may be incomplete.")

    cwd = str(REFERAT_DIR)
    run_opts = dict(cwd=cwd, capture_output=True, text=True)

    tex_file = f"{TEX_NAME}.tex"
    steps = [
        (["pdflatex", "-interaction=nonstopmode", tex_file], "pdflatex pass 1"),
        (["bibtex",   TEX_NAME],                             "bibtex"),
        (["pdflatex", "-interaction=nonstopmode", tex_file], "pdflatex pass 2"),
        (["pdflatex", "-interaction=nonstopmode", tex_file], "pdflatex pass 3"),
    ]

    for cmd, label in steps:
        print(f"  Running {label}...")
        result = subprocess.run(cmd, **run_opts)
        if result.returncode != 0 and "pdflatex" in cmd[0]:
            # Print last 30 lines of log to help diagnose errors
            print(f"  {label} failed (exit {result.returncode})")
            log_path = REFERAT_DIR / f"{TEX_NAME}.log"
            if log_path.exists():
                lines = log_path.read_text(errors="replace").splitlines()
                print(f"\n  --- Last 30 lines of {TEX_NAME}.log ---")
                print("\n".join(lines[-30:]))
            return False

    return True


def main(force: bool = False, check: bool = False) -> int:
    print("Checking LaTeX sources...")

    if not REFERAT_DIR.exists():
        print("ERROR: referat/ directory not found. Run from proiect/ root.")
        return 1

    changed = sources_changed()

    if check:
        print("Sources changed." if changed else "Sources up to date.")
        return 0 if not changed else 1

    if not force and not changed:
        print("Paper is up to date. Use --force to recompile.")
        return 0

    print("Compiling paper...")
    if not compile_latex():
        return 1

    if PDF_OUT.exists():
        COPY_TO.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(PDF_OUT, COPY_TO)
        kb = PDF_OUT.stat().st_size / 1024
        print(f"  PDF ({kb:.0f} KB) copied to {COPY_TO}")
    else:
        print(f"  WARNING: {PDF_OUT.name} not found after compilation.")
        return 1

    print("Done.")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Compile the LaTeX paper.")
    parser.add_argument("--force", action="store_true", help="Recompile unconditionally")
    parser.add_argument("--check", action="store_true", help="Check sources only, no compile")
    args = parser.parse_args()
    sys.exit(main(force=args.force, check=args.check))

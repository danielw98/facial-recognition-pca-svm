"""
Post-process script: shift notes UP by 1 in each manim-slides JSON.

Manim-slides' next_slide(notes=X) attaches X to the slide STARTING after the
call (the upcoming slide), not the slide being finalized. Our notes were
written assuming the opposite, so they end up shifted by 1.

This script:
  1. For each JSON in slides/, shifts notes[i] = notes[i+1] (i < N-1)
  2. For the last slide[N-1], extracts the last next_slide(notes=...) from
     the corresponding .py source file via AST and uses its content
  3. Writes the JSON back

Run AFTER manim-slides render, BEFORE manim-slides convert (bundle).
"""
import ast
import json
import sys
from pathlib import Path


SLIDES_DIR = Path("slides")
SRC_DIR = Path("src/slides")


def find_last_notes_in_source(class_name: str) -> str:
    """Read the .py source matching class_name; return the LAST next_slide notes string."""
    for py in sorted(SRC_DIR.glob("s*.py")):
        txt = py.read_text(encoding="utf-8")
        if f"class {class_name}" not in txt:
            continue
        try:
            tree = ast.parse(txt)
        except SyntaxError:
            continue
        last_notes = ""
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                func = node.func
                name = None
                if isinstance(func, ast.Attribute):
                    name = func.attr
                elif isinstance(func, ast.Name):
                    name = func.id
                if name != "next_slide":
                    continue
                for kw in node.keywords:
                    if kw.arg != "notes":
                        continue
                    val = kw.value
                    # Handle string literal, parenthesized concatenated strings, etc.
                    if isinstance(val, ast.Constant) and isinstance(val.value, str):
                        last_notes = val.value
                    elif isinstance(val, ast.BinOp) and isinstance(val.op, ast.Add):
                        # x + y string concat - try literal_eval
                        try:
                            last_notes = ast.literal_eval(val)
                        except Exception:
                            pass
                    else:
                        # Try generic ast.literal_eval (handles tuple/string concat)
                        try:
                            last_notes = ast.literal_eval(val)
                        except Exception:
                            pass
        return last_notes
    return ""


def shift_notes_in_json(json_path: Path) -> bool:
    """Shift notes UP by 1 in the JSON. Returns True if changed."""
    d = json.loads(json_path.read_text(encoding="utf-8"))
    slides = d.get("slides", [])
    n = len(slides)
    if n == 0:
        return False
    class_name = json_path.stem
    last_notes = find_last_notes_in_source(class_name)
    # Ensure str
    if not isinstance(last_notes, str):
        last_notes = ""

    new_notes = []
    for i in range(n - 1):
        new_notes.append(slides[i + 1].get("notes", ""))
    new_notes.append(last_notes)

    changed = False
    for i, nn in enumerate(new_notes):
        if slides[i].get("notes", "") != nn:
            slides[i]["notes"] = nn
            changed = True

    if changed:
        json_path.write_text(json.dumps(d, indent=2), encoding="utf-8")
    return changed


def main():
    if not SLIDES_DIR.exists():
        print(f"slides/ not found at {SLIDES_DIR.resolve()}", file=sys.stderr)
        sys.exit(1)
    total = 0
    changed_count = 0
    for jp in sorted(SLIDES_DIR.glob("*.json")):
        total += 1
        if shift_notes_in_json(jp):
            changed_count += 1
            print(f"  shifted {jp.name}")
    print(f"\nProcessed {total} JSON files, {changed_count} modified.")


if __name__ == "__main__":
    main()

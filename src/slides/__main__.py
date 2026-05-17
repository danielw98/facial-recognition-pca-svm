"""
Build / present the Manim-Slides presentation.

Usage:
    python -m src.slides                       # render all + export HTML
    python -m src.slides 01 09 11             # render only specified
    python -m src.slides --present            # interactive presenter
    python -m src.slides --dev                # low quality (854x480 15fps)
    python -m src.slides --no-export          # render only, skip HTML
    python -m src.slides --probe 11           # last frame as PNG (instant)
    python -m src.slides --preview            # incremental dev render, no HTML
    python -m src.slides --preview --force    # force re-render even if unchanged
    python -m src.slides --verify             # LQ + extract PNG per sub-slide
    python -m src.slides 09 --verify          # verify single scene
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

# Single source of truth for the slide catalog. Shared with web/app.py
# (the dev preview routes).
from src.slides._scenes import SCENES


OUT_HTML     = Path("web/static/generated/prezentare-manim.html")     # /slides
OUT_HTML_DEV = Path("web/static/generated/prezentare-manim-dev.html") # /slides-dev
SLIDES_DIR = Path("slides")


def strip_wait_for_video_guard(out_path: Path) -> bool:
    """Remove the inline `wait-for-video guard` script if present.
    Returns True if file was modified.

    Past versiune a deck-ului injectata aici un script care bloca tastele
    cat timp video-ul ruleaza. User-ul a cerut sa il scoatem - nav cu
    sageti trebuie sa functioneze instant.
    """
    try:
        html = out_path.read_text(encoding="utf-8")
    except OSError:
        return False
    needle = "<!-- wait-for-video guard"
    start = html.find(needle)
    if start == -1:
        return False
    end_marker = "</script>"
    end = html.find(end_marker, start)
    if end == -1:
        return False
    end += len(end_marker)
    # Inghite si newline-ul de dupa, daca exista
    if end < len(html) and html[end] == "\n":
        end += 1
    new_html = html[:start] + html[end:]
    out_path.write_text(new_html, encoding="utf-8")
    return True
# Files whose modification invalidates ALL scenes (shared theme/layout/base).
SHARED_DEPS = [
    Path("src/slides/_theme.py"),
    Path("src/slides/_layout.py"),
    Path("src/slides/_core.py"),
    Path("src/slides/_scenes.py"),
]


def existing_keys():
    """Skip scenes whose file doesn't exist yet."""
    return [(k, f, c) for k, f, c in SCENES if Path(f).exists()]


def _max_mtime(paths) -> float:
    """Max mtime of given paths (skipping missing)."""
    best = 0.0
    for p in paths:
        pp = Path(p)
        if pp.exists():
            m = pp.stat().st_mtime
            if m > best:
                best = m
    return best


def needs_rerender(scene_file: str, scene_name: str) -> bool:
    """Return True if the scene needs to be (re)rendered.

    True when:
      - slides/<Class>.json is missing, OR
      - the scene .py is newer than the JSON, OR
      - any shared dep (_theme/_layout/_core/_scenes) is newer than the JSON.
    """
    json_path = SLIDES_DIR / f"{scene_name}.json"
    if not json_path.exists():
        return True
    json_mtime = json_path.stat().st_mtime
    src_mtime  = _max_mtime([scene_file, *SHARED_DEPS])
    return src_mtime > json_mtime


def render(scene_file: str, scene_name: str, quality: str):
    print(f"  Rendering {scene_name}  [-q {quality}]...")
    subprocess.run(
        ["manim-slides", "render", "-q", quality, scene_file, scene_name],
        check=True,
    )


def export_html(scene_names: list[str], out_path: Path = OUT_HTML):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    print(f"  Exporting HTML -> {out_path}")
    subprocess.run(
        ["manim-slides", "convert",
         "--to", "html", "--one-file",
         *scene_names, str(out_path)],
        check=True,
    )
    # Daca un build anterior injectase guard-ul, il scoatem la fiecare
    # bundle nou (in caz ca strip-ul de mai jos s-a executat doar pe bundle
    # vechi, urmatorul rebuild ar fi curat oricum - dar paza buna).
    strip_wait_for_video_guard(out_path)


def present(scene_names: list[str]):
    subprocess.run(["manim-slides", "present", *scene_names])


def verify(scene_list, dev: bool = True):
    """LQ render + extract last frame of every sub-slide as PNG.

    Reads slides/<SceneClass>.json (produced by manim-slides render) to know
    which per-sub-slide mp4s belong to the current render. ffmpeg extracts
    the last frame of each into verify/<key>_<SceneClass>_<idx>.png.

    Useful pentru a vedea TOATE intermediate-le, nu doar ultimul cadru
    (gen --probe). Pentru scene cu mai multe next_slide(), genereaza
    N PNG-uri per scena, una per chunk.
    """
    import json as _json
    verify_dir = Path("verify")
    verify_dir.mkdir(exist_ok=True)
    keys_being_verified = {k for k, _, _ in scene_list}
    for old in verify_dir.glob("*.png"):
        head_key = old.stem.split("_", 1)[0]
        if head_key in keys_being_verified:
            old.unlink()

    quality = "l" if dev else "h"
    print(f"=== VERIFY: rendering {len(scene_list)} scene(s) at {'low' if dev else 'high'} quality ===\n")
    total_frames = 0
    for k, scene_file, scene_name in scene_list:
        try:
            render(scene_file, scene_name, quality)
        except subprocess.CalledProcessError as e:
            print(f"  WARN: render failed for {scene_name}: {e}")
            continue

        json_path = SLIDES_DIR / f"{scene_name}.json"
        if not json_path.exists():
            print(f"  WARN: no JSON for {scene_name}")
            continue
        meta = _json.loads(json_path.read_text(encoding="utf-8"))
        sub_files = [Path(s["file"]) for s in meta.get("slides", [])]

        for i, mp4 in enumerate(sub_files):
            if not mp4.exists():
                print(f"  WARN: missing mp4 {mp4}")
                continue
            png_out = verify_dir / f"{k}_{scene_name}_{i:02d}.png"
            try:
                subprocess.run([
                    "ffmpeg", "-y", "-sseof", "-0.2", "-i", str(mp4),
                    "-update", "1", "-q:v", "2", "-loglevel", "error",
                    str(png_out)
                ], check=True)
                total_frames += 1
            except subprocess.CalledProcessError as e:
                print(f"  ffmpeg FAILED on {mp4.name}: {e}")
        print(f"  {scene_name}: {len(sub_files)} sub-slide(s) -> verify/{k}_*.png")

    print(f"\n=== Done. {total_frames} PNGs in {verify_dir}/ ===")


def probe(key: str, dev: bool):
    """Render only the last frame of one scene as a PNG (instant feedback)."""
    match = [(k, f, c) for k, f, c in SCENES if k == key]
    if not match:
        print(f"Unknown scene key: {key!r}")
        sys.exit(1)
    _, scene_file, scene_name = match[0]
    quality = "low_quality" if dev else "high_quality"
    out_dir = Path("internal/probe-frames")
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp = Path("C:/tmp/manim_probe")
    tmp.mkdir(parents=True, exist_ok=True)
    print(f"  Probing {scene_name}...")
    from manim import tempconfig
    sys.path.insert(0, str(Path(scene_file).parent.parent.parent))
    mod_path = scene_file.replace("/", ".").replace(".py", "")
    mod = __import__(mod_path, fromlist=[scene_name])
    SceneClass = getattr(mod, scene_name)
    with tempconfig({
        "quality":         quality,
        "output_file":     f"probe_{key}",
        "media_dir":       str(tmp),
        "save_last_frame": True,
        "write_to_movie":  False,
        "disable_caching": True,
    }):
        try:
            SceneClass().render()
        except ValueError as e:
            # manim-slides post-render fails when write_to_movie=False; PNG is fine
            msg = str(e)
            if not ("Cannot merge an empty list" in msg
                    or "Failed to merge basenames" in msg):
                raise
    pngs = list(tmp.rglob("*.png"))
    if pngs:
        dest = out_dir / f"probe_{key}_lastframe.png"
        dest.unlink(missing_ok=True)
        shutil.move(str(pngs[0]), str(dest))
        print(f"  Saved {dest}")


def show_help():
    """Print the README.md content (single source of truth for usage docs)."""
    readme = Path(__file__).parent / "README.md"
    if readme.exists():
        print(readme.read_text(encoding="utf-8"))
    else:
        print(__doc__)


if __name__ == "__main__":
    args = sys.argv[1:]

    if "--help" in args or "-h" in args:
        show_help()
        sys.exit(0)

    dev        = "--dev"        in args; args = [a for a in args if a != "--dev"]
    pres       = "--present"    in args; args = [a for a in args if a != "--present"]
    no_export  = "--no-export"  in args; args = [a for a in args if a != "--no-export"]
    preview    = "--preview"    in args; args = [a for a in args if a != "--preview"]
    force      = "--force"      in args; args = [a for a in args if a != "--force"]
    verify_md  = "--verify"     in args; args = [a for a in args if a != "--verify"]
    if preview:
        # --preview = "render at dev quality + export prezentare-manim-dev.html"
        # Same revealjs UI as /slides, just lower-quality videos. Used by
        # the /slides-dev Flask route.
        dev = True

    if "--probe" in args:
        i = args.index("--probe")
        if i + 1 >= len(args):
            print("Error: --probe needs a slide key (e.g. --probe 11)")
            sys.exit(1)
        probe(args[i + 1], dev)
        sys.exit(0)

    quality = "l" if dev else "h"

    if pres:
        names = [c for _, f, c in existing_keys()]
        present(names)
        sys.exit(0)

    # Filter to existing scenes only
    available = existing_keys()

    if verify_md:
        if args:
            keys_wanted = set(args)
            target = [(k, f, c) for k, f, c in available if k in keys_wanted]
        else:
            target = available
        verify(target, dev=dev or True)
        sys.exit(0)

    if args:
        keys_wanted = set(args)
        to_render = [(k, f, c) for k, f, c in available if k in keys_wanted]
        missing = keys_wanted - {k for k, *_ in available}
        if missing:
            print(f"Note: skipping non-existent scenes: {sorted(missing)}")
    else:
        to_render = available

    if not to_render:
        print("No scenes to render.")
        sys.exit(0)

    SLIDES_DIR.mkdir(exist_ok=True)

    # Incremental: skip scenes whose JSON is up to date with sources + shared
    # deps. --force overrides; explicit scene keys on the command line also
    # imply force (user typed the key, they want it rendered).
    explicit_request = bool(args)
    actually_rendered = []
    skipped = []
    for k, scene_file, scene_name in to_render:
        if force or explicit_request or needs_rerender(scene_file, scene_name):
            render(scene_file, scene_name, quality)
            actually_rendered.append((k, scene_file, scene_name))
        else:
            print(f"  Skipping {scene_name}  (unchanged)")
            skipped.append((k, scene_file, scene_name))

    if no_export:
        print("\nDone (no HTML export).")
    else:
        # Always bundle every available scene, not just `to_render`. The
        # production /slides HTML must contain the full deck even when we
        # only re-rendered one slide surgically. Other slides' chunks +
        # JSONs from prior renders carry over untouched.
        names = [c for _, _, c in available]
        out_path = OUT_HTML_DEV if preview else OUT_HTML
        export_html(names, out_path=out_path)
        n_re = len(actually_rendered)
        n_sk = len(skipped)
        route = "/slides-dev" if preview else "/slides"
        print(f"\nDone. {n_re} rendered, {n_sk} skipped (unchanged). Bundle: {len(names)} scenes.")
        print(f"Open in browser:")
        print(f"    http://localhost:5000{route}")
        print(f"Output: {out_path}")
        if preview:
            print("Tip: pass --force to re-render even unchanged scenes.")

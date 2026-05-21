"""
Flask web application for the PCA + SVM face recognition demo.

Routes:
    GET  /                          Home - dataset overview + sample faces
    GET  /eigenfaces                Eigenfaces grid + progressive reconstruction
    GET  /metrics                   Model performance metrics (tabbed)
    GET  /referat                   Mathematical theory (tabbed)
    GET  /visualizer                Interactive eigenface composer
    GET  /api/eigenfaces-data       JSON data for the visualizer (cached 1h)
    GET  /paper                     Serve compiled LaTeX PDF
    GET  /prezentare                Standalone bundled presentation (HTML artifact)
    GET  /slides                    Manim-Slides hq presentation (RevealJS bundle)
    GET  /slides-dev                Manim-Slides dev (low quality) bundle
    GET  /slides/verbal             Hidden - speaker notes (general audience)
    GET  /slides/verbal-comisie     Hidden - speaker notes (committee audience)
"""

import json
import os
import sys
from pathlib import Path

# Allow imports from project root when running flask from proiect/
sys.path.insert(0, str(Path(__file__).parent.parent))

from flask import Flask, render_template, redirect, url_for, flash, jsonify, send_file, send_from_directory

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET", "dev-only-not-for-production")

META_PATH = Path(__file__).parent.parent / "models" / "meta.json"

_meta = None


def get_meta() -> dict:
    global _meta
    if _meta is None:
        with open(META_PATH) as f:
            _meta = json.load(f)
    return _meta



@app.route("/")
def index():
    meta = get_meta()
    return render_template("index.html", meta=meta)


@app.route("/eigenfaces")
def eigenfaces():
    return render_template("eigenfaces.html")


@app.route("/metrics")
def metrics():
    meta = get_meta()
    gen = Path(__file__).parent / "static" / "generated"

    # Plain-text report (fallback)
    report_txt_path = gen / "report.txt"
    report = report_txt_path.read_text() if report_txt_path.exists() else None

    # Structured JSON report for styled table
    report_json_path = gen / "report.json"
    report_data = None
    if report_json_path.exists():
        with open(report_json_path) as f:
            report_data = json.load(f)

    return render_template("metrics.html", meta=meta, report=report,
                           report_data=report_data)


@app.route("/referat")
def referat():
    return render_template("referat.html")


@app.route("/visualizer")
def visualizer():
    return render_template("visualizer.html")


@app.route("/team")
def team():
    return render_template("team.html")


@app.route("/api/eigenfaces-data")
def eigenfaces_data():
    """
    Serve pre-computed eigenface data for the interactive visualizer.
    The JSON file is written by train.py via src/api.build_eigenfaces_data().
    Cached by the browser for 1 hour.
    """
    data_path = Path(__file__).parent / "static" / "generated" / "eigenfaces_data.json"
    if not data_path.exists():
        return jsonify({"error": "Model not trained. Run python train.py first."}), 404
    with open(data_path) as f:
        data = json.load(f)
    resp = jsonify(data)
    resp.headers["Cache-Control"] = "public, max-age=3600"
    return resp


@app.route("/paper")
def paper():
    """Serve the compiled LaTeX paper PDF."""
    pdf_path = Path(__file__).parent.parent / "referat" / "recunoastere-faciala-cu-pca-si-svm.pdf"
    if not pdf_path.exists():
        flash("PDF-ul nu a fost compilat inca. Ruleaza: python build.py")
        return redirect(url_for("referat"))
    return send_file(str(pdf_path), mimetype="application/pdf",
                     as_attachment=False, download_name="recunoastere-faciala-cu-pca-si-svm.pdf")


_PREZENTARE_OVERLAY = """
<script>
// The prezentare bundle replaces document.documentElement at the end of unpack
// (see prezentare.html line ~140). That wipes anything we appended to <body>.
// We re-inject our elements after each documentElement mutation.
(function(){
  var BACK_CSS = '#__back-to-site{position:fixed;top:14px;right:14px;z-index:2147483647;'
    + 'display:inline-flex;align-items:center;gap:6px;padding:6px 12px;'
    + 'border-radius:999px;background:rgba(255,255,255,0.55);color:#5a564f;'
    + 'border:1px solid rgba(0,0,0,0.08);'
    + 'font:500 12px/1 -apple-system,BlinkMacSystemFont,sans-serif;'
    + 'text-decoration:none;cursor:pointer;opacity:0.35;'
    + 'transition:opacity .2s,background .2s;backdrop-filter:blur(6px);'
    + '-webkit-backdrop-filter:blur(6px);}'
    + '#__back-to-site:hover{opacity:1;background:rgba(255,255,255,0.95);}'
    + '#__back-to-site kbd{font:600 10px/1 ui-monospace,monospace;'
    + 'background:rgba(0,0,0,0.06);padding:2px 5px;border-radius:4px;'
    + 'border:1px solid rgba(0,0,0,0.08);}';

  function inject(){
    if (!document.body) return;
    if (!document.getElementById('__back-to-site-style')) {
      var s = document.createElement('style');
      s.id = '__back-to-site-style';
      s.textContent = BACK_CSS;
      (document.head || document.documentElement).appendChild(s);
    }
    if (!document.getElementById('__back-to-site')) {
      var a = document.createElement('a');
      a.id = '__back-to-site';
      a.href = '/';
      a.title = 'Inapoi la site (Esc)';
      a.innerHTML = '&larr; Inapoi <kbd>Esc</kbd>';
      document.body.appendChild(a);
    }
    // Eigenfaces slide hidden until a better animation is ready.
    if (!document.getElementById('__eigen-hide')) {
      var es = document.createElement('style');
      es.id = '__eigen-hide';
      es.textContent = 'section[data-label="09 Eigenfaces"]{display:none!important;}';
      (document.head || document.documentElement).appendChild(es);
    }
  }

  inject();

  if (typeof MutationObserver !== 'undefined') {
    new MutationObserver(inject).observe(document, {childList:true, subtree:true});
  } else {
    setInterval(inject, 500);
  }

  // ESC -> back to site. On window (survives document replacement).
  window.addEventListener('keydown', function(e){
    if (e.key === 'Escape' || e.keyCode === 27) {
      window.location.href = '/';
    }
  }, true);

  // P -> play/pause current slide video.
  // Runs in capture phase so it overrides the bundle's own P handler,
  // which has a bug: it resets currentTime=0 on every play.
  window.addEventListener('keydown', function(e){
    if (e.key !== 'p' && e.key !== 'P') return;
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    var vids = Array.prototype.slice.call(document.querySelectorAll('.marv-vid video'));
    var active = vids.filter(function(v){
      var r = v.getBoundingClientRect();
      return r.width > 0 && r.height > 0;
    });
    if (!active.length) return;
    var v = active[0];
    if (v.paused || v.ended) { v.play(); } else { v.pause(); }
    e.preventDefault();
    e.stopImmediatePropagation();
  }, true);
})();
</script>
<a href="/" id="__back-to-site" title="Inapoi la site (Esc)">
  &larr; Inapoi <kbd>Esc</kbd>
</a>
<style id="__back-to-site-style">
#__back-to-site{position:fixed;top:14px;right:14px;z-index:2147483647;
  display:inline-flex;align-items:center;gap:6px;
  padding:6px 12px;border-radius:999px;
  background:rgba(255,255,255,0.55);color:#5a564f;
  border:1px solid rgba(0,0,0,0.08);
  font:500 12px/1 -apple-system,BlinkMacSystemFont,sans-serif;
  text-decoration:none;cursor:pointer;
  opacity:0.35;transition:opacity .2s,background .2s;
  backdrop-filter:blur(6px);-webkit-backdrop-filter:blur(6px);}
#__back-to-site:hover{opacity:1;background:rgba(255,255,255,0.95);}
#__back-to-site kbd{font:600 10px/1 ui-monospace,monospace;
  background:rgba(0,0,0,0.06);padding:2px 5px;border-radius:4px;
  border:1px solid rgba(0,0,0,0.08);}
</style>
"""


@app.route("/prezentare")
def prezentare():
    html_path = Path(__file__).parent / "static" / "prezentare.html"
    if not html_path.exists():
        flash("Prezentarea nu este disponibila.")
        return redirect(url_for("index"))
    html = html_path.read_text(encoding="utf-8")
    if "</head>" in html:
        html = html.replace("</head>", _FAVICON_LINK + "</head>", 1)
    if "</body>" in html:
        html = html.replace("</body>", _PREZENTARE_OVERLAY + "</body>", 1)
    else:
        html += _PREZENTARE_OVERLAY
    return html, 200, {"Content-Type": "text/html; charset=utf-8"}


_FAVICON_LINK = (
    '<link rel="icon" type="image/svg+xml" href="/static/favicon.svg">'
)
_BUNDLE_TITLE = "Recunoaștere facială · PCA + SVM"


def _serve_revealjs_bundle(html_path: Path, rebuild_hint: str):
    """Serve a manim-slides one-file HTML bundle, redirecting to home if absent.

    Injects favicon + custom page title into the bundle's <head>. The bundle
    ships with a generic "Manim Slides" title, which we replace.
    """
    if not html_path.exists():
        flash(f"Prezentarea nu a fost generata inca. Ruleaza: {rebuild_hint}")
        return redirect(url_for("index"))
    html = html_path.read_text(encoding="utf-8")
    # Replace the default manim-slides title; regex tolerates whitespace
    # inside the tag.
    import re
    html = re.sub(r"<title>[^<]*</title>",
                  f"<title>{_BUNDLE_TITLE}</title>", html, count=1)
    if "</head>" in html:
        html = html.replace("</head>", _FAVICON_LINK + "</head>", 1)
    return html, 200, {"Content-Type": "text/html; charset=utf-8"}


@app.route("/slides")
def slides():
    """High-quality Manim-Slides revealjs bundle (built by `python -m src.slides`)."""
    return _serve_revealjs_bundle(
        Path(__file__).parent / "static" / "generated" / "prezentare-manim.html",
        rebuild_hint="python -m src.slides",
    )


def _render_verbal(filename: str):
    import markdown as _md
    md_path = Path(__file__).parent.parent / "src" / "slides" / "docs" / filename
    if not md_path.exists():
        flash("Scriptul verbal nu a fost generat inca.")
        return redirect(url_for("index"))
    md_text = md_path.read_text(encoding="utf-8")
    html_content = _md.markdown(
        md_text,
        extensions=["extra", "tables", "fenced_code", "sane_lists"],
    )
    return render_template("verbal.html", content=html_content)


@app.route("/slides/verbal")
def slides_verbal():
    """Hidden - speaker notes (general audience). Not linked in navbar."""
    return _render_verbal("PREZENTARE_VERBALA.md")


@app.route("/slides/verbal-comisie")
def slides_verbal_comisie():
    """Hidden - speaker notes (committee audience). Not linked in navbar."""
    return _render_verbal("PREZENTARE_VERBALA_COMISIE.md")


@app.route("/slides-dev")
def slides_dev():
    """Dev-quality (854x480 15fps) revealjs bundle - same UI as /slides.

    Built by `python -m src.slides --preview`. Used to iterate fast: render
    low quality, deploy, preview on https://marv.danielwagner.ro/slides-dev,
    repeat. When happy, render the high-quality bundle and deploy /slides.
    """
    return _serve_revealjs_bundle(
        Path(__file__).parent / "static" / "generated" / "prezentare-manim-dev.html",
        rebuild_hint="python -m src.slides --preview",
    )


# ── Local preview shortcuts (dev :5000, served from web/static/generated/) ──
# Permit rute scurte (`/local`, `/videos`, `/probes`) in loc de URL-uri lungi
# `/static/generated/...`. Folosite cand reviewuim deck-ul local pe LAN.

_LOCAL_DIR = Path(__file__).parent / "static" / "generated"


@app.route("/local")
@app.route("/local/")
def local_landing():
    return send_from_directory(_LOCAL_DIR, "local-preview.html")


@app.route("/videos")
@app.route("/videos/")
@app.route("/videos/<path:filename>")
def local_videos(filename="index.html"):
    return send_from_directory(_LOCAL_DIR / "videos", filename)


@app.route("/probes")
@app.route("/probes/")
@app.route("/probes/<path:filename>")
def local_probes(filename="index.html"):
    return send_from_directory(_LOCAL_DIR / "probes", filename)


# Screenshots: PNG-uri per sub-slide (din `verify/` produs de `--verify`).
# Fiecare scena cu next_slide() are mai multe frame-uri; pagina aceasta
# permite navigare arrow-key intre ele.
_VERIFY_DIR = Path(__file__).parent.parent / "verify"


@app.route("/screenshots")
@app.route("/screenshots/")
def local_screenshots():
    return send_from_directory(_LOCAL_DIR, "screenshots.html")


@app.route("/screenshots/img/<path:filename>")
def local_screenshots_img(filename):
    return send_from_directory(_VERIFY_DIR, filename)


@app.route("/screenshots/api/list")
def local_screenshots_list():
    """Return JSON listing of verify/*.png files grouped by scene key."""
    if not _VERIFY_DIR.exists():
        return jsonify({"scenes": [], "total": 0, "error": "verify dir missing"})
    files = sorted(_VERIFY_DIR.glob("*.png"))
    by_key = {}
    for f in files:
        # filename format: <key>_<SceneClass>_<idx>.png
        parts = f.stem.split("_")
        if len(parts) < 3:
            continue
        key = parts[0]
        try:
            idx = int(parts[-1])
        except ValueError:
            continue
        scene_class = "_".join(parts[1:-1])
        by_key.setdefault(key, {"key": key, "cls": scene_class, "frames": []})
        by_key[key]["frames"].append({
            "idx": idx, "filename": f.name,
            "size": f.stat().st_size,
            "mtime": f.stat().st_mtime,
        })
    # Sort frames within each scene by idx; sort scenes by key (handle 01b/07b)
    def _key_sort(k):
        k = k.replace("b", ".5")
        try: return float(k)
        except: return 999
    scenes = sorted(by_key.values(), key=lambda s: _key_sort(s["key"]))
    for s in scenes:
        s["frames"].sort(key=lambda f: f["idx"])
    return jsonify({"scenes": scenes, "total": sum(len(s["frames"]) for s in scenes)})


_DOCS_DIR = Path(__file__).parent.parent / "src" / "slides" / "docs"
_DOCS_CSS = """
<style>
  :root {
    --bg: #f6f2ea; --ink: #1a1815; --muted: #5a564f; --soft: #8b8579;
    --rule: #d7d1c3; --accent: #8a3b1f; --code-bg: #efe9dc;
  }
  body {
    margin: 0; padding: 32px 48px;
    background: var(--bg); color: var(--ink);
    font-family: "Cambria", "Segoe UI", serif; line-height: 1.6;
    max-width: 960px; margin: 0 auto;
  }
  .crumbs {
    font-family: "Cascadia Mono", monospace;
    font-size: 12px; color: var(--soft);
    margin: 32px 0 16px;
  }
  .crumbs a { color: var(--accent); text-decoration: none; }
  .crumbs a:hover { text-decoration: underline; }
  h1 {
    font-family: "Constantia", "Cambria", serif;
    font-weight: 400; font-size: 36px;
    margin: 0 0 16px; padding-bottom: 8px;
    border-bottom: 1px solid var(--rule);
  }
  h2 {
    font-family: "Cambria", serif; font-size: 26px;
    margin: 32px 0 12px; color: var(--ink);
  }
  h3 {
    font-family: "Cambria", serif; font-size: 20px;
    margin: 24px 0 8px; color: var(--muted);
  }
  p, li { color: var(--ink); }
  code {
    background: var(--code-bg); color: var(--accent);
    font-family: "Cascadia Mono", monospace;
    font-size: 0.9em; padding: 2px 6px; border-radius: 3px;
  }
  pre {
    background: var(--code-bg); padding: 12px 16px;
    border-radius: 4px; overflow-x: auto;
    border-left: 3px solid var(--accent);
  }
  pre code { background: none; padding: 0; }
  table {
    border-collapse: collapse; width: 100%;
    margin: 16px 0; font-size: 0.95em;
  }
  th, td {
    text-align: left; padding: 8px 12px;
    border-bottom: 1px solid var(--rule);
  }
  th { color: var(--soft); font-weight: 500;
       font-family: "Cascadia Mono", monospace; font-size: 0.85em;
       text-transform: uppercase; letter-spacing: 0.5px; }
  ul, ol { padding-left: 28px; }
  li { margin: 4px 0; }
  a { color: var(--accent); }
  strong { color: var(--ink); }
  blockquote {
    margin: 16px 0; padding: 8px 16px;
    border-left: 3px solid var(--rule); color: var(--muted);
    font-style: italic;
  }
</style>
"""


def _render_markdown(filename: str, title: str) -> str:
    import markdown as _md
    src = _DOCS_DIR / filename
    if not src.exists():
        return f"<h1>404</h1><p>Not found: {filename}</p>", 404
    text = src.read_text(encoding="utf-8")
    body = _md.markdown(text, extensions=["tables", "fenced_code"])
    return f"""<!doctype html><html lang="ro"><head>
<meta charset="utf-8"><title>{title}</title>{_DOCS_CSS}</head>
<body>
<p class="crumbs"><a href="/local">← local preview</a></p>
{body}
</body></html>"""


@app.route("/workflow")
def workflow_stable():
    return _render_markdown("CURRENT_WORKFLOW.md",
                            "Workflow stabil (process)")


@app.route("/state")
def workflow_state():
    return _render_markdown("WORKFLOW.md",
                            "State curent (iteratie)")


@app.errorhandler(404)
def not_found(e):
    return render_template("error.html", code=404,
                           message="Pagina nu a fost gasita."), 404


@app.errorhandler(500)
def server_error(e):
    return render_template("error.html", code=500,
                           message="Eroare interna. Incearca din nou."), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

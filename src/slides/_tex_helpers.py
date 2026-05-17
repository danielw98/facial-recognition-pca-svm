"""
Shared LaTeX rendering helpers (used pe slide-urile cu text mic unde Pango
sub-pixel kerning sparge cuvinte la sub ~20pt).

Importam din slide:
    from src.slides._tex_helpers import tex_safe
    Tex(tex_safe(r"\textbf{Sirovich, L. și Kirby}"), ...)
"""


import re


def tex_safe(s: str) -> str:
    """Escape Romanian diacritice + reserved LaTeX chars for Tex rendering.

    Skipa chars deja escapate (e.g. \\% nu devine \\\\%). Folosim negative
    lookbehind (?<!\\\\) pentru a detecta DOAR caractere ne-escapate.
    """
    # Step 1: escape ASCII reserved DOAR daca nu sunt precedate de \
    s = re.sub(r"(?<!\\)%", r"\\%", s)
    s = re.sub(r"(?<!\\)#", r"\\#", s)
    s = re.sub(r"(?<!\\)_", r"\\_", s)
    s = re.sub(r"(?<!\\)&", r"\\&", s)
    # Step 2: ASCII " -> smart quotes (alterneaza)
    out = []
    open_q = True
    for ch in s:
        if ch == '"':
            out.append("``" if open_q else "''")
            open_q = not open_q
        else:
            out.append(ch)
    s = "".join(out)
    # Step 3: Romanian diacritice
    return (s.replace("ș", r"\textcommabelow{s}")
             .replace("ț", r"\textcommabelow{t}")
             .replace("Ș", r"\textcommabelow{S}")
             .replace("Ț", r"\textcommabelow{T}")
             .replace("ă", r"\u{a}")
             .replace("â", r"\^{a}")
             .replace("Â", r"\^{A}")
             .replace("î", r"\^{\i}")
             .replace("Î", r"\^{I}")
             .replace("ö", r"\"{o}"))

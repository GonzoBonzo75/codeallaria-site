#!/usr/bin/env python3
"""Aggiunge ?v=<impronta> ai collegamenti a CSS e JS, così i browser scaricano
subito i file nuovi dopo ogni modifica (niente più ricaricamento forzato).

Uso:  python3 tools/versioni.py        (da lanciare prima di ogni pubblicazione)

L'impronta cambia solo se il contenuto del file cambia. Lo usa anche
tools/build_blog.py per le pagine del blog.
"""
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = ["css/style.css", "js/nav.js", "js/booking.js", "js/percorsi.js"]
RE = re.compile(r'((?:href|src)=")((?:\.\./|/)?)(' + "|".join(re.escape(f) for f in FILES) + r')(?:\?v=[0-9a-f]+)?(")')


def impronta(rel):
    return hashlib.sha1((ROOT / rel).read_bytes()).hexdigest()[:8]


def aggiungi_versioni(testo):
    h = {f: impronta(f) for f in FILES}
    return RE.sub(lambda m: f"{m.group(1)}{m.group(2)}{m.group(3)}?v={h[m.group(3)]}{m.group(4)}", testo)


def main():
    cambiati = 0
    for p in sorted(ROOT.rglob("*.html")):
        rel = p.relative_to(ROOT).parts
        if rel[0] in {"admin", "node_modules", ".git"} or p.name.startswith("_t_"):
            continue
        s = p.read_text(encoding="utf-8")
        n = aggiungi_versioni(s)
        if n != s:
            p.write_text(n, encoding="utf-8")
            cambiati += 1
    print(f"Pagine aggiornate: {cambiati}")


if __name__ == "__main__":
    main()

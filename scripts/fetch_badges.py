"""Descarga las etiquetas de `badges` (content.json) a assets/badges/.

Se ejecuta a mano al cambiar la lista. La página sirve las copias guardadas,
así que no depende de que shields.io esté en pie.
"""
from __future__ import annotations

import json
import pathlib
import sys
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "badges"

def main() -> int:
    badges = json.loads((ROOT / "content.json").read_text(encoding="utf-8"))["badges"]
    OUT.mkdir(parents=True, exist_ok=True)
    failed = False
    for b in badges:
        label = urllib.parse.quote(b["name"].replace("-", "--").replace("_", "__"), safe="")
        query = urllib.parse.urlencode(
            {"style": "for-the-badge", "logo": b["logo"], "logoColor": b.get("logo_color", "white")}
        )
        req = urllib.request.Request(
            f"https://img.shields.io/badge/{label}-{b['color']}?{query}",
            headers={"User-Agent": "profile-generator/1.0"},
        )
        with urllib.request.urlopen(req, timeout=60) as r:
            svg = r.read()
        if b"<image" not in svg:
            print(f"  {b['name']}: shields.io no tiene el logo «{b['logo']}»", file=sys.stderr)
            failed = True
            continue
        (OUT / f"{b['logo']}.svg").write_bytes(svg)
        print(f"  {b['logo']}.svg")
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main())

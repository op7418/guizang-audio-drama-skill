#!/usr/bin/env python3
"""Write several scene files from one shared template (one continuous world over several scenes).

Run from the project root after editing the template or re-running align.py:
    python3 <skill>/scripts/build_from_template.py

drama.json:
    "shared": [{"template": "tools/street.tpl.html",
                "scenes": [["s3-street", "s3", 116.0, 70.7], ["s4-fog", "s4", 186.7, 65.94]]}]
Each scene entry is [composition id, id prefix, start, duration]. In the template:
    - every id / class written as `P-name` becomes `<prefix>-name` (ids must be unique on the page,
      and must never equal a scene host id: querySelector would grab the host);
    - data-composition-id="P", const P = "P", const BASE = 0, const D = 1 and const MAN = {}
      are filled in (MAN = assets/img/manifest.json, so layout uses real image sizes);
    - window.__timelines[P] is keyed by the composition id.
The template draws from absolute film time (render(BASE + t)), so the seams never jump.
"""

import json
import pathlib
import re

ROOT = pathlib.Path.cwd()
CFG = json.loads((ROOT / "drama.json").read_text(encoding="utf-8"))
MAN = json.loads((ROOT / "assets" / "img" / "manifest.json").read_text())

for group in CFG.get("shared", []):
    tpl = (ROOT / group["template"]).read_text(encoding="utf-8")
    for cid, pre, base, dur in group["scenes"]:
        s = re.sub(r"(?<![A-Za-z0-9_])P-", pre + "-", tpl)
        s = (s.replace('data-composition-id="P"', f'data-composition-id="{cid}"')
              .replace('const P = "P";', f'const P = "{pre}";')
              .replace("window.__timelines[P] = tl;", f'window.__timelines["{cid}"] = tl;')
              .replace("const BASE = 0;", f"const BASE = {base};")
              .replace("const D = 1;", f"const D = {dur};")
              .replace("const MAN = {};", "const MAN = " + json.dumps(MAN, separators=(",", ":")) + ";"))
        (ROOT / "compositions" / f"{cid}.html").write_text(s, encoding="utf-8")
        print("wrote", cid)

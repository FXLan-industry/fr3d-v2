"""FR3DV2-39 — bras.L sector 10 carve: Blender launcher (standard Python; launches Blender, BelowNormal, <= 8).

    python docs/FR3DV2-39-bras-l-s10-brutes/lancer.py --etape prep   --sortie <out> --refs <refs> --bundle <.blend>
    python docs/FR3DV2-39-bras-l-s10-brutes/lancer.py --etape mesure --sortie <out>

`prep`   : fr3d/blender/enveloppes.py --mode prep (fields of the 29 sites + silhouette, unchanged code) -> <out>/cache.
`mesure` : docs/FR3DV2-39-bras-l-s10-brutes/mesure_s10.py ; with --cles: one Blender per forearm pair (mode paire,
           <out>/paires/) ; without: the analysis (mode analyse, <out>/mesure_s10.json).
Every Blender goes through sous_couche_lancer.executer (FR3DV2-36 registry: lot, PID, start, command, log in
<out>/lots/), which checks at the end that no registered PID is still alive.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

from fr3d.blender import sous_couche_lancer as sl  # noqa: E402

SCRIPTS = {"prep": "fr3d/blender/enveloppes.py", "mesure": "docs/FR3DV2-39-bras-l-s10-brutes/mesure_s10.py",
           "pieces": "docs/FR3DV2-39-bras-l-s10-brutes/pieces_s10.py"}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--etape", required=True, choices=sorted(SCRIPTS))
    p.add_argument("--sortie", required=True)
    p.add_argument("--refs")
    p.add_argument("--bundle")
    p.add_argument("--cles", nargs="*", default=[], help="(mesure) forearm pairs: one Blender each, mode paire")
    a = p.parse_args()
    sortie = Path(a.sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    sl.SCRIPT = SCRIPTS[a.etape]
    etiquette = a.etape
    if a.etape == "prep":
        lots = [["--mode", "prep", "--cache", str(sortie / "cache"), "--refs", a.refs, "--bundle", a.bundle]]
    elif a.etape == "pieces":
        lots = [["--cache", str(sortie / "cache"), "--sortie", str(sortie), "--refs", a.refs, "--bundle", a.bundle]]
    elif a.cles:
        # one Blender per forearm pair (margins on the sector-10 window)
        etiquette = "paires"
        lots = [["--cache", str(sortie / "cache"), "--sortie", str(sortie), "--mode", "paire", "--cle", c] for c in a.cles]
    else:
        lots = [["--cache", str(sortie / "cache"), "--sortie", str(sortie), "--mode", "analyse"]]
    out = sl.executer(lots, etiquette, sortie)
    (sortie / f"registre_{etiquette}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "lots"}, ensure_ascii=False))


if __name__ == "__main__":
    main()

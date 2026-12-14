"""FR3DV2-39 sector 10, three tracks: Blender launcher (standard Python; <= 8 Blender, BelowNormal, PID registry).

    python lancer.py --repo <repo> --etape prep  --sortie <out> --refs <refs> --bundle <.blend>
    python lancer.py --repo <repo> --etape grille --sortie <out>

prep   : fr3d/blender/enveloppes.py --mode prep (unchanged code) -> <out>/cache
grille : grille_s10.py (this folder) -> <out>/grille_s10.npz
Every Blender goes through sous_couche_lancer.executer (FR3DV2-36 registry in <out>/lots, BelowNormal, check that no
registered PID is alive at the end).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--repo", required=True)
    p.add_argument("--etape", required=True, choices=("prep", "grille"))
    p.add_argument("--sortie", required=True)
    p.add_argument("--refs")
    p.add_argument("--bundle")
    a = p.parse_args()
    sys.path.insert(0, str(Path(a.repo).resolve()))
    from fr3d.blender import sous_couche_lancer as sl
    sortie = Path(a.sortie).resolve()
    sortie.mkdir(parents=True, exist_ok=True)
    if a.etape == "prep":
        sl.SCRIPT = "fr3d/blender/enveloppes.py"
        lots = [["--mode", "prep", "--cache", str(sortie / "cache"), "--refs", a.refs, "--bundle", a.bundle]]
    else:
        sl.SCRIPT = str(ICI / "grille_s10.py")
        lots = [["--cache", str(sortie / "cache"), "--sortie", str(sortie), "--repo", str(Path(a.repo).resolve())]]
    out = sl.executer(lots, a.etape, sortie)
    (sortie / f"registre_{a.etape}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "lots"}, ensure_ascii=False))


if __name__ == "__main__":
    main()

"""FR3DV2-39 sector 10, (a2)+(b): Blender launcher (standard Python; 1 Blender, BelowNormal, FR3DV2-36 PID registry).

    python lancer.py --repo <repo> --etape sil --sortie <out>      # needs <out>/cache (enveloppes.py --mode prep)

The prep cache is the one of track (a) (fr3d/blender/enveloppes.py --mode prep, unchanged code; see track (a) lancer.py
--etape prep). sil : sil_large.py (this folder) -> <out>/sil_large.npz. Registry in <out>/lots, no PID alive at the end.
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
    p.add_argument("--etape", required=True, choices=("sil",))
    p.add_argument("--sortie", required=True)
    a = p.parse_args()
    sys.path.insert(0, str(Path(a.repo).resolve()))
    from fr3d.blender import sous_couche_lancer as sl
    sortie = Path(a.sortie).resolve()
    sl.SCRIPT = str(ICI / "sil_large.py")
    lots = [["--cache", str(sortie / "cache"), "--sortie", str(sortie), "--repo", str(Path(a.repo).resolve())]]
    out = sl.executer(lots, a.etape, sortie)
    (sortie / f"registre_{a.etape}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "lots"}, ensure_ascii=False))


if __name__ == "__main__":
    main()

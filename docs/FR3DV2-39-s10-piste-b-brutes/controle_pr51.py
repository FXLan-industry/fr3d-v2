"""Control of the method against PR #51 (FR3DV2-39-bras-l-secteur-10.md sect. 0 and 3): the place before / after the
conforming retreat on the pocket footprint lambda 0.90 -> 2.90, min over phi, per lambda; rays housed at 1.10 cm.

    python controle_pr51.py --grille <out>/grille_s10.npz --repo <repo> --sortie <dir>
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))

import numpy as np  # noqa: E402

import s10_commun as sc  # noqa: E402

# PR #51 sect. 3 (min over phi): before / after impression+dr / after carbone
PR51 = {1.0: (0, 0, 0), 1.25: (0, 0, 0), 1.5: (0, 0, 0), 1.75: (0.15, 0.20, 0.20), 2.0: (0.20, 0.25, 0.25),
        2.25: (0.30, 1.10, 0.45), 2.5: (0.40, 1.10, 0.45), 2.75: (0.65, 1.10, 0.65)}


def main():
    pa = argparse.ArgumentParser()
    pa.add_argument("--grille", required=True)
    pa.add_argument("--repo", required=True)
    pa.add_argument("--sortie", required=True)
    a = pa.parse_args()
    g = sc.Geo(a.repo)
    G = sc.Grille(a.grille)
    lams, pl, cause = sc.places(G, g, 0.90, 2.90)
    rows = []
    for i, l_ in enumerate(lams):
        r = {"lambda": float(l_)}
        for k in ("publie", "champ", "analytique"):
            r[k] = float(np.nanmin(pl[k][i]))
        r["r_os_min"] = float(np.nanmin(pl["r_os"][i]))
        if round(float(l_), 2) in PR51:
            r["pr51_avant_apres_imp_dr_apres_carbone"] = PR51[round(float(l_), 2)]
        rows.append(r)
    out = {"par_lambda": rows}
    for k in ("champ", "analytique"):
        for nom, dep in (("impression+dr", 1.10), ("carbone", 0.45)):
            v = np.minimum(pl[k], dep)
            out[f"rayons_loges_{k}_{nom}"] = int(np.sum(v + 1e-9 >= dep))
            ok = [bool(np.nanmin(v[i]) + 1e-9 >= dep) for i in range(len(lams))]
            out[f"premier_lambda_loge_{k}_{nom}"] = float(lams[ok.index(True)]) if True in ok else None
    out["rayons_loges_pr51_impression+dr"] = 843
    out["causes_analytique"] = sorted(set(cause["analytique"].ravel().tolist()))
    out["causes_champ"] = sorted(set(cause["champ"].ravel().tolist()))
    Path(a.sortie, "controle_pr51.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), "utf-8")
    for r in rows[::5]:
        print(r)
    print({k: v for k, v in out.items() if k != "par_lambda"})


if __name__ == "__main__":
    main()

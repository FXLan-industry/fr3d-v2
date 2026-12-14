"""FR3DV2-39 sector 10, (a2)+(b) follow-up: flexion and blade / bone clearance re-verified on the PR #53 pocket (pile
against the cheek), and the height the stack would get in the pocket trimmed to the arm-skin - 0.05 ceiling.
Writes reverif.json (a2_b.json is not rewritten).

    python docs/FR3DV2-39-s10-a2-b-brutes/reverif.py --grille <out>/grille_s10.npz --sortie docs/FR3DV2-39-s10-a2-b-brutes
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[1]
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(RACINE))

import numpy as np  # noqa: E402

import a2_b  # noqa: E402
import piste_a as pa  # noqa: E402
import s10_commun as sc  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--grille", required=True)
    ap.add_argument("--sortie", required=True)
    a = ap.parse_args()
    g = sc.Geo(RACINE)
    G = sc.Grille(a.grille)
    E = pa.Env(g, G)
    ch, TH = sc.flexmax_table(RACINE / "docs/FR3DV2-39-chiffrage-architectures-brutes/chiffrage.json", 10)
    oC = sc.SCEN["carbone"]["o"]
    section = a2_b.mouth_section(g, G, E)
    D = sc.ceil_step(a2_b.stack("carbone"))
    X0 = a2_b.section_points(g, section, D, "contre_la_joue")
    rho_m = float(np.median(g.hinge(X0)[1]))
    Lb = a2_b.blade_len(ch, TH, oC, 145.0)
    tv = a2_b.travel(g, G, E, X0, a2_b.P_B, Lb, rho_m)
    fm_rule = sc.flexmax(ch, TH, a2_b.P_B, a2_b.N, oC)
    fail = tv["premier_echec"]
    rj = json.loads((ICI / "retouche.json").read_text("utf-8"))
    rows = rj["couloir_deux_conditions"]["rayons"]
    res = {"poche_53": {"flexion_max_regle_deg": fm_rule,
                        "flexion_max_deg": min(fm_rule, fail["flexion_deg"] - 1.0) if fail else fm_rule,
                        **{k: v for k, v in tv.items() if k != "tous_les_5deg"}},
           "poche_rognee": {"hauteur_min_cm": min(r["hauteur_deux_conditions_cm"] for r in rows),
                            "pile_carbone_cm": a2_b.stack("carbone"),
                            "loge_la_pile": all(r["deficit_pile_cm"] == 0 for r in rows),
                            "note": "pile n = 4 non logee : pas de lames a faire tourner, flexion non definie"}}
    print(res)
    Path(a.sortie, "reverif.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), "utf-8")


if __name__ == "__main__":
    main()

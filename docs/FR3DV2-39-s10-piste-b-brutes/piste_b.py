"""FR3DV2-39 sector 10, track (b): shorter blades for a smaller pocket — the minimal pocket that keeps flexion >= 135 deg,
the number of blades it takes and what it costs, then whether it fits at sector 10 (forearm side). Nothing is applied.

    python docs/FR3DV2-39-s10-piste-b-brutes/piste_b.py --grille <out>/grille_s10.npz --sortie docs/FR3DV2-39-s10-piste-b-brutes

Reads (read only): docs/FR3DV2-39-chiffrage-architectures-brutes/chiffrage.json (edge-to-edge distances of sector 10,
3 lines x 147 angles), the Blender grid export (grille_s10.py) and fr3d/articulations/b3_coude.py.
Blade rule (hybride.py, unchanged): n blades, pocket of length P on one side: n (d_min + P - o) >= d_max + o and
d_min + P > o on every line over the flexion range; blade length = (d_max + o)/n + o ; stack n.t + (n+1).g ;
o = g / tan 5 deg ; rest overlap per junction s+/(n+1) + o (s+ = 1.658 at sector 10).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
RACINE = ICI.parents[1]
sys.path.insert(0, str(ICI))

import numpy as np  # noqa: E402

import s10_commun as sc  # noqa: E402

S_PLUS_10 = 1.658        # hybride.py, rest overlap at sector 10


def main():
    pa = argparse.ArgumentParser()
    pa.add_argument("--grille", required=True)
    pa.add_argument("--sortie", required=True)
    a = pa.parse_args()
    ch, TH = sc.flexmax_table(RACINE / "docs/FR3DV2-39-chiffrage-architectures-brutes/chiffrage.json", 10)
    ch11, _ = sc.flexmax_table(RACINE / "docs/FR3DV2-39-chiffrage-architectures-brutes/chiffrage.json", 11)
    ch12, _ = sc.flexmax_table(RACINE / "docs/FR3DV2-39-chiffrage-architectures-brutes/chiffrage.json", 12)
    res = {"base": "main 49600eb", "secteur": 10,
           "distances_secteur_10": {"d_min_cm": round(float(ch.min()), 4), "angle_d_min_deg": float(TH[ch.min(0).argmin()]),
                                    "d_max_cm": round(float(ch.max()), 4),
                                    "d_135_pire_ligne_cm": round(float(ch[:, TH == 135.0].max()), 4)},
           "scenarios": {}}
    # ---- 1. descend the pocket at the ring's n = 4 until 135 deg breaks
    for nom, scn in sc.SCEN.items():
        t, g, o = scn["t"], scn["g"], scn["o"]
        r = {"t_cm": t, "g_cm": g, "o_cm": round(o, 4), "descente_n4": [], "par_n": []}
        last_ok = None
        for P in np.round(np.arange(2.0, 0.0, -0.05), 2):
            fm = sc.flexmax(ch, TH, float(P), 4, o)
            r["descente_n4"].append({"P_cm": float(P), "flexion_max_deg": fm})
            if fm is not None and fm >= 135.0:
                last_ok = (float(P), fm)
        exact = sc.P_required(ch, TH, 4, o, 135.0)
        r["n4"] = {"P_critique_135_cm": round(exact, 4), "derniere_valeur_qui_tient_pas_0_05": last_ok[0],
                   "flexion_max_a_cette_valeur_deg": last_ok[1], "marge_longueur_cm": round(last_ok[0] - exact, 4),
                   "premiere_valeur_qui_casse": next(d for d in r["descente_n4"] if (d["flexion_max_deg"] or -9) < 135.0),
                   "P_requis_145_cm": round(sc.P_required(ch, TH, 4, o, 145.0), 4)}
        # ---- 2. shorter blades = more blades: per n, minimal pocket for 135 deg and what it costs
        for n in range(2, 13):
            P135 = sc.P_required(ch, TH, n, o, 135.0)
            P135_g = float(np.ceil(round(P135 / 0.05, 6)) * 0.05)
            fm = sc.flexmax(ch, TH, P135_g, n, o)
            pile = n * t + (n + 1) * g
            sub = ch[:, : int(np.where(TH == 135.0)[0][0]) + 1]
            r["par_n"].append({
                "n": n, "P_min_135_cm": round(P135, 4), "P_pas_0_05_cm": round(P135_g, 2), "flexion_max_deg": fm,
                "P_min_145_cm": round(sc.P_required(ch, TH, n, o, 145.0), 4),
                "longueur_lame_cm": round(float((sub.max(1) + o).max() / n + o), 4),
                "pile_cm": round(pile, 4), "pile_plus_dr_cm": round(pile + sc.DR10, 4),
                "recouvrement_repos_par_jonction_cm": round(S_PLUS_10 / (n + 1) + o, 4),
                "jonctions_glissantes": n + 1, "faces_en_frottement": 2 * n,
                "P_min_135_secteur_11_cm": round(sc.P_required(ch11, TH, n, o, 135.0), 4),
                "P_min_135_secteur_12_cm": round(sc.P_required(ch12, TH, n, o, 135.0), 4)})
        res["scenarios"][nom] = r
    # ---- 3. does the pocket fit at sector 10, forearm side (mouth = shell edge lambda+ = 0.90)?
    g_ = sc.Geo(RACINE)
    G = sc.Grille(a.grille)
    lams, pl, cause = sc.places(G, g_, 0.0, 5.0)
    keep = lams >= sc.LAM_EDGE - 1e-9
    tab = []
    for i in np.nonzero(keep)[0]:
        tab.append({"lambda": float(lams[i]), "r_os_min_max": [float(np.nanmin(pl["r_os"][i])), float(np.nanmax(pl["r_os"][i]))],
                    "dispo_min_sur_phi_cm": {k: float(np.nanmin(pl[k][i])) for k in ("analytique", "champ", "publie")},
                    "causes": sorted(set(cause["analytique"][i].tolist()))})
    res["place_secteur_10_avant_bras"] = tab
    fit = {}
    for nom in sc.SCEN:
        rows = []
        for e in res["scenarios"][nom]["par_n"]:
            P = e["P_pas_0_05_cm"]
            win = [x for x in tab if sc.LAM_EDGE - 1e-9 <= x["lambda"] <= sc.LAM_EDGE + P + 1e-9]
            for dr in (False, True):
                need = e["pile_plus_dr_cm"] if dr else e["pile_cm"]
                dispo = min(x["dispo_min_sur_phi_cm"]["analytique"] for x in win)
                dispo_ch = min(x["dispo_min_sur_phi_cm"]["champ"] for x in win)
                bad = [x["lambda"] for x in win if x["dispo_min_sur_phi_cm"]["analytique"] + 1e-9 < need]
                rows.append({"n": e["n"], "P_cm": P, "avec_dr": dr, "profondeur_requise_cm": need,
                             "dispo_min_analytique_cm": dispo, "dispo_min_champ_cm": dispo_ch,
                             "deficit_cm": round(max(0.0, need - dispo), 3),
                             "longueur_bloquee_cm": round(len(bad) * 0.05, 2),
                             "lambda_bloques": [min(bad), max(bad)] if bad else None,
                             "loge": not bad})
        fit[nom] = rows
    res["logement"] = fit
    # what an (unloged) pocket of zero length gives: hybride sect. 2.1 (no pocket: o > d_min at sector 10)
    res["sans_poche"] = {nom: {"o_cm": round(s["o"], 4), "d_min_cm": round(float(ch.min()), 4),
                               "couvert": bool(ch.min() > s["o"])} for nom, s in sc.SCEN.items()}
    res["grille"] = {"fichier": Path(a.grille).name, "sha256": hashlib.sha256(Path(a.grille).read_bytes()).hexdigest()}
    Path(a.sortie, "piste_b.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), "utf-8")
    for nom in sc.SCEN:
        print(nom, res["scenarios"][nom]["n4"])
        for row in fit[nom]:
            if not row["avec_dr"]:
                print("  ", row)
    for x in tab[:30:2]:
        print(x)


if __name__ == "__main__":
    main()

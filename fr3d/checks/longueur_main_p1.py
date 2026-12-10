"""FR3DV2-29, passe 2 (docs/FR3DV2-29-longueurs-phalanges.md § 9) — relevés de chaque étape : pince aux trois
longueurs (le solveur du build), dégagements relus dans la scène des mains rejouée, déficit résiduel par doigt.
Python pur. Écrit dans `fr3d/articulations/longueur_main_p1.json` (une clé par état, les autres clés gardées).

    python -m fr3d.checks.longueur_main_p1 --etat <nom> --scene <mesures_b5.json rejouée> [--processus 3]
    python -m fr3d.checks.longueur_main_p1 --residuels <nom>
"""
from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import longueurs_phalanges as LP
from fr3d.checks import main as cm
from fr3d.checks.mesure_crisco_marge import LONGUEURS, mesurer

RACINE = Path(__file__).resolve().parents[2]
ARTEFACT = RACINE / "fr3d/articulations/longueur_main_p1.json"
SEUIL_CM = LP.SEUIL_CM                     # § 9.5 : un doigt au-delà de 0,10 cm se corrige
MARGE_EXIGEE_DEG = 4.99                     # § 9.3 : critère de la pince, inchangé
COTES = ("L", "R")


def lire() -> dict:
    return json.loads(ARTEFACT.read_text(encoding="utf-8")) if ARTEFACT.is_file() else {}


def ecrire(art: dict) -> None:
    ARTEFACT.write_text(json.dumps(art, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


# ------------------------------------------------------------------------------------------------ pince
def _pince(k):
    s = mesurer(B5.avec_longueur(B5.PARAMS.longueur_main * k), "index", False)
    return k, {c: s.get(c) for c in ("ok", "exacte", "residu_cm", "face_a_face_deg", "distance_bouts_cm",
                                     "cmc_flexion_deg", "cmc_abduction_deg", "marges_cmc_deg", "marge_min_cmc_deg")}


def pince(processus: int = 3) -> dict:
    """La pince pouce–index aux trois longueurs (× 0,9 / 1,0 / 1,1 de `longueur_main`), le solveur du build, et son
    verdict contre les critères inchangés (face à face < 90°, marge ≥ 4,99°)."""
    with Pool(processus) as pool:
        r = dict(pool.map(_pince, LONGUEURS))
    out = {f"x{k}": r[k] for k in LONGUEURS}
    out["tenue"] = all(r[k]["exacte"] and r[k]["face_a_face_deg"] < cm.FACE_A_FACE_MAX_DEG
                       and r[k]["marge_min_cmc_deg"] >= MARGE_EXIGEE_DEG for k in LONGUEURS)
    return out


# ------------------------------------------------------------------------------------------------ scène
def releve_scene(art: dict) -> dict:
    """Ce que la scène des mains rejouée donne : dégagement à la cuisse de chaque doigt à sa butée de flexion MCP
    (`par_cible.corps`), la plus petite distance au corps sur toutes les butées, contacts des poses, erreurs."""
    deg = art["degagement"]["B5_main"]
    but = art["butees"]["B5_main"]
    out = {"doigts_butee_mcp_flexion": {}, "corps_min_toutes_butees": {}, "contacts_poses": {},
           "contacts_repos": art["repos"]["contacts_main_corps"], "erreurs_scene": art.get("erreurs", []),
           "jeu_main_cuisse_repos_cm": {c: art["repos"]["jeu_main_cuisse"][c]["apres_b5"]["cuisse_cm"] for c in COTES}}
    for c in COTES:
        out["doigts_butee_mcp_flexion"][c] = {}
        for d in ("pouce",) + B5.DOIGTS:
            j = "pouce_mcp" if d == "pouce" else f"{d}_mcp"
            r = but[c][f"{j}_flexion"]
            out["doigts_butee_mcp_flexion"][c][d] = {
                "butee_deg": r["butee_deg"], "pose": r["pose"], "cuisse_cm": r["par_cible"]["corps"]["cm"],
                "paire": r["par_cible"]["corps"]["paire"], "main_cm": r["par_cible"]["main"]["cm"]}
        k, e = min(((k, e) for k, e in but[c].items()), key=lambda x: (x[1]["par_cible"]["corps"]["cm"] or 0.0))
        out["corps_min_toutes_butees"][c] = {"butee": k, "cm": e["par_cible"]["corps"]["cm"],
                                             "paire": e["par_cible"]["corps"]["paire"]}
    out["degagement_min"] = {c: min(((k, v["cm"]) for k, v in deg[c].items()), key=lambda x: (x[1] or 0.0))
                             for c in COTES}
    for nom, x in art["poses"].items():
        out["contacts_poses"][nom] = {nb: r["contacts_main_corps"] for nb, r in x["bras"].items()}
    return out


# ------------------------------------------------------------------------------------------------ résiduels
def residuels(peau: dict, p: B5.Parametres = B5.PARAMS) -> dict:
    """§ 9.4 : déficit résiduel par doigt Δ(f) = D_s(f) − P_B5(f), D_s lue sur la peau (mesure du § 9.2), P_B5 sur les
    pièces montées de `p` ; et, pour chaque doigt long, la longueur totale de doigt que la peau demande (§ 9.5)."""
    L = LP.longueurs("L", None, p)
    P = LP.portee(L)
    out = {}
    for f in LP.DOIGTS5:
        e = {"portee_B5_cm": round(P[f], 4), "rayon_paume_cm": round(L[f]["rayon_paume"], 4),
             "phalanges_cm": {ph: round(L[f][ph], 4) for ph in LP.PIECES_DOIGT[f]}}
        for cote in ("G", "D"):
            e[f"corde_peau_{cote}_cm"] = peau[cote][f]
            e[f"delta_{cote}_cm"] = round(peau[cote][f] - P[f], 4)
        if f != "pouce":
            somme = sum(L[f][ph] for ph in LP.PIECES_DOIGT[f])
            S = peau["G"][f] - L[f]["rayon_paume"]
            e["somme_phalanges_cm"] = round(somme, 4)
            e["longueur_doigt_peau_cm"] = round(S, 4)
            e["facteur_doigt_entier"] = round(S / somme, 6)
        e["au_dela_du_seuil"] = e["delta_G_cm"] > SEUIL_CM
        out[f] = e
    return out


def points_relus() -> dict:
    """§ 9.1 : points de peau de B5 hors du corps et p95 de la passe 1 (`1db6678`), RELUS (les points de peau de la passe
    2 de FR3DV2-26 ne sont plus sur disque : pas de rejeu, § 9.7)."""
    lp = json.loads((RACINE / "fr3d/articulations/longueurs_phalanges.json").read_text(encoding="utf-8"))
    rc = json.loads((RACINE / "fr3d/articulations/recalage_main_b5_arc_27_18.json").read_text(encoding="utf-8"))
    e = lp["etats"]
    garde = ("hors", "somme_profondeur_cm", "p95_cm")
    return {"source": "fr3d/articulations/longueurs_phalanges.json (passe 1) et recalage_main_b5_arc_27_18.json",
            "n_points": e["S1_placement"]["tous"]["n"],
            "S0_pose_de_reference_construction": {f: {k: e["S0_pose_de_reference_construction"][f][k] for k in garde}
                                                  for f in LP.DOIGTS5 + ("tous",)},
            "S0_pose_de_reference_repos_courant": {f: {k: e["S0_pose_de_reference_repos_courant"][f][k] for k in garde}
                                                   for f in LP.DOIGTS5 + ("tous",)},
            "S1_placement_recalage": {f: {k: e["S1_placement"][f][k] for k in garde} for f in LP.DOIGTS5 + ("tous",)},
            "recalage_apres_angles_tous": rc["distances_cm"]["apres_angles"]["tous"]}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv
    art = lire()
    t0 = time.time()
    if "--points-relus" in a:
        art["points_hors_du_corps_relus"] = points_relus()
        print(json.dumps(art["points_hors_du_corps_relus"], ensure_ascii=False))
    if "--sans-facteurs" in a:
        # relevé de l'état « P1 seule » (avant la correction du doigt entier) : la pince ne lit que l'index et le pouce,
        # inchangés par le facteur de l'auriculaire ; seul le contrôle « scène à jour » a besoin des paramètres d'alors
        from dataclasses import replace
        B5.PARAMS = replace(B5.PARAMS, facteurs_doigts=())
    if "--etat" in a:
        nom = a[a.index("--etat") + 1]
        scene = json.loads(Path(a[a.index("--scene") + 1]).read_text(encoding="utf-8"))
        n = int(a[a.index("--processus") + 1]) if "--processus" in a else 3
        e = {"longueur_main_cm": B5.PARAMS.longueur_main, "facteurs_doigts": dict(getattr(B5.PARAMS, "facteurs_doigts", ())),
             "pince": pince(n), "scene": releve_scene(scene)}
        attendu = cm.parametres_scene()
        if not attendu["B5"].get("facteurs_doigts") and "facteurs_doigts" not in scene.get("parametres", {}).get("B5", {}):
            attendu["B5"].pop("facteurs_doigts", None)   # scène jouée avant le champ (état « P1 seule », commit 5604f36)
        if scene.get("parametres") != attendu:
            e["scene_perimee"] = "la scène relue n'a pas les paramètres de B5 du code : relancer scene_mains.py"
        art.setdefault("etats", {})[nom] = e
        print(json.dumps(e, ensure_ascii=False, indent=1))
    if "--residuels" in a:
        nom = a[a.index("--residuels") + 1]
        m = art["mesure"]
        peau = {c: {f: m[c]["doigts"][f]["corde_cm"] for f in LP.DOIGTS5} for c in ("G", "D")}
        art.setdefault("residuels", {})[nom] = {"longueur_main_cm": B5.PARAMS.longueur_main,
                                                "facteurs_doigts": dict(getattr(B5.PARAMS, "facteurs_doigts", ())),
                                                "doigts": residuels(peau)}
        print(json.dumps(art["residuels"][nom], ensure_ascii=False, indent=1))
    ecrire(art)
    print(f"écrit {ARTEFACT} ({time.time() - t0:.1f} s)")


if __name__ == "__main__":
    main()

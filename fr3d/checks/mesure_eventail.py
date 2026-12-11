"""FR3DV2-27 § 23 : balayage de l'éventail k et de MC1 au repos (`fr3d.checks.eventail`), PAUME RIGIDE, arche engagée,
pivot mobile engagé (loi du § 20.2 / § 22.1 INCHANGÉE : amplitude = celle du modèle actuel à chaque longueur, figée).

Pour chaque (k, MC1 (écartement, élévation), longueur) et chaque doigt (index = pince, annulaire, auriculaire) : le
solveur du code tel quel (`cm.resoudre_opposition`, marge CMC 5°) — résidu, face à face, bornes actives, angles hors
butées (`cm.controle_pince_dans_butees`, butées inchangées) ; pour l'auriculaire, le RECOUVREMENT de la pose des photos
(`pivot_mobile.recouvrement_auriculaire`, auriculaire replié à sa MCP) ; les interpénétrations en cm, paire par paire
(`eventail.pieces_posees` / `interpenetrations`), rapportées sans correction.

    python -m fr3d.checks.mesure_eventail [--processus N] [--jeu balayage|fin|coins|longueurs] [--k K] [--sortie chemin]
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import arche_flexion as A
from fr3d.checks import eventail as E
from fr3d.checks import main as cm
from fr3d.checks import mesure_arche as MA
from fr3d.checks import pivot_mobile as PM

RACINE = Path(__file__).resolve().parents[2]
SORTIE = RACINE / "fr3d/articulations/mesures_eventail.json"
DOIGTS = ("index", "annulaire", "auriculaire")
ARCHE = "engagee"
MCP_BALAYAGE = (45.0, 50.0, 55.0, 60.0, 65.0, 70.0, 75.0, 80.0, 90.0)


def _p(longueur: float, mc1: tuple) -> B5.Parametres:
    return E.parametres_mc1(mc1[0], mc1[1], B5.avec_longueur(B5.PARAMS.longueur_main * longueur))


def amplitude_figee(longueur: float) -> float:
    """L'amplitude du pivot mobile du MODÈLE ACTUEL (MC1 37,6 / 23,8, sans éventail) à cette longueur : le pivot n'est
    pas retouché (consigne) — la même translation dans les deux modèles."""
    return PM.configurations(B5.avec_longueur(B5.PARAMS.longueur_main * longueur))["pivot_mobile"]


def pose_de(s: dict) -> dict:
    return {"doigts": {s["doigt"]: s["t_index_deg"]},
            "pouce": {"cmc_flexion": s["cmc_flexion_deg"], "cmc_abduction": s["cmc_abduction_deg"],
                      "flexion": s["flexion_pouce_deg"]}}


REPLIE_ENTIER = (B5.CIBLES_FLEXION["mcp"], B5.CIBLES_FLEXION["ipp"], B5.CIBLES_FLEXION["ipd"])   # 90 / 100 / 70


def recouvrements(s: dict, p: B5.Parametres) -> dict:
    """Le recouvrement du § 22.4 (auriculaire replié à sa MCP, `mcp_<a>`) et la VARIANTE « replié en entier »
    (MCP / IPP / IPD à leurs cibles de flexion, `replie_entier`) — la variante est une lecture, pas le critère."""
    out = {f"mcp_{a:g}": PM.recouvrement_auriculaire(pose_de(s), p, a) for a in MCP_BALAYAGE}
    out["replie_entier"] = PM.recouvrement_auriculaire(pose_de(s), p, *REPLIE_ENTIER)
    return out


def cle(k: float, mc1: tuple, longueur: float) -> str:
    return f"k{k:g}_mc1_{mc1[0]:g}_{mc1[1]:g}_x{longueur:g}"


def tache(arg):
    k, mc1, doigt, longueur = arg
    p = _p(longueur, mc1)
    arche = A.configurations()[ARCHE]
    t0 = time.time()
    E.installer(k, amplitude_figee(longueur), arche)
    try:
        s = cm.resoudre_opposition(doigt, "L", p)
        d = MA.diagnostic(s, p)
        r = {c: s[c] for c in ("exacte", "residu_cm", "face_a_face_deg", "t_index_deg", "cmc_flexion_deg",
                               "cmc_abduction_deg", "flexion_pouce_deg")}
        r.update(bornes_actives=d["bornes_actives"], residu_vecteur_uvw_cm=d["residu_vecteur_uvw_cm"],
                 hors_butees=[x for x in cm.controle_pince_dans_butees(s, p) if "non atteinte" not in x])
        if doigt == "auriculaire":   # AVANT pieces_posees (piège du § 22 : l'arche y est réinstallée)
            r["recouvrement_auriculaire"] = recouvrements(s, p)
        r["axes_vs_mc3_deg"] = {x: y["angle_vs_mc3_deg"] for x, y in E.axes_metacarpiens(p).items()}
        paires, n = E.interpenetrations(E.pieces_posees(pose_de(s), arche, p))
        r.update(interpenetrations=paires, paires_controlees=n, duree_s=round(time.time() - t0, 1))
    finally:
        E.desinstaller()
    return (cle(k, mc1, longueur), doigt), r


def jeu(nom: str, k_retenu: float | None) -> list:
    if nom == "balayage":
        return [(k, mc1, d, 1.0) for mc1 in (E.MC1_ACTUEL_DEG, E.MC1_OSSEUX_DEG) for k in E.K_BALAYAGE_DEG
                for d in DOIGTS]
    if nom == "fin":
        return [(float(k), E.MC1_OSSEUX_DEG, d, 1.0) for k in range(0, 16) for d in DOIGTS]
    if nom == "coins":
        a, b = E.MC1_OSSEUX_DEG
        sa, sb = E.MC1_SENSIBILITE_DEG
        coins = [(a + i * sa, b + j * sb) for i in (-1, 1) for j in (-1, 1)] + [(a + i * sa, b) for i in (-1, 1)] + \
                [(a, b + j * sb) for j in (-1, 1)]
        return [(k_retenu, mc1, d, 1.0) for mc1 in coins for d in DOIGTS]
    if nom == "retenu":   # § 24.2 : le k retenu et ses bornes de sensibilité (± écart entre sujets), MC1 osseux, × 1,0
        return [(k, E.MC1_OSSEUX_DEG, d, 1.0) for k in (k_retenu, round(k_retenu - E.K_ECART_SUJETS_DEG, 2),
                                                       round(k_retenu + E.K_ECART_SUJETS_DEG, 2)) for d in DOIGTS]
    if nom == "longueurs":
        return [(k, mc1, d, x) for k, mc1 in ((0.0, E.MC1_ACTUEL_DEG), (k_retenu, E.MC1_OSSEUX_DEG))
                for x in (0.9, 1.1) for d in DOIGTS]
    raise ValueError(nom)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv
    n = int(a[a.index("--processus") + 1]) if "--processus" in a else 8
    nom = a[a.index("--jeu") + 1] if "--jeu" in a else "balayage"
    k_retenu = float(a[a.index("--k") + 1]) if "--k" in a else E.K_RETENU_DEG
    sortie = Path(a[a.index("--sortie") + 1]) if "--sortie" in a else SORTIE
    out = json.loads(sortie.read_text(encoding="utf-8")) if sortie.exists() else {}
    t0 = time.time()
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=RACINE, capture_output=True, text=True).stdout.strip()
    out.update({"ticket": "FR3DV2-27", "section": "docs/FR3DV2-27-arche-palmaire-methode.md § 23",
                "nature": "mesure : B5 n'est pas modifié (éventail, MC1, pivot et arche installés dans le processus)",
                "eventail": {"statut": E.STATUT, "proportions": E.PROPORTIONS,
                             "pivot_uvw_cm": [round(c, 4) for c in PM.uvw(E.pivot())],
                             "k_central_deg": E.K_CENTRAL_DEG, "k_ecart_sujets_deg": E.K_ECART_SUJETS_DEG,
                             "k_bornes_deg": [E.K_BORNE_BASSE_DEG, E.K_BORNE_HAUTE_DEG],
                             "deplacement_mcp_uv_cm": {f"k{k:g}": E.deplacement_mcp(k) for k in E.K_BALAYAGE_DEG}},
                "mc1": {"actuel_deg": E.MC1_ACTUEL_DEG, "osseux_deg": E.MC1_OSSEUX_DEG,
                        "sensibilite_deg": E.MC1_SENSIBILITE_DEG, "sujets_exclus": E.MC1_SUJETS_EXCLUS},
                "pivot_amplitude_figee_cm": {f"x{x:g}": round(amplitude_figee(x), 6) for x in (0.9, 1.0, 1.1)},
                "arche": A.configurations()[ARCHE]})
    out.setdefault("commits", {})[nom] = sha
    T = jeu(nom, k_retenu)
    with Pool(n) as pool:
        for (c, d), r in pool.imap_unordered(tache, T):
            out.setdefault("resultats", {}).setdefault(c, {})[d] = r
            rec = r.get("recouvrement_auriculaire", {}).get("mcp_90", {}).get("recouvrement_cm")
            print(c, d, r["exacte"], r["residu_cm"], r["face_a_face_deg"], "rec", rec,
                  [(x["paire"].replace("FR2_sq_main_", "").replace(".L", ""), x["penetration_cm"])
                   for x in r["interpenetrations"]], r["duree_s"], flush=True)
    out.setdefault("durees_s", {})[nom] = round(time.time() - t0, 1)
    sortie.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"écrit {sortie} ({out['durees_s'][nom]} s)")


if __name__ == "__main__":
    main()

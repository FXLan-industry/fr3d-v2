"""FR3DV2-27 § 18.2 / § 18.3 : les trois oppositions (pince = index, annulaire, auriculaire) et le poing de repos avec
l'arche par FLEXION des CMC 4 et 5 (`fr3d.checks.arche_flexion`), aux quatre arches de `configurations()` (engagée =
source − marge ; source sans marge ; hypothèse basse et haute), aux trois longueurs. MESURE : B5 n'est pas modifié ;
le solveur est celui du code (`cm.resoudre_opposition`, marge CMC 5°), appelé tel quel, l'arche installée.

Pour chaque pose : résidu, face à face, bornes actives du pouce (`mesure_arche.diagnostic`) ; puis les pièces posées
avec l'arche (`arche_flexion.pieces_posees` : barre, femelles de MCP et bande de paume du rayon emportées) et TOUTES
leurs interpénétrations (`arche_flexion.interpenetrations`, nombre de paires contrôlées compris).

    python -m fr3d.checks.mesure_arche_flexion [--processus N]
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
from fr3d.checks import main as cm
from fr3d.checks import mesure_arche as MA

RACINE = Path(__file__).resolve().parents[2]
SORTIE = RACINE / "fr3d/articulations/mesures_arche_flexion.json"
LONGUEURS = (0.9, 1.0, 1.1)
DOIGTS = ("index", "annulaire", "auriculaire")


def _p(k: float) -> B5.Parametres:
    return B5.avec_longueur(B5.PARAMS.longueur_main * k)


def pose_de(s: dict) -> dict:
    return {"doigts": {s["doigt"]: s["t_index_deg"]},
            "pouce": {"cmc_flexion": s["cmc_flexion_deg"], "cmc_abduction": s["cmc_abduction_deg"],
                      "flexion": s["flexion_pouce_deg"]}}


def tache_opposition(arg):
    conf, doigt, k = arg
    arche = {} if conf == "sans_arche" else A.configurations()[conf]
    p = _p(k)
    t0 = time.time()
    A.installer(arche)
    try:
        s = cm.resoudre_opposition(doigt, "L", p)
        d = MA.diagnostic(s, p)
    finally:
        A.installer(None)
    posees = A.pieces_posees(pose_de(s), arche, p)
    paires, n = A.interpenetrations(posees)
    r = {c: s[c] for c in ("exacte", "residu_cm", "face_a_face_deg", "t_index_deg", "cmc_flexion_deg",
                           "cmc_abduction_deg", "flexion_pouce_deg")}
    r.update(bornes_actives=d["bornes_actives"], residu_vecteur_uvw_cm=d["residu_vecteur_uvw_cm"],
             interpenetrations=paires, paires_controlees=n, jeux_paume_cm=A.jeux_paume(posees),
             duree_s=round(time.time() - t0, 1))
    return (conf, doigt, f"x{k}"), r


def tache_h2(arg):
    """Sensibilité au vrillage du trapèze (H2 = 0° est une HYPOTHÈSE) : ±30°, arche engagée, × 1,0."""
    from dataclasses import replace
    torsion, doigt = arg
    p = replace(_p(1.0), trapeze_torsion_deg=torsion)
    A.installer(A.configurations()["engagee"])
    try:
        s = cm.resoudre_opposition(doigt, "L", p)
    finally:
        A.installer(None)
    return (f"{torsion:+g}", doigt), {c: s[c] for c in ("exacte", "residu_cm", "face_a_face_deg", "cmc_flexion_deg",
                                                         "cmc_abduction_deg")}


def tache_poing(arg):
    """Le poing de repos, aux trois longueurs. `sans_arche` : `cm.poing` (chaque doigt seul, les autres au repos).
    Avec une arche : (a) la pose de `cm.poing` posée avec l'arche (ce que donnait la main sans arche, telle quelle) ;
    (b) `arche_flexion.poing` (les doigts se ferment dans l'ordre, l'arche engagée). Interpénétrations et jeux."""
    conf, k = arg
    p = _p(k)
    t0 = time.time()
    base = cm.pose_poing(cm.poing("L", p))
    arche = None if conf == "sans_arche" else A.configurations()[conf]
    x = A.pieces_posees(base, arche, p)
    paires, n = A.interpenetrations(x)
    r = {"pose_cm_poing": base, "interpenetrations": paires, "paires_controlees": n}
    if arche is None:
        r["jeux_paume_cm"] = A.jeux_paume(x)
    else:
        pa = A.poing(arche, p)
        y = A.pieces_posees(pa["pose"], arche, p)
        q, m = A.interpenetrations(y)
        r["poing_arche"] = {**pa, "interpenetrations": q, "paires_controlees": m, "jeux_paume_cm": A.jeux_paume(y)}
    r["duree_s"] = round(time.time() - t0, 1)
    return (conf, f"x{k}"), r


def tache_repos(arg):
    """La main au repos (pose vide), l'arche posée : interpénétrations et jeux."""
    conf, k = arg
    p = _p(k)
    arche = None if conf == "sans_arche" else A.configurations()[conf]
    x = A.pieces_posees(None, arche, p)
    paires, n = A.interpenetrations(x)
    return (conf, f"x{k}"), {"interpenetrations": paires, "paires_controlees": n, "jeux_paume_cm": A.jeux_paume(x)}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    n = int(sys.argv[sys.argv.index("--processus") + 1]) if "--processus" in sys.argv else 8
    t0 = time.time()
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=RACINE, capture_output=True, text=True).stdout.strip()
    confs = A.configurations()
    out = {"ticket": "FR3DV2-27", "section": "docs/FR3DV2-27-arche-palmaire-methode.md § 18.2",
           "commande": "python -m fr3d.checks.mesure_arche_flexion --processus N", "b5_au_commit": sha,
           "nature": "mesure : B5 n'est pas modifié (l'arche est installée dans le processus)",
           "arche": {"source": A.SOURCE, "butees_source_deg": A.BUTEES_SOURCE_DEG,
                     "hypothese_flexion_deg": {d: list(x) for d, x in A.HYPOTHESE_FLEXION_DEG.items()},
                     "marge_deg": cm.MARGE_BUTEES_ARCHE_DEG, "configurations": confs,
                     "controle_signes_cm": A.controle_signes()},
           "parametres": {"butees_cmc_deg": dict(B5.PARAMS.butees_cmc), "marge_cmc_deg": cm.MARGE_BUTEES_CMC_DEG,
                          "face_a_face_max_deg": cm.FACE_A_FACE_MAX_DEG, "longueurs": list(LONGUEURS),
                          "trapeze_torsion_deg": B5.PARAMS.trapeze_torsion_deg},
           "oppositions": {}, "poing_de_repos": {}}
    T1 = [(c, d, k) for c in ("sans_arche", *confs) for d in DOIGTS for k in LONGUEURS]
    T2 = [(c, k) for c in ("sans_arche", *confs) for k in LONGUEURS]
    with Pool(n) as pool:
        for (c, d, k), r in pool.imap_unordered(tache_opposition, T1):
            out["oppositions"].setdefault(c, {}).setdefault(d, {})[k] = r
            print(c, d, k, r["exacte"], r["residu_cm"], r["face_a_face_deg"], r["bornes_actives"],
                  len(r["interpenetrations"]), flush=True)
        for (c, k), r in pool.imap_unordered(tache_poing, T2):
            out["poing_de_repos"].setdefault(c, {})[k] = r
            print("poing", c, k, r["interpenetrations"], (r.get("poing_arche") or {}).get("interpenetrations"),
                  flush=True)
        for (t, d), r in pool.imap_unordered(tache_h2, [(t, d) for t in (-30.0, 30.0) for d in DOIGTS]):
            out.setdefault("sensibilite_h2_engagee_x1.0", {}).setdefault(t, {})[d] = r
            print("h2", t, d, r["residu_cm"], flush=True)
        for (c, k), r in pool.imap_unordered(tache_repos, T2):
            out.setdefault("repos", {}).setdefault(c, {})[k] = r
            print("repos", c, k, r["interpenetrations"], flush=True)
    out["duree_s"] = round(time.time() - t0, 1)
    SORTIE.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"écrit {SORTIE} ({out['duree_s']} s)")


if __name__ == "__main__":
    main()

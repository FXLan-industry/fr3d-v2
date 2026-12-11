"""FR3DV2-27 § 13.2 : les butées de la CMC du pouce ramenées à Cooney 1981 — ce que ça coûte, MESURÉ, avant / après.

    python -m fr3d.checks.mesure_butees_source [--processus N]

Les poses : la pince (index) et les deux oppositions (annulaire, auriculaire), sans arche, aux trois longueurs ; le
solveur du code tel quel (`cm.resoudre_pince` / `cm.resoudre_opposition`, marge CMC 5°). Pour chaque pose : résidu,
face à face, angles de CMC, pronation couplée ψ (loi du code), bornes de recherche actives, marges aux quatre butées
anatomiques de la CMC, marge à la borne de pronation, et le contrôle `cm.controle_pince_dans_butees` (pose rendue
contre `cm.domaines`).

Les jeux de butées comparés (le reste de B5 tel quel) :
- `avant` : butées du § 12 (flexion ±26,5°, abduction 27°, adduction 18°, pronation ±27°) ;
- `apres` : B5.PARAMS (après § 13.2).
La pronation n'est pas une inconnue du solveur : ses bornes ne changent pas la pose rendue, seulement son contrôle.
Écrit `fr3d/articulations/mesures_butees_source.json`.
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from dataclasses import replace
from multiprocessing import Pool
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import main as cm

RACINE = Path(__file__).resolve().parents[2]
SORTIE = RACINE / "fr3d/articulations/mesures_butees_source.json"
LONGUEURS = (0.9, 1.0, 1.1)
DOIGTS = ("index",) + tuple(cm.DOIGTS_OPPOSITION)
TOL = 1e-3

AVANT = {"butees_cmc": (("flexion", 26.5), ("extension", 26.5), ("abduction", 27.0), ("adduction", 18.0)),
         "butee_pronation_deg": 27.0}


def jeu(nom: str) -> B5.Parametres:
    return replace(B5.PARAMS, **AVANT) if nom == "avant" else B5.PARAMS


def tache(arg):
    nom, doigt, k = arg
    p = jeu(nom)
    p = B5.avec_longueur(p.longueur_main * k, p)
    t0 = time.time()
    s = cm.resoudre_pince("L", p) if doigt == "index" else cm.resoudre_opposition(doigt, "L", p)
    x = (s["t_index_deg"], s["cmc_flexion_deg"], s["cmc_abduction_deg"], s["flexion_pouce_deg"])
    actives = []
    for n_, xi, (lo, hi) in zip(("t_doigt", "cmc_flexion", "cmc_abduction", "flexion_pouce"), x,
                                cm.bornes_pince(p, cm.MARGE_BUTEES_CMC_DEG)):
        if xi >= hi - TOL:
            actives.append(f"{n_} haute {hi:g}")
        elif xi <= lo + TOL:
            actives.append(f"{n_} basse {lo:g}")
    psi = B5.pronation_cmc(x[1], x[2], p)
    return (nom, doigt, f"x{k}"), {
        "exacte": s["exacte"], "ok": s["ok"], "residu_cm": s["residu_cm"], "face_a_face_deg": s["face_a_face_deg"],
        "cmc_flexion_deg": x[1], "cmc_abduction_deg": x[2], "flexion_pouce_deg": x[3], "t_doigt_deg": x[0],
        "pronation_deg": round(psi, 4), "borne_pronation_deg": p.butee_pronation_deg,
        "marge_pronation_deg": round(p.butee_pronation_deg - abs(psi), 4),
        "bornes_recherche_actives": actives, "marges_cmc_deg": cm.marges_cmc(s, p),
        "controle_dans_butees": [e for e in cm.controle_pince_dans_butees(s, p) if not e.startswith("pince non")],
        "duree_s": round(time.time() - t0, 1)}


def main():
    raise SystemExit("HISTORIQUE (FR3DV2-27 § 16.3) : mesure de la loi de couplage ψ = kf·φ + ka·α, retirée de B5 "
                     "au 0717394 (axes de Crisco 2015) ; rejouer sur le code de 6a06645 "
                     "(git worktree add <dossier> 6a06645)")
    sys.stdout.reconfigure(encoding="utf-8")
    n = int(sys.argv[sys.argv.index("--processus") + 1]) if "--processus" in sys.argv else 8
    t0 = time.time()
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=RACINE, capture_output=True, text=True).stdout.strip()
    out = {"ticket": "FR3DV2-27", "section": "docs/FR3DV2-27-arche-palmaire-methode.md § 13.2",
           "commande": "python -m fr3d.checks.mesure_butees_source --processus N", "b5_au_commit": sha,
           "jeux": {nom: {"butees_cmc_deg": dict(jeu(nom).butees_cmc),
                          "borne_pronation_deg": jeu(nom).butee_pronation_deg,
                          "pronation_max_de_la_loi_deg": round(B5.pronation_max(jeu(nom)), 4)}
                    for nom in ("avant", "apres")},
           "marge_cmc_deg": cm.MARGE_BUTEES_CMC_DEG, "resultats": {}}
    T = [(nom, d, k) for nom in ("avant", "apres") for d in DOIGTS for k in LONGUEURS]
    with Pool(n) as pool:
        for (nom, d, k), s in pool.imap_unordered(tache, T):
            out["resultats"].setdefault(nom, {}).setdefault(d, {})[k] = s
            print(nom, d, k, s["residu_cm"], s["face_a_face_deg"], s["cmc_flexion_deg"], s["cmc_abduction_deg"],
                  s["pronation_deg"], s["bornes_recherche_actives"], s["controle_dans_butees"], flush=True)
    out["duree_s"] = round(time.time() - t0, 1)
    SORTIE.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"écrit {SORTIE} ({out['duree_s']} s)")


if __name__ == "__main__":
    main()

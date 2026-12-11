"""FR3DV2-26 § 10.12 / § 11.9 : partage de l'arc d'abduction 27° palmaire / 18° en adduction (règle du § 10.10
recalculée avec le signe de Crisco), solveur à 5° de marge (`MARGE_BUTEES_CMC_DEG`). Mesure, aux trois longueurs, la
pince retenue et sa trajectoire d'opposition (verrou du signe), le signe contraire sur sa propre trajectoire (rouge
attendu), les oppositions annulaire / auriculaire (échec attendu, FR3DV2-27) et les deux tests rouges. Lecture : le
solveur sans marge. Écrit `fr3d/articulations/mesures_arc_27_18.json`. Les fonctions de mesure sont celles de
`mesure_crisco_marge` (§ 11.8), inchangées.

    python -m fr3d.checks.mesure_arc_27_18 [--processus N]
"""
from __future__ import annotations

import json
import sys
import time
from dataclasses import replace
from multiprocessing import Pool
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import main as cm
from fr3d.checks.mesure_crisco_marge import LONGUEURS, _longueur, _tache, mesurer, ranger

RACINE = Path(__file__).resolve().parents[2]
SORTIE = RACINE / "fr3d/articulations/mesures_arc_27_18.json"


def taches(P: B5.Parametres = B5.PARAMS) -> list:
    T = []
    contraire = replace(P, pronation_par_flexion=-P.pronation_par_flexion)
    for k in LONGUEURS:
        x = f"x{k}"
        T.append((("pince", x), mesurer, (_longueur(P, k), "index", True)))
        T.append((("rouge_signe_contraire", x), mesurer, (_longueur(contraire, k), "index", True)))
        T.append((("lecture_solveur_sans_marge", x), mesurer, (_longueur(P, k), "index", False, 0.0)))
        for d in cm.DOIGTS_OPPOSITION:
            T.append((("oppositions", d, x), mesurer, (_longueur(P, k), d)))
    T.append((("test_rouge_pouce_sans_flexion",), mesurer,
              (replace(P, butee_pouce=(("pouce_mcp", 2.0), ("pouce_ip", 2.0))), "index")))
    T.append((("test_rouge_pince_par_le_cote_sans_pronation",), mesurer,
              (replace(P, pronation_par_flexion=0.0, pronation_par_abduction=0.0, pouce_orientation_axiale_deg=0.0),
               "index")))
    return T


def main():
    raise SystemExit("HISTORIQUE (FR3DV2-27 § 16.3) : mesure de la loi de couplage ψ = kf·φ + ka·α, retirée de B5 "
                     "au 0717394 (axes de Crisco 2015) ; rejouer sur le code de 6a06645 "
                     "(git worktree add <dossier> 6a06645)")
    sys.stdout.reconfigure(encoding="utf-8")
    n = int(sys.argv[sys.argv.index("--processus") + 1]) if "--processus" in sys.argv else 8
    P = B5.PARAMS
    t0 = time.time()
    out = {"ticket": "FR3DV2-26", "section": "docs/FR3DV2-26-main-doigts.md § 10.12 (méthode), § 11.9 (chiffres)",
           "commande": "python -m fr3d.checks.mesure_arc_27_18 --processus N",
           "parametres": {"kf": P.pronation_par_flexion, "ka": P.pronation_par_abduction,
                          "orientation_axiale_deg": P.pouce_orientation_axiale_deg,
                          "butees_cmc_deg": dict(P.butees_cmc), "borne_pronation_deg": P.butee_pronation_deg,
                          "marge_butees_cmc_deg": cm.MARGE_BUTEES_CMC_DEG, "face_a_face_max_deg": cm.FACE_A_FACE_MAX_DEG,
                          "ecart_bouts_cm": cm.ECART_PINCE_CM, "pas_trajectoire": cm.PAS_TRAJECTOIRE}}
    with Pool(n) as pool:
        for cle, s in pool.imap_unordered(_tache, taches(P)):
            ranger(out, cle, s)
            print(" / ".join(cle), json.dumps({k: s[k] for k in ("ok", "exacte", "residu_cm", "face_a_face_deg",
                                                                  "distance_bouts_cm", "cmc_flexion_deg",
                                                                  "cmc_abduction_deg", "marge_min_cmc_deg")},
                                               ensure_ascii=False), flush=True)
    out["duree_s"] = round(time.time() - t0, 1)
    SORTIE.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"écrit {SORTIE} ({out['duree_s']} s)")


if __name__ == "__main__":
    main()

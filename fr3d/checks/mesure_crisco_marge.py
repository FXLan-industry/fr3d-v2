"""FR3DV2-26 § 10.11 / § 11.8 : signe de Crisco, pince cherchée dans le domaine des butées de CMC réduit de 5°
(`MARGE_BUTEES_CMC_DEG`), marge lue sur la pince retenue ; trajectoire d'opposition (verrou du signe) ; tests rouges ;
oppositions (échec attendu, FR3DV2-27). Lectures (rien ne change dans B5) : le signe inversé dans le même domaine (les
89,04 / 86,72 / 84,59° du § 11.7) et la butée d'abduction qu'il faudrait avec Crisco (grille 25 à 30°). Écrit
`fr3d/articulations/mesures_crisco_marge.json`.

    python -m fr3d.checks.mesure_crisco_marge [--processus N]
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

RACINE = Path(__file__).resolve().parents[2]
SORTIE = RACINE / "fr3d/articulations/mesures_crisco_marge.json"
LONGUEURS = (0.9, 1.0, 1.1)
GRILLE_ABDUCTION_DEG = (25.0, 26.0, 27.0, 28.0, 29.0, 30.0)   # lecture : butée d'abduction seule changée


def _longueur(p, k):
    return B5.avec_longueur(p.longueur_main * k, p)


def mesurer(p: B5.Parametres, doigt: str = "index", trajectoire: bool = False, marge: float | None = None) -> dict:
    t0 = time.time()
    kw = {} if marge is None else {"marge_cmc_deg": marge}
    s = cm.resoudre_opposition(doigt, "L", p, **kw) if doigt != "index" else cm.resoudre_pince("L", p, **kw)
    s["duree_s"] = round(time.time() - t0, 1)
    # FR3DV2-27 § 16.3 : plus de loi ; la rotation axiale conjointe des axes de Crisco (repère du trapèze)
    s["rotation_axiale_deg"] = round(B5.rotation_axiale_cmc(s["cmc_flexion_deg"], s["cmc_abduction_deg"], p), 3)
    s["marges_cmc_deg"] = cm.marges_cmc(s, p)
    s["marge_min_cmc_deg"] = min(s["marges_cmc_deg"].values())
    s["controle"] = cm.controle_opposition(s, p)
    if trajectoire:
        tr = cm.trajectoire_opposition(s, p)
        s["trajectoire"] = [{k: round(v, 4) for k, v in x.items()} for x in tr]
        s["controle_trajectoire"] = cm.controle_trajectoire_opposition(tr)
    return s


def _tache(t):
    cle, fn, args = t
    return cle, fn(*args)


def taches(P: B5.Parametres = B5.PARAMS) -> list:
    T = []
    inverse = replace(P, pronation_par_flexion=-0.5)
    for k in LONGUEURS:
        x = f"x{k}"
        T.append((("pince", x), mesurer, (_longueur(P, k), "index", True)))
        T.append((("lecture_signe_inverse_domaine_reduit", x), mesurer, (_longueur(inverse, k), "index", True)))
        T.append((("lecture_solveur_sans_marge", x), mesurer, (_longueur(P, k), "index", False, 0.0)))
        for d in cm.DOIGTS_OPPOSITION:
            T.append((("oppositions", d, x), mesurer, (_longueur(P, k), d)))
        for a in GRILLE_ABDUCTION_DEG:
            pa = replace(P, butees_cmc=tuple((n, a if n == "abduction" else v) for n, v in P.butees_cmc))
            T.append((("lecture_grille_abduction", str(a), x), mesurer, (_longueur(pa, k), "index")))
    T.append((("test_rouge_pouce_sans_flexion",), mesurer,
              (replace(P, butee_pouce=(("pouce_mcp", 2.0), ("pouce_ip", 2.0))), "index")))
    T.append((("test_rouge_pince_par_le_cote_sans_pronation",), mesurer,
              (replace(P, pronation_par_flexion=0.0, pronation_par_abduction=0.0, pouce_orientation_axiale_deg=0.0),
               "index")))
    return T


def ranger(out: dict, cle: tuple, val):
    d = out
    for c in cle[:-1]:
        d = d.setdefault(c, {})
    d[cle[-1]] = val


def main():
    raise SystemExit("HISTORIQUE (FR3DV2-27 § 16.3) : mesure de la loi de couplage ψ = kf·φ + ka·α, retirée de B5 "
                     "au 0717394 (axes de Crisco 2015) ; rejouer sur le code de 6a06645 "
                     "(git worktree add <dossier> 6a06645)")
    sys.stdout.reconfigure(encoding="utf-8")
    n = int(sys.argv[sys.argv.index("--processus") + 1]) if "--processus" in sys.argv else 8
    P = B5.PARAMS
    t0 = time.time()
    out = {"ticket": "FR3DV2-26", "section": "docs/FR3DV2-26-main-doigts.md § 10.11 (méthode), § 11.8 (chiffres)",
           "commande": "python -m fr3d.checks.mesure_crisco_marge --processus N",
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

"""FR3DV2-26 § 10.10 / § 11.7 : la loi de couplage sous condition — les OPPOSITIONS pouce -> annulaire et pouce ->
auriculaire (pulpe à pulpe, face à face < 90°, aux trois longueurs, rapportées à part de la pince pouce-index), sans loi
puis avec les deux signes ; le partage de l'arc d'abduction de la CMC (règle du § 10.10) ; la pince pouce-index et ses
critères ; la sensibilité du face à face à l'orientation axiale (±10°) ; le test rouge du pouce sans flexion. Écrit
`fr3d/articulations/mesures_oppositions.json`.

    python -m fr3d.checks.mesure_oppositions [--processus N] [--seulement <clé>]

`--seulement <clé>` (ex. `orientation_axiale_sans_loi`) ne recalcule que ce groupe et le fusionne dans l'artefact.

Les lectures (flexion de CMC élargie, domaine réduit, grille du partage) ne changent rien dans B5 : elles tournent sur
des copies des paramètres (`dataclasses.replace`).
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
from fr3d.checks import mesure_pince_neutre as mpn

RACINE = Path(__file__).resolve().parents[2]
SORTIE = RACINE / "fr3d/articulations/mesures_oppositions.json"
LONGUEURS = (0.9, 1.0, 1.1)
LOIS = {"sans": (0.0, 0.0), "crisco": (0.5, 0.5), "inverse": (-0.5, 0.5)}   # (kf, ka)
FLEXION_CMC_ELARGIE_DEG = 90.0          # lecture seulement : quelle flexion de CMC l'opposition demanderait-elle ?
GRILLE_ABDUCTION_DEG = tuple(float(a) for a in range(16, 27))   # règle du partage (§ 10.10), pas de 1°
ORIENTATION_DELTAS_DEG = (-10.0, -5.0, -2.5, 2.5, 5.0, 10.0)


def avec_loi(p: B5.Parametres, loi: str) -> B5.Parametres:
    kf, ka = LOIS[loi]
    return replace(p, pronation_par_flexion=kf, pronation_par_abduction=ka)


def loi_du_code(p: B5.Parametres = B5.PARAMS) -> str:
    for nom, (kf, ka) in LOIS.items():
        if (p.pronation_par_flexion, p.pronation_par_abduction) == (kf, ka):
            return nom
    return "autre"


def avec_abduction(p: B5.Parametres, abduction: float) -> B5.Parametres:
    """La butée d'abduction seule changée (lecture de la grille du partage) ; les autres butées inchangées."""
    return replace(p, butees_cmc=tuple((k, abduction if k == "abduction" else v) for k, v in p.butees_cmc))


def elargir_flexion(p: B5.Parametres) -> B5.Parametres:
    """LECTURE : butée de flexion de CMC portée à 90° (borne de pronation levée pour ne pas couper la loi) ; B5 inchangé."""
    return replace(p, butee_pronation_deg=90.0,
                   butees_cmc=tuple((k, FLEXION_CMC_ELARGIE_DEG if k == "flexion" else v) for k, v in p.butees_cmc))


def mesurer(p: B5.Parametres, doigt: str = "index", p_butees: B5.Parametres | None = None) -> dict:
    """La pince (doigt = index) ou une opposition, à la manière de `mesure_pince_neutre.pince` : solution, marges à chaque
    butée de CMC (rapportées aux butées de `p_butees`), contrôle complet (`controle_opposition`)."""
    pb = p_butees or p
    t0 = time.time()
    s = cm.resoudre_opposition(doigt, "L", p) if doigt != "index" else cm.resoudre_pince("L", p)
    s["duree_s"] = round(time.time() - t0, 1)
    s["pronation_deg"] = round(B5.pronation_cmc(s["cmc_flexion_deg"], s["cmc_abduction_deg"], p), 3)
    m = mpn.marges(s, pb)
    s["marges_cmc_deg"] = m
    s["marge_min_cmc_deg"] = min(m[k] for k in ("flexion", "extension", "abduction", "adduction"))
    s["controle"] = cm.controle_opposition(s, pb)
    return s


def _tache(t):
    cle, fn, args = t
    return cle, fn(*args)


def _longueur(p, k):
    return B5.avec_longueur(p.longueur_main * k, p)


def taches(P: B5.Parametres = B5.PARAMS) -> list:
    T = []
    for k in LONGUEURS:
        x = f"x{k}"
        # 1. la pince pouce-index, modèle du code
        T.append((("pince", x), mesurer, (_longueur(P, k), "index")))
        # 2. les oppositions, sans loi et avec les deux signes, dans les butées du code
        for loi in LOIS:
            pl = avec_loi(P, loi)
            T.append((("pince_par_loi", loi, x), mesurer, (_longueur(pl, k), "index")))
            for d in cm.DOIGTS_OPPOSITION:
                T.append((("oppositions", loi, d, x), mesurer, (_longueur(pl, k), d)))
                # lecture : flexion de CMC élargie (les butées jugées restent celles du code)
                T.append((("lecture_flexion_cmc_elargie", loi, d, x), mesurer,
                          (_longueur(elargir_flexion(pl), k), d, _longueur(pl, k))))
        # 3. lecture à domaine réduit de 5° (existe-t-il une pince en face qui garde la marge ?)
        T.append((("lecture_domaine_reduit_de_5_deg", x), mesurer,
                  (_longueur(mpn.domaine_reduit(P, mpn.MARGE_EXIGEE_DEG), k), "index", _longueur(P, k))))
        # 4. grille du partage : butée d'abduction seule changée
        for a in GRILLE_ABDUCTION_DEG:
            T.append((("grille_abduction", str(a), x), mesurer, (_longueur(avec_abduction(P, a), k), "index")))
        # 5. sensibilité à l'orientation axiale
        for dlt in ORIENTATION_DELTAS_DEG:
            po = replace(P, pouce_orientation_axiale_deg=P.pouce_orientation_axiale_deg + dlt)
            T.append((("orientation_axiale", f"{dlt:+g}", x), mesurer, (_longueur(po, k), "index")))
            # la même, sans loi de couplage (le modèle que la suppression de la loi aurait donné ; lecture)
            T.append((("orientation_axiale_sans_loi", f"{dlt:+g}", x), mesurer,
                      (_longueur(avec_loi(po, "sans"), k), "index")))
    rouge = replace(P, butee_pouce=(("pouce_mcp", 2.0), ("pouce_ip", 2.0)))
    T.append((("test_rouge_pouce_sans_flexion",), mesurer, (rouge, "index")))
    return T


def ranger(out: dict, cle: tuple, val):
    d = out
    for c in cle[:-1]:
        d = d.setdefault(c, {})
    d[cle[-1]] = val


def resume(s: dict) -> dict:
    return {k: s[k] for k in ("ok", "exacte", "face_a_face_deg", "residu_cm", "distance_bouts_cm", "cmc_flexion_deg",
                              "cmc_abduction_deg", "pronation_deg", "marge_min_cmc_deg")}


def main():
    raise SystemExit("HISTORIQUE (FR3DV2-27 § 16.3) : mesure de la loi de couplage ψ = kf·φ + ka·α, retirée de B5 "
                     "au 0717394 (axes de Crisco 2015) ; rejouer sur le code de 6a06645 "
                     "(git worktree add <dossier> 6a06645)")
    sys.stdout.reconfigure(encoding="utf-8")
    n = int(sys.argv[sys.argv.index("--processus") + 1]) if "--processus" in sys.argv else 8
    P = B5.PARAMS
    t0 = time.time()
    out = {"ticket": "FR3DV2-26", "section": "docs/FR3DV2-26-main-doigts.md § 10.10 (méthode), § 11.7 (chiffres)",
           "commande": "python -m fr3d.checks.mesure_oppositions --processus N",
           "parametres": {"loi_du_code": loi_du_code(P), "kf": P.pronation_par_flexion, "ka": P.pronation_par_abduction,
                          "orientation_axiale_deg": P.pouce_orientation_axiale_deg,
                          "butees_cmc_deg": dict(P.butees_cmc), "borne_pronation_deg": P.butee_pronation_deg,
                          "face_a_face_max_deg": cm.FACE_A_FACE_MAX_DEG, "ecart_bouts_cm": cm.ECART_PINCE_CM,
                          "marge_exigee_deg": mpn.MARGE_EXIGEE_DEG,
                          "flexion_cmc_elargie_lecture_deg": FLEXION_CMC_ELARGIE_DEG}}
    T = taches(P)
    if "--seulement" in sys.argv:
        # ne recalcule que les entrées dont la clé commence par ce nom, et les fusionne dans l'artefact existant
        nom = sys.argv[sys.argv.index("--seulement") + 1]
        T = [t for t in T if t[0][0] == nom]
        anc = json.loads(SORTIE.read_text(encoding="utf-8"))
        anc.pop(nom, None)
        out = {**anc, "duree_s": anc.get("duree_s")}
    with Pool(n) as pool:
        for cle, s in pool.imap_unordered(_tache, T):
            ranger(out, cle, s)
            print(" / ".join(cle), json.dumps(resume(s), ensure_ascii=False), flush=True)
    if "--seulement" in sys.argv:
        out.setdefault("durees_complements_s", {})[nom] = round(time.time() - t0, 1)
    else:
        out["duree_s"] = round(time.time() - t0, 1)
    SORTIE.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"écrit {SORTIE} ({out['duree_s']} s)")


if __name__ == "__main__":
    main()

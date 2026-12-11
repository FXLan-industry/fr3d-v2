"""FR3DV2-26 § 10.9 / § 11.6 : la pince avec les axes de CMC obliques et décalés (Hollister et al. 1992, par Santos &
Valero-Cuevas 2006) et l'orientation axiale estimée par la pulpe ; les DEUX SIGNES de la loi de pronation côte à côte,
aux trois longueurs, marge à chaque butée ; test rouge du pouce sans flexion ; lecture à domaine réduit de 5° ;
sensibilités (±10° sur la torsion et sur l'orientation axiale, ±0,2 cm sur les décalages, signe opposé de la torsion,
axes du § 10.8 pour référence). Écrit `fr3d/articulations/mesures_pince_hollister.json`.

    python -m fr3d.checks.mesure_pince_hollister [--sans-sensibilites]
"""
from __future__ import annotations

import json
import sys
import time
from dataclasses import replace
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import mesure_pince_neutre as mpn
from fr3d.checks import orientation_axiale_cmc as oa

RACINE = Path(__file__).resolve().parents[2]
SORTIE = RACINE / "fr3d/articulations/mesures_pince_hollister.json"
SIGNES = mpn.SIGNES                     # kf : Crisco +0,5, inversé −0,5 ; ka = +0,5
LONGUEURS = (0.9, 1.0, 1.1)


def _cm(p: B5.Parametres, rel: float) -> float:
    return rel * p.longueurs("pouce")[0]


def variantes(P: B5.Parametres) -> dict:
    """Sensibilités (§ 10.9) : chaque variante change UNE valeur. Décalages : ±0,2 cm convertis en fraction de la
    longueur du métacarpien (à × 1,0)."""
    L = P.longueurs("pouce")[0]
    d = 0.2 / L
    return {
        "torsion -90 (orthogonaux)": replace(P, cmc_torsion_deg=P.cmc_torsion_deg + 10.0),
        "torsion -110": replace(P, cmc_torsion_deg=P.cmc_torsion_deg - 10.0),
        "torsion -80 (signe opposé)": replace(P, cmc_torsion_deg=-80.0),
        "normale commune -0,2 cm": replace(P, cmc_decalage_rel=P.cmc_decalage_rel - d),
        "normale commune +0,2 cm": replace(P, cmc_decalage_rel=P.cmc_decalage_rel + d),
        "axe AA -0,2 cm (vers la base)": replace(P, cmc_aa_depuis_base_rel=P.cmc_aa_depuis_base_rel - d),
        "axe AA +0,2 cm (vers le distal)": replace(P, cmc_aa_depuis_base_rel=P.cmc_aa_depuis_base_rel + d),
        "orientation axiale -10": replace(P, pouce_orientation_axiale_deg=P.pouce_orientation_axiale_deg - 10.0),
        "orientation axiale +10": replace(P, pouce_orientation_axiale_deg=P.pouce_orientation_axiale_deg + 10.0),
        "orientation axiale 0 (§ 10.8)": replace(P, pouce_orientation_axiale_deg=0.0),
        "axes du § 10.8 (orthogonaux, concourants), orientation estimée": replace(
            P, cmc_torsion_deg=-90.0, cmc_decalage_rel=0.0, cmc_aa_depuis_base_rel=0.0),
    }


def resume(s: dict) -> dict:
    return {k: s[k] for k in ("ok", "face_a_face_deg", "residu_cm", "distance_bouts_cm", "cmc_flexion_deg",
                              "cmc_abduction_deg", "pronation_deg", "marges_cmc_deg", "marge_min_cmc_deg")}


def geometrie(p: B5.Parametres) -> dict:
    import math
    from fr3d.mesh.maillage import cross, dot, norm, sub
    a = B5.axes_cmc(p)
    c = cross(a["fe"], a["aa"])
    dist = abs(dot(sub(a["P_aa"], a["P_fe"]), c)) / norm(c) if norm(c) > 1e-12 else None
    return {"angle_fe_aa_deg": round(math.degrees(math.acos(dot(a["fe"], a["aa"]))), 3),
            "distance_entre_axes_cm": round(dist, 4) if dist is not None else None,
            "P_aa_depuis_base_cm": round(_cm(p, p.cmc_aa_depuis_base_rel), 4),
            "normale_commune_cm": round(_cm(p, p.cmc_decalage_rel), 4),
            "angle_aa_metacarpien_deg": round(math.degrees(math.acos(abs(dot(a["aa"], a["t_neutre"])))), 3),
            "angle_fe_metacarpien_deg": round(math.degrees(math.acos(abs(dot(a["fe"], a["t_neutre"])))), 3),
            "construction_lue_axes_obliques_deg": [round(x, 3) for x in B5.cmc_de_construction_lue(p)]}


PARTIES = RACINE / "out/mesure_pince_hollister"


def partie(signe: str, quoi: str) -> Path:
    """Un morceau du calcul (pour le lancer en parallèle) : `base` (pince, test rouge, domaine réduit) ou le numéro d'une
    variante de sensibilité ; écrit dans out/mesure_pince_hollister/<signe>__<quoi>.json."""
    P = B5.PARAMS
    p = replace(P, pronation_par_flexion=SIGNES[signe])
    t0 = time.time()
    if quoi == "base":
        rouge = replace(p, butee_pouce=(("pouce_mcp", 2.0), ("pouce_ip", 2.0)))
        r = {"pince": {f"x{k}": mpn.pince(B5.avec_longueur(p.longueur_main * k, p)) for k in LONGUEURS},
             "test_rouge_pouce_sans_flexion": mpn.pince(rouge),
             "lecture_domaine_reduit_de_5_deg": {
                 f"x{k}": mpn.pince(B5.avec_longueur(p.longueur_main * k, mpn.domaine_reduit(p, mpn.MARGE_EXIGEE_DEG)),
                                    B5.avec_longueur(p.longueur_main * k, p)) for k in LONGUEURS}}
    else:
        vn, pv = list(variantes(p).items())[int(quoi)]
        r = {"variante": vn, "resultat": {f"x{k}": resume(mpn.pince(B5.avec_longueur(pv.longueur_main * k, pv)))
                                          for k in LONGUEURS}}
    r["duree_s"] = round(time.time() - t0, 1)
    PARTIES.mkdir(parents=True, exist_ok=True)
    f = PARTIES / f"{signe}__{quoi}.json"
    f.write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return f


def assembler() -> dict:
    """Assemble les morceaux (tous exigés) dans l'artefact."""
    P = B5.PARAMS
    out = {"ticket": "FR3DV2-26", "section": "docs/FR3DV2-26-main-doigts.md § 10.9 (méthode), § 11.6 (chiffres)",
           "commande": "python -m fr3d.checks.mesure_pince_hollister --partie <signe> <base|i> (en parallèle), puis "
                       "--assembler",
           "parametres": {"torsion_deg": P.cmc_torsion_deg, "decalage_rel": P.cmc_decalage_rel,
                          "aa_depuis_base_rel": P.cmc_aa_depuis_base_rel,
                          "orientation_axiale_deg": P.pouce_orientation_axiale_deg,
                          "neutre_deg": [P.pouce_neutre_radial_deg, P.pouce_neutre_palmaire_deg],
                          "butees_cmc_deg": dict(P.butees_cmc), "borne_pronation_deg": P.butee_pronation_deg},
           "geometrie": {f"x{k}": geometrie(B5.avec_longueur(P.longueur_main * k, P)) for k in LONGUEURS},
           "orientation_axiale_estimee": oa.estimer(), "signes": {}, "sensibilites": {}}
    for signe in SIGNES:
        out["signes"][signe] = json.loads((PARTIES / f"{signe}__base.json").read_text(encoding="utf-8"))
        n = len(variantes(replace(P, pronation_par_flexion=SIGNES[signe])))
        for i in range(n):
            r = json.loads((PARTIES / f"{signe}__{i}.json").read_text(encoding="utf-8"))
            out["sensibilites"].setdefault(signe, {})[r["variante"]] = r["resultat"]
    SORTIE.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


def main():
    raise SystemExit("HISTORIQUE (FR3DV2-27 § 16.3) : mesure de la loi de couplage ψ = kf·φ + ka·α, retirée de B5 "
                     "au 0717394 (axes de Crisco 2015) ; rejouer sur le code de 6a06645 "
                     "(git worktree add <dossier> 6a06645)")
    sys.stdout.reconfigure(encoding="utf-8")
    if "--partie" in sys.argv:
        i = sys.argv.index("--partie")
        print(partie(sys.argv[i + 1], sys.argv[i + 2]))
        return
    if "--assembler" in sys.argv:
        assembler()
        print(f"écrit {SORTIE}")
        return
    sens = "--sans-sensibilites" not in sys.argv
    P = B5.PARAMS
    t0 = time.time()
    out = {"ticket": "FR3DV2-26", "section": "docs/FR3DV2-26-main-doigts.md § 10.9 (méthode), § 11.6 (chiffres)",
           "parametres": {"torsion_deg": P.cmc_torsion_deg, "decalage_rel": P.cmc_decalage_rel,
                          "aa_depuis_base_rel": P.cmc_aa_depuis_base_rel,
                          "orientation_axiale_deg": P.pouce_orientation_axiale_deg,
                          "neutre_deg": [P.pouce_neutre_radial_deg, P.pouce_neutre_palmaire_deg],
                          "butees_cmc_deg": dict(P.butees_cmc), "borne_pronation_deg": P.butee_pronation_deg},
           "geometrie": {f"x{k}": geometrie(B5.avec_longueur(P.longueur_main * k, P)) for k in LONGUEURS},
           "orientation_axiale_estimee": oa.estimer(), "signes": {}, "sensibilites": {}}
    for nom, kf in SIGNES.items():
        p = replace(P, pronation_par_flexion=kf)
        rouge = replace(p, butee_pouce=(("pouce_mcp", 2.0), ("pouce_ip", 2.0)))
        e = {"pince": {f"x{k}": mpn.pince(B5.avec_longueur(p.longueur_main * k, p)) for k in LONGUEURS},
             "test_rouge_pouce_sans_flexion": mpn.pince(rouge),
             "lecture_domaine_reduit_de_5_deg": {
                 f"x{k}": mpn.pince(B5.avec_longueur(p.longueur_main * k, mpn.domaine_reduit(p, mpn.MARGE_EXIGEE_DEG)),
                                    B5.avec_longueur(p.longueur_main * k, p)) for k in LONGUEURS}}
        out["signes"][nom] = e
        print(nom, json.dumps({x: (v["face_a_face_deg"], v["marge_min_cmc_deg"], v["ok"]) for x, v in e["pince"].items()}),
              "rouge", e["test_rouge_pouce_sans_flexion"]["ok"], e["test_rouge_pouce_sans_flexion"]["residu_cm"], flush=True)
        if sens:
            for vn, pv in variantes(p).items():
                out["sensibilites"].setdefault(nom, {})[vn] = {
                    f"x{k}": resume(mpn.pince(B5.avec_longueur(pv.longueur_main * k, pv))) for k in LONGUEURS}
                r = out["sensibilites"][nom][vn]
                print("  ", nom, vn, {x: (v["face_a_face_deg"], v["marge_min_cmc_deg"], v["ok"]) for x, v in r.items()},
                      flush=True)
    out["duree_s"] = round(time.time() - t0, 1)
    SORTIE.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"écrit {SORTIE} ({out['duree_s']} s)")


if __name__ == "__main__":
    main()

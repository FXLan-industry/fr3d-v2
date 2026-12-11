"""FR3DV2-26 § 10.8 / § 11.5 : la pince avec le neutre de la CMC recentré sur le maillage, ESSAI DES DEUX SIGNES de la
loi de pronation (Crisco : ψ = 0,5 (abduction + flexion) ; inversé : ψ = 0,5 (abduction − flexion)), aux trois longueurs,
avec la marge à chaque butée de la CMC. Écrit `fr3d/articulations/mesures_pince_neutre.json`.

    python -m fr3d.checks.mesure_pince_neutre
"""
from __future__ import annotations

import json
import sys
import time
from dataclasses import replace
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import main as cm
from fr3d.checks import neutre_cmc

RACINE = Path(__file__).resolve().parents[2]
SORTIE = RACINE / "fr3d/articulations/mesures_pince_neutre.json"
MARGE_EXIGEE_DEG = 5.0          # critère 3 de Pepper : au moins 5° de marge sur chaque butée de la CMC
SIGNES = {"crisco": 0.5, "inverse": -0.5}   # kf ; ka = +0,5 dans les deux cas


def marges(s: dict, p: B5.Parametres) -> dict:
    """Marge (degrés, ≥ 0 dans le domaine) de la pince à chaque butée de la CMC et à la borne de pronation."""
    fe, aa = s["cmc_flexion_deg"], s["cmc_abduction_deg"]
    psi = B5.pronation_cmc(fe, aa, p)
    return {"flexion": round(p.butee_cmc("flexion") - fe, 3), "extension": round(fe + p.butee_cmc("extension"), 3),
            "abduction": round(p.butee_cmc("abduction") - aa, 3), "adduction": round(aa + p.butee_cmc("adduction"), 3),
            "pronation_borne": round(p.butee_pronation_deg - abs(psi), 3)}


def pince(p: B5.Parametres, p_butees: B5.Parametres | None = None) -> dict:
    """`p_butees` : les paramètres dont les butées jugent la pince (les vraies, même quand le solveur tourne dans un
    domaine réduit pour lecture)."""
    pb = p_butees or p
    t0 = time.time()
    s = cm.resoudre_pince("L", p)
    s["duree_s"] = round(time.time() - t0, 1)
    s["pronation_deg"] = round(B5.pronation_cmc(s["cmc_flexion_deg"], s["cmc_abduction_deg"], p), 3)
    s["hors_butees"] = cm.controle_pince_dans_butees(s, pb)
    s["interpenetrations"] = cm.interpenetrations(cm.poser(cm.pose_pince(s), "L", p))
    m = marges(s, pb)
    s["marges_cmc_deg"] = m
    s["marge_min_cmc_deg"] = min(m[k] for k in ("flexion", "extension", "abduction", "adduction"))
    return s


def domaine_reduit(p: B5.Parametres, marge: float) -> B5.Parametres:
    """POUR LECTURE SEULEMENT : le domaine de la CMC réduit de `marge` sur chaque butée (existe-t-il une pince face à
    face qui garde la marge ?). Les butées de B5 ne changent pas."""
    return replace(p, butees_cmc=tuple((k, v - marge) for k, v in p.butees_cmc))


def main():
    raise SystemExit("HISTORIQUE (FR3DV2-27 § 16.3) : mesure de la loi de couplage ψ = kf·φ + ka·α, retirée de B5 "
                     "au 0717394 (axes de Crisco 2015) ; rejouer sur le code de 6a06645 "
                     "(git worktree add <dossier> 6a06645)")
    sys.stdout.reconfigure(encoding="utf-8")
    P = B5.PARAMS
    neutre = neutre_cmc.mesurer()
    out = {"ticket": "FR3DV2-26", "section": "docs/FR3DV2-26-main-doigts.md § 10.8 (méthode), § 11.5 (chiffres)",
           "neutre": {"retenu_deg": {"radial": P.pouce_neutre_radial_deg, "palmaire": P.pouce_neutre_palmaire_deg},
                      "mesure_deg": {"radial": round(neutre["radial_deg"], 4), "palmaire": round(neutre["palmaire_deg"], 4)},
                      "lecture_axe_proximal_seul_deg": {k: round(v, 4) for k, v in
                                                        neutre["lecture_axe_proximal_seul"].items()},
                      "ancien_deg": {"radial": 15.0, "palmaire": 30.0},
                      "construction_depuis_le_neutre_deg": dict(zip(("flexion", "abduction"), B5.cmc_de_construction(P)))},
           "butees_cmc_deg": dict(P.butees_cmc), "borne_pronation_deg": P.butee_pronation_deg,
           "marge_exigee_deg": MARGE_EXIGEE_DEG, "signes": {}}
    for nom, kf in SIGNES.items():
        p = replace(P, pronation_par_flexion=kf)
        rouge = replace(p, butee_pouce=(("pouce_mcp", 2.0), ("pouce_ip", 2.0)))
        e = {"loi": {"kf": kf, "ka": p.pronation_par_abduction, "psi_max_sur_les_butees_deg": B5.pronation_max(p)},
             "pince": {f"x{k}": pince(B5.avec_longueur(p.longueur_main * k, p)) for k in (0.9, 1.0, 1.1)},
             "test_rouge_pouce_sans_flexion": pince(rouge),
             # marges rapportées aux VRAIES butées (le solveur cherche dans le domaine réduit, pour lecture)
             "lecture_domaine_reduit_de_5_deg": {f"x{k}": pince(B5.avec_longueur(p.longueur_main * k,
                                                                                 domaine_reduit(p, MARGE_EXIGEE_DEG)),
                                                                B5.avec_longueur(p.longueur_main * k, p))
                                                 for k in (0.9, 1.0, 1.1)}}
        out["signes"][nom] = e
        print(nom, json.dumps({k: {x: (v["face_a_face_deg"], v["marge_min_cmc_deg"], v["ok"]) for x, v in e[k].items()}
                               for k in ("pince", "lecture_domaine_reduit_de_5_deg")}), flush=True)
    SORTIE.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"écrit {SORTIE}")


if __name__ == "__main__":
    main()

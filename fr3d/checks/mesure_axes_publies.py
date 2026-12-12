"""FR3DV2-27 § 16.4 : B5 avec les axes de Crisco 2015 (installés au § 16.3, plus de loi de couplage) — la pince (index)
et les deux oppositions (annulaire, auriculaire, sans et avec arche) aux trois longueurs, et leur SENSIBILITÉ AU
VRILLAGE DU TRAPÈZE (hypothèse H2) : torsion de plus de −30° et +30° autour de Y_TPM (`Parametres.trapeze_torsion_deg`).
LECTURE : B5 n'est pas modifié ; l'arche et la torsion sont posées dans CE processus seulement.

    python -m fr3d.checks.mesure_axes_publies [--processus N]

Historique : jusqu'au § 15.4 (`758a0cb`, `03d25a9`), ce module comparait les axes de Crisco posés à la main (loi coupée)
à B5 tel qu'il était (axes de Hollister + loi sin 21° / sin 25°) ; ces chiffres sont au § 15.4 du doc et dans l'historique
git de `mesures_axes_publies.json`.

Cas : `sans_arche`, `avec_arche` (β = 90° à la borne haute de son domaine de recherche : Buffi 2013, marge comprise —
`mesure_arche`) ; la pince se mesure sans arche. Torsions : −30, 0 (H2), +30°. Pour chaque pose : résidu (cm), face à
face, lecture des bornes (`mesure_arche.lecture_kkt`), rotation axiale lue dans le repère du trapèze (Halilaj 2013),
contrôle des butées. Écrit `fr3d/articulations/mesures_axes_publies.json`.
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
from fr3d.checks import axes_crisco as CR
from fr3d.checks import main as cm
from fr3d.checks import mesure_arche as ma

RACINE = Path(__file__).resolve().parents[2]
SORTIE = RACINE / "fr3d/articulations/mesures_axes_publies.json"
LONGUEURS = (0.9, 1.0, 1.1)
CAS = ("sans_arche", "avec_arche")
TORSIONS_DEG = (-30.0, 0.0, 30.0)


def parametres(k: float, torsion: float) -> B5.Parametres:
    return replace(B5.avec_longueur(B5.PARAMS.longueur_main * k), trapeze_torsion_deg=torsion)


def tache(arg):
    cas, doigt, k, torsion = arg
    t0 = time.time()
    p = parametres(k, torsion)
    if cas == "avec_arche":
        a = cm.bornes_arche({doigt: ma.BUTEES_ARCHE_BUFFI_DEG[doigt]})[doigt][1]
        ma.installer_arche(doigt, ma.BETA_COMBINEE_DEG, a, "buchholz")
    else:
        a = 0.0
        ma.installer_arche(None)
    s = cm.resoudre_pince("L", p) if doigt == "index" else cm.resoudre_opposition(doigt, "L", p)
    s.update(ma.diagnostic(s, p))
    s["bornes_pouce"] = ma.lecture_kkt(s, p)
    s["arche_posee_deg"] = round(a, 4)
    R = B5.rigide_cmc(s["cmc_flexion_deg"], s["cmc_abduction_deg"], p)
    s["rotation_axiale"] = {"repere_halilaj": B5.rotation_axiale_trapeze(R, p),
                            "borne_deg": p.butee_rotation_axiale_deg}
    s["controle_dans_butees"] = [e for e in cm.controle_pince_dans_butees(s, p) if not e.startswith("pince non")]
    ma.installer_arche(None)
    s["duree_s"] = round(time.time() - t0, 1)
    return (f"{torsion:+g}", cas, doigt, f"x{k}"), s


def taches() -> list:
    T = [(c, d, k, t) for t in TORSIONS_DEG for c in CAS for d in cm.DOIGTS_OPPOSITION for k in LONGUEURS]
    T += [("sans_arche", "index", k, t) for t in TORSIONS_DEG for k in LONGUEURS]
    return T


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    n = int(sys.argv[sys.argv.index("--processus") + 1]) if "--processus" in sys.argv else 8
    t0 = time.time()
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=RACINE, capture_output=True, text=True).stdout.strip()
    out = {"ticket": "FR3DV2-27", "section": "docs/FR3DV2-27-arche-palmaire-methode.md § 16.4",
           "commande": "python -m fr3d.checks.mesure_axes_publies --processus N", "b5_au_commit": sha,
           "torsions_trapeze_deg": list(TORSIONS_DEG),
           "axes_par_torsion": {f"{t:+g}": CR.tableau(B5.PARAMS, t) for t in TORSIONS_DEG},
           "parametres": {"axe_crisco_fe": list(B5.PARAMS.axe_crisco_fe), "axe_crisco_aa": list(B5.PARAMS.axe_crisco_aa),
                          "butee_rotation_axiale_deg": B5.PARAMS.butee_rotation_axiale_deg,
                          "butees_cmc_deg": dict(B5.PARAMS.butees_cmc), "marge_cmc_deg": cm.MARGE_BUTEES_CMC_DEG},
           "resultats": {}}
    with Pool(n) as pool:
        for (t, c, d, k), s in pool.imap_unordered(tache, taches()):
            out["resultats"].setdefault(t, {}).setdefault(c, {}).setdefault(d, {})[k] = s
            bl = [f"{nm} {e['sur_borne']} {e['valeur_deg']}" for nm, e in s["bornes_pouce"].items() if e.get("bloque")]
            print(t, c, d, k, s["residu_cm"], s["face_a_face_deg"], s["cmc_flexion_deg"], s["cmc_abduction_deg"], bl,
                  s["rotation_axiale"]["repere_halilaj"]["rotation_interne_deg"], flush=True)
    out["duree_s"] = round(time.time() - t0, 1)
    SORTIE.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"écrit {SORTIE} ({out['duree_s']} s)")


if __name__ == "__main__":
    main()

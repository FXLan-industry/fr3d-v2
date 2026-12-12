"""FR3DV2-27 § 17.1 : la règle de partage de l'arc d'abduction-adduction (FR3DV2-26 § 10.10) REFAITE sur les axes de
Crisco 2015 installés dans B5 (§ 16.3), SANS loi de couplage (retirée au `0717394`).

Règle (FR3DV2-26 § 10.10, arc ramené à 42° au § 13.2) :
1. arc total : 42° (Cooney et al. 1981) ;
2. butée d'abduction A = A₀ + 5°, A₀ = la plus petite butée d'abduction ENTIÈRE (grille `GRILLE_ABDUCTION_DEG`,
   adduction et flexion-extension inchangées) pour laquelle la pince de `resoudre_pince`, SANS marge, est exacte et
   face à face < 90° aux trois longueurs ;
3. adduction = 42° − A, ≥ 7,5°.

Le A₀ de l'ancien réglage (22°, § 10.12 de FR3DV2-26) avait été mesuré avec la loi ψ = 0,5·φ + 0,5·α et les axes de
Hollister ; ici il est mesuré sur B5 tel qu'il est (axes de Crisco, H1-H4, aucune loi). Le vrillage du trapèze (H2)
est porté à −30° et +30° : la règle est rejouée à chaque torsion (sensibilité ; seule H2 = 0° fixe le réglage, et H2
est une HYPOTHÈSE). LECTURE : B5 n'est pas modifié par ce module. Écrit `fr3d/articulations/mesures_partage_abduction.json`.

    python -m fr3d.checks.mesure_partage_abduction [--processus N]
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
SORTIE = RACINE / "fr3d/articulations/mesures_partage_abduction.json"
LONGUEURS = (0.9, 1.0, 1.1)
TORSIONS_DEG = (-30.0, 0.0, 30.0)
GRILLE_ABDUCTION_DEG = tuple(float(a) for a in range(16, 31))
ARC_ABDUCTION_ADDUCTION_DEG = 42.0     # Cooney 1981, résumé (FR3DV2-27 § 13.2)
MARGE_PARTAGE_DEG = 5.0                # A = A₀ + 5 (FR3DV2-26 § 10.10)
ADDUCTION_MIN_DEG = 7.5                # recalage −2,5° + 5° de marge (FR3DV2-26 § 10.10)


def parametres(a: float, k: float, torsion: float) -> B5.Parametres:
    p = B5.avec_longueur(B5.PARAMS.longueur_main * k)
    return replace(p, trapeze_torsion_deg=torsion,
                   butees_cmc=tuple((n, a if n == "abduction" else v) for n, v in p.butees_cmc))


def pince_en_face(s: dict) -> bool:
    return bool(s["exacte"]) and s["face_a_face_deg"] < cm.FACE_A_FACE_MAX_DEG


def tache(arg):
    a, k, torsion = arg
    t0 = time.time()
    p = parametres(a, k, torsion)
    s = cm.resoudre_pince("L", p, marge_cmc_deg=0.0)
    r = {c: s[c] for c in ("exacte", "residu_cm", "face_a_face_deg", "cmc_flexion_deg", "cmc_abduction_deg")}
    r["en_face"] = pince_en_face(s)
    r["rotation_axiale_deg"] = round(B5.rotation_axiale_cmc(s["cmc_flexion_deg"], s["cmc_abduction_deg"], p), 3)
    r["duree_s"] = round(time.time() - t0, 1)
    return (f"{torsion:+g}", f"{a:g}", f"x{k}"), r


def regle(grille: dict) -> dict:
    """{a: {"x0.9": r, ...}} -> A₀, A, adduction (None si aucune butée de la grille ne convient)."""
    a0 = next((float(a) for a in sorted(grille, key=float)
               if all(grille[a][f"x{k}"]["en_face"] for k in LONGUEURS)), None)
    if a0 is None:
        return {"a0_deg": None, "abduction_deg": None, "adduction_deg": None, "tenu": False}
    a = a0 + MARGE_PARTAGE_DEG
    add = ARC_ABDUCTION_ADDUCTION_DEG - a
    return {"a0_deg": a0, "abduction_deg": a, "adduction_deg": add, "tenu": add >= ADDUCTION_MIN_DEG}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    n = int(sys.argv[sys.argv.index("--processus") + 1]) if "--processus" in sys.argv else 8
    t0 = time.time()
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=RACINE, capture_output=True, text=True).stdout.strip()
    T = [(a, k, t) for t in TORSIONS_DEG for a in GRILLE_ABDUCTION_DEG for k in LONGUEURS]
    out = {"ticket": "FR3DV2-27", "section": "docs/FR3DV2-27-arche-palmaire-methode.md § 17.1",
           "commande": "python -m fr3d.checks.mesure_partage_abduction --processus N", "b5_au_commit": sha,
           "loi_de_couplage": None,
           "parametres": {"axe_crisco_fe": list(B5.PARAMS.axe_crisco_fe), "axe_crisco_aa": list(B5.PARAMS.axe_crisco_aa),
                          "butees_cmc_deg": dict(B5.PARAMS.butees_cmc), "marge_solveur_deg": 0.0,
                          "arc_deg": ARC_ABDUCTION_ADDUCTION_DEG, "marge_partage_deg": MARGE_PARTAGE_DEG,
                          "adduction_min_deg": ADDUCTION_MIN_DEG, "face_a_face_max_deg": cm.FACE_A_FACE_MAX_DEG,
                          "grille_abduction_deg": list(GRILLE_ABDUCTION_DEG), "torsions_trapeze_deg": list(TORSIONS_DEG)},
           "grille": {}}
    with Pool(n) as pool:
        for (t, a, k), r in pool.imap_unordered(tache, T):
            out["grille"].setdefault(t, {}).setdefault(a, {})[k] = r
            print(t, a, k, r["exacte"], r["residu_cm"], r["face_a_face_deg"], r["cmc_abduction_deg"], flush=True)
    out["regle"] = {t: regle(g) for t, g in out["grille"].items()}
    out["duree_s"] = round(time.time() - t0, 1)
    SORTIE.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print("règle", json.dumps(out["regle"], ensure_ascii=False))
    print(f"écrit {SORTIE} ({out['duree_s']} s)")


if __name__ == "__main__":
    main()

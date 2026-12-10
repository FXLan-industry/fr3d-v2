"""FR3DV2-29 § 5 — effet attendu des corrections PROPOSÉES sur la pince et les oppositions, calculé sur une copie des
paramètres (les coefficients de Buchholz sont remplacés dans chaque processus de calcul, jamais dans le dépôt).

    python -m fr3d.checks.longueurs_phalanges_effets --propositions <json> --sortie <json> [--processus N]

`<json>` : {nom: {"longueur_main": L} | {"facteurs": {doigt: λ}}} ; la proposition « actuel » (rien) est toujours
calculée : elle doit redonner la pince de FR3DV2-26 § 11.9 (87,89 / 85,77 / 83,74°).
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
from fr3d.checks import longueurs_phalanges as LP
from fr3d.checks.mesure_crisco_marge import LONGUEURS, mesurer


def _tache(t):
    nom, L, seg, k, doigt = t
    B5.SEGMENTS_BUCHHOLZ = seg   # ce processus seulement
    p = replace(B5.PARAMS, longueur_main=L * k)
    s = mesurer(p, doigt, False)
    return nom, k, doigt, {c: s.get(c) for c in ("ok", "exacte", "residu_cm", "face_a_face_deg", "distance_bouts_cm",
                                                 "cmc_flexion_deg", "cmc_abduction_deg", "marge_min_cmc_deg",
                                                 "marges_cmc_deg")}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv
    props = json.loads(Path(a[a.index("--propositions") + 1]).read_text(encoding="utf-8"))
    sortie = Path(a[a.index("--sortie") + 1])
    n = int(a[a.index("--processus") + 1]) if "--processus" in a else 8
    props = {"actuel": {}, **props}
    taches, entetes = [], {}
    for nom, pr in props.items():
        L, seg = LP.proposition(pr.get("facteurs"), pr.get("longueur_main"))
        entetes[nom] = {"proposition": pr, "longueur_main_cm": L,
                        "longueurs_cm": {d: [x * L for x in seg[d]] for d in seg}}
        for k in LONGUEURS:
            for doigt in ("index",) + tuple(cm.DOIGTS_OPPOSITION):
                taches.append((nom, L, seg, k, doigt))
    t0 = time.time()
    out = {"ticket": "FR3DV2-29", "section": "docs/FR3DV2-29-longueurs-phalanges.md § 5 et § 6",
           "nature": "effet attendu, calculé sur une copie des paramètres ; rien n'est appliqué",
           "propositions": entetes, "resultats": {}}
    with Pool(n) as pool:
        for nom, k, doigt, s in pool.imap_unordered(_tache, taches):
            out["resultats"].setdefault(nom, {}).setdefault(f"x{k}", {})[doigt] = s
            print(nom, k, doigt, s["face_a_face_deg"], s["distance_bouts_cm"], s["marge_min_cmc_deg"], flush=True)
    out["duree_s"] = round(time.time() - t0, 1)
    sortie.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"écrit {sortie} ({out['duree_s']} s)")


if __name__ == "__main__":
    main()

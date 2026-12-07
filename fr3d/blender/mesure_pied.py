"""Mesure du pied de la silhouette 1,60 m (FR3DV2-4, étape 6) : profils de coupe de l'avant-pied, des deux côtés.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/mesure_pied.py -- \
        --bundle <dossier>/human_base_meshes_bundle.blend --mesures fr3d/exploration/mesures_pied.json

Protocole : docs/FR3DV2-4-etape6-c4.md §1 (commité avant ce script). Ce script ne fait que les COUPES (intersection
exacte des arêtes du maillage avec le plan y = constante, tous les 0,2 cm) ; l'analyse (renflements, plateaux,
décision) est fr3d.exploration.pied, en Python pur, rejouée par le build depuis l'artefact.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import bpy  # noqa: E402
import numpy as np  # noqa: E402

from fr3d.articulations import jambe as J  # noqa: E402
from fr3d.blender import exploration_dummy13 as ex  # noqa: E402
from fr3d.blender import jambes as jb  # noqa: E402
from fr3d.exploration import pied as P  # noqa: E402

NIVEAU_MULTIRES = 2   # celui de toutes les scènes


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--bundle", required=True)
    p.add_argument("--mesures", required=True)
    return p.parse_args(argv)


def coupe(V, E, y) -> np.ndarray:
    """Points (x, z) de l'intersection des arêtes avec le plan y."""
    a, b = V[E[:, 0]], V[E[:, 1]]
    da, db = a[:, 1] - y, b[:, 1] - y
    sel = (da * db < 0.0) | (da == 0.0)
    a, b, da, db = a[sel], b[sel], da[sel], db[sel]
    t = np.where(da == db, 0.0, da / (da - db))
    q = a + (b - a) * t[:, None]
    return q[:, [0, 2]]


def main():
    a = arguments()
    sc = ex.scene_vide()
    s_obj, pts, s_info = ex.silhouette(sc, Path(a.bundle), NIVEAU_MULTIRES)
    me = s_obj.data
    V = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", V)
    V = V.reshape(-1, 3)
    E = np.zeros(len(me.edges) * 2, dtype=np.int64)
    me.edges.foreach_get("vertices", E)
    E = E.reshape(-1, 2)
    x0 = J.cheville("L")[0]
    profils = {}
    for c, sg in (("L", 1.0), ("R", -1.0)):
        cote = V[sg * V[:, 0] > 0.0]
        pied = jb.sommets_silhouette_pied([tuple(float(x) for x in p) for p in cote], sg * x0, P.DEMI_X_CM,
                                          P.Z_LONGUEUR_CM)
        tranches = []
        for y in P.fenetre(pied["talon_y"], pied["longueur"]):
            q = coupe(V, E, y)
            q = q[sg * q[:, 0] > 0.0]
            pr = P.profil_de_coupe([(abs(float(x)), float(z)) for x, z in q], x0)
            tranches.append({"y": y, **({k: round(v, 4) for k, v in pr.items()} if pr else {})})
        profils[c] = {"talon_y": pied["talon_y"], "orteils_y": pied["orteils_y"], "longueur": pied["longueur"],
                      "tranches": tranches}
        print(f"[pied] {c} : L {pied['longueur']:.3f} cm, {len(tranches)} coupes")
    analyse = P.analyser(profils, x0)
    rapport = {
        "ticket": "FR3DV2-4",
        "etape": "6 — C4, mesure de la tête des métatarsiens",
        "protocole": "docs/FR3DV2-4-etape6-c4.md §1 (commité avant ce script)",
        "blender": bpy.app.version_string,
        "script": "fr3d/blender/mesure_pied.py",
        "silhouette": {"hauteur_mesuree_cm": s_info["hauteur_mesuree_cm"], "bundle_sha256": ex.sha256(Path(a.bundle)),
                       "multires": NIVEAU_MULTIRES},
        "constantes": {"demi_x_cm": P.DEMI_X_CM, "z_max_cm": P.Z_MAX_CM, "fenetre": [P.F_MIN, P.F_MAX], "b_cm": P.B_CM,
                       "rayon_tranches": P.RAYON_TRANCHES, "delta_cm": P.DELTA_CM, "u_max_cm": P.U_MAX_CM,
                       "x_cheville_cm": x0},
        "profils": profils,
        **analyse,
    }
    Path(a.mesures).parent.mkdir(parents=True, exist_ok=True)
    Path(a.mesures).write_text(json.dumps(rapport, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[pied] décision : {json.dumps(analyse['decision'], ensure_ascii=False)}")


if __name__ == "__main__":
    main()

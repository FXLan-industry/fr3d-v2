"""FR3DV2-26 § 10.9 — la pulpe du pouce de la silhouette, lue sur son maillage (pose de construction du maillage).

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/pulpe_pouce.py -- \
        --bundle <dossier>/human_base_meshes_bundle.blend --sortie fr3d/articulations/pulpe_pouce_silhouette.json

Mesure seulement, rien n'est modifié. Même lecture du maillage que le recalage (§ 8.2, `recalage_main.lignes_mediane`) :
la branche du pouce (la première séparée de la paume), sa ligne médiane (centroïdes des bandes géodésiques) et son bout.
Ce script en tire, en coordonnées monde (cm) :

- l'axe distal du pouce : droite d'ajustement (SVD) des centroïdes des `DISTAL_CM` derniers cm de la ligne médiane ;
- la section de la phalange distale : les sommets du maillage à moins de `RAYON_CM` de cet axe, entre `fenetre` cm
  derrière le bout (la calotte du bout exclue), projetés dans le plan perpendiculaire à l'axe ; leur covariance 2 × 2
  donne le grand axe (latéral : la largeur de l'ongle) et le PETIT axe (dorso-palmaire : la pulpe est d'un côté, l'ongle de
  l'autre). Le signe (quel bout du petit axe est la pulpe) ne se lit pas sur la section : il est fixé dans
  `fr3d.checks.orientation_axiale_cmc` (§ 10.9), pas ici ;
- plusieurs fenêtres, pour l'incertitude (dispersion de la direction du petit axe).

Pure lecture : la conversion dans le repère du métacarpien est faite en Python pur (`fr3d.checks.orientation_axiale_cmc`),
sur l'artefact écrit ici.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import numpy as np  # noqa: E402

from fr3d.blender import recalage_main as rm  # noqa: E402

DISTAL_CM = 2.0
RAYON_CM = 1.3
FENETRES_CM = ((0.5, 2.0), (0.5, 1.5), (1.0, 2.5), (0.3, 1.2))


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--bundle", required=True)
    p.add_argument("--sortie", required=True)
    return p.parse_args(argv)


def axe_distal(cen, bout):
    arc = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(cen, axis=0), axis=1))])
    q = cen[arc >= arc[-1] - DISTAL_CM]
    if len(q) < 3:
        q = cen[-3:]
    c = q.mean(0)
    _, _, vt = np.linalg.svd(q - c)
    d = vt[0]
    if (bout - c) @ d < 0:
        d = -d
    return c, d


def section(co, nrm, bout, d, f0, f1):
    """Sommets de la phalange distale entre f0 et f1 cm derrière le bout, à moins de RAYON_CM de l'axe (bout, d)."""
    rel = co - bout
    s = rel @ d
    radial = rel - np.outer(s, d)
    r = np.linalg.norm(radial, axis=1)
    m = (s <= -f0) & (s >= -f1) & (r < RAYON_CM)
    X = radial[m]
    c = X.mean(0)
    Y = X - c
    C = Y.T @ Y / len(Y)
    val, vec = np.linalg.eigh(C)          # croissantes ; l'une est ~0 (le long de d)
    ordre = np.argsort(val)
    # la plus petite valeur propre est la direction d (rayons projetés) : on garde les deux autres
    v_petit, v_grand = vec[:, ordre[1]], vec[:, ordre[2]]
    return {"fenetre_cm": [f0, f1], "n_sommets": int(m.sum()), "rayon_moyen_cm": round(float(r[m].mean()), 4),
            "demi_axes_cm": [round(float(math.sqrt(val[ordre[1]])), 4), round(float(math.sqrt(val[ordre[2]])), 4)],
            "petit_axe": v_petit.round(6).tolist(), "grand_axe": v_grand.round(6).tolist(),
            "decentrage_cm": c.round(4).tolist(),
            # normales moyennes des sommets de chaque côté du petit axe (lecture du signe, pour information)
            "normale_moyenne_cote_plus": _moy(nrm[m][(Y @ v_petit) > 0]),
            "normale_moyenne_cote_moins": _moy(nrm[m][(Y @ v_petit) < 0])}


def _moy(n):
    if not len(n):
        return None
    v = n.mean(0)
    return (v / np.linalg.norm(v)).round(6).tolist()


def main():
    from fr3d.blender import exploration_dummy13 as ex
    a = arguments()
    t0 = time.time()
    sc = ex.scene_vide()
    s_obj, _, s_info = ex.silhouette(sc, Path(a.bundle), 2)
    me = s_obj.data
    me.calc_loop_triangles()
    tri = [tuple(t.vertices) for t in me.loop_triangles]
    co = np.array([tuple(v.co) for v in me.vertices])
    nrm = np.array([tuple(v.normal) for v in me.vertices])
    ds = json.loads((RACINE / "fr3d/exploration/mesures_silhouette.json").read_text(encoding="utf-8"))["details_silhouette"]
    W_s = np.array(ds["poignet_apose_xyz"], float)
    C_s = np.array(ds["coude_apose_xyz"], float)
    axe = (W_s - C_s) / np.linalg.norm(W_s - C_s)
    branches, info = rm.lignes_mediane(co, tri, W_s, axe)
    if len(branches) != 5:
        raise SystemExit(f"{len(branches)} branches au lieu de 5 : {info}")
    pouce = min(branches, key=lambda b: b["separation_cm"])
    cen, bout = pouce["centroides"], np.array(pouce["bout"], float)
    c, d = axe_distal(cen, bout)
    autres = [np.array(b["bout"], float) for b in branches if b is not pouce]
    sections = [section(co, nrm, bout, d, f0, f1) for f0, f1 in FENETRES_CM]
    out = {"ticket": "FR3DV2-26", "section": "docs/FR3DV2-26-main-doigts.md § 10.9 (méthode), § 11.6 (chiffres)",
           "nature": "mesure : la section de la phalange distale du pouce de la silhouette (rien n'est modifié)",
           "silhouette": s_info, "branches": info,
           "pouce": {"separation_geodesique_cm": pouce["separation_cm"], "longueur_branche_cm": round(pouce["longueur_cm"], 3),
                     "bout": bout.round(4).tolist(), "axe_distal": {"point": c.round(4).tolist(),
                                                                     "direction": d.round(6).tolist()},
                     "distance_au_bout_le_plus_proche_d_un_autre_doigt_cm":
                         round(float(min(np.linalg.norm(b - bout) for b in autres)), 3)},
           "parametres": {"distal_cm": DISTAL_CM, "rayon_cm": RAYON_CM, "fenetres_cm": [list(f) for f in FENETRES_CM]},
           "sections": sections, "duree_s": round(time.time() - t0, 1)}
    Path(a.sortie).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False)[:3000], flush=True)


if __name__ == "__main__":
    main()

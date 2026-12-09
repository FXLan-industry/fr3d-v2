"""FR3DV2-29 passe 3, point 1 — l'abduction d'épaule minimale qui dégage le majeur À SA BUTÉE MCP de la cuisse.
Mesure seulement : aucune butée, aucune pose de repos n'est déplacée.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/abduction_degagement_majeur.py -- \
        --refs <références Dummy 13> --bundle <…>/human_base_meshes_bundle.blend --sortie <json>

Scène et pose du contact constaté (`contact_doigts_cuisse.py`, § 10.5) : ossature entière, côté droit en miroir, B5 au
repos, la MCP du doigt seule à sa butée de flexion MESURÉE (`cm.mesurer_butee`), IPP / IPD à 0°, les autres doigts au
repos. Seule différence : l'épaule du côté mesuré en abduction de `a` degrés (`sep.matrices`, `{"epaule": ("abduction",
a)}`, le mouvement même des scènes colonne-cou et jambes), coude tendu.

Pour chaque côté et chaque doigt long :
- à `a = 0` : contrôle de reproduction (même distance / profondeur que `contact_doigts_cuisse.json`) ;
- balayage `a = 0 … 20°` au pas de 0,5° : distance de ce que porte la MCP au corps (`par_cible.corps`) et profondeur
  dans la cuisse ;
- `a_0` : plus petite abduction où la distance au corps dépasse `cm.PLANCHER_CM` (contact nul) ; `a_010` : plus petite
  abduction où elle atteint 0,10 cm ; dichotomie à 0,001° entre le dernier pas du balayage sous le critère et le
  premier au-dessus (le balayage vérifie que le critère, une fois atteint, ne se reperd pas jusqu'à 20°).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

from fr3d import conventions as cv  # noqa: E402
from fr3d.articulations import b5_main as B5  # noqa: E402
from fr3d.blender import exploration_dummy13 as ex  # noqa: E402
from fr3d.blender import jambes as jb  # noqa: E402
from fr3d.blender import scene_colonne_cou as scc  # noqa: E402
from fr3d.blender import scene_epaule_poignet as sep  # noqa: E402
from fr3d.blender import scene_mains as sm  # noqa: E402
from fr3d.blender.enveloppes import point_dedans  # noqa: E402
from fr3d.checks import main as cm  # noqa: E402

DEBUT = time.time()
SEUIL_CM = 0.10
A_MAX = 20.0
PAS = 0.5


def journal(msg):
    print(f"[abduction {time.time() - DEBUT:6.1f} s] {msg}", flush=True)


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--refs", required=True)
    p.add_argument("--bundle", required=True)
    p.add_argument("--sortie", required=True)
    p.add_argument("--doigts", default=",".join(B5.DOIGTS))
    return p.parse_args(argv)


def mesurer(els, c, doigt, butee, a):
    joint = f"{doigt}_mcp"
    bras = {c: {"epaule": ("abduction", a)}} if a else None
    sol = sm.poser(els, bras, {c: cm._pose_joint(joint, butee)})
    aval = set(B5.os_aval(B5.os_du_joint(joint)))
    mob = [s for s in sol.values() if getattr(s.el, "os_b5", None) in aval and s.el.cote == c]
    corps = [s for s in sol.values() if not sm.est_main(s.el) and not (s.el.cote == c and s.el.bras == "main")]
    cuisse = sol[f"D13_thigh.{c}"]
    d_corps, p_corps = sep.distance(mob, corps)
    d_cuisse, p_cuisse = sep.distance(mob, [cuisse])
    prof, piece = 0.0, None
    for s in mob:
        for x in s.co.tolist():
            if np.any(np.array(x) < cuisse.lo) or np.any(np.array(x) > cuisse.hi):
                continue
            if point_dedans(cuisse.bvh, x):
                d = cuisse.bvh.find_nearest(Vector(x))[3]
                if d > prof:
                    prof, piece = float(d), s.el.nom
    return {"abduction_deg": round(a, 4), "corps_cm": d_corps, "paire_corps": p_corps, "cuisse_cm": d_cuisse,
            "paire_cuisse": p_cuisse, "profondeur_dans_la_cuisse_cm": round(prof, 4), "piece_la_plus_profonde": piece}


def libre(r, seuil):
    return r["corps_cm"] is not None and r["corps_cm"] > seuil and r["profondeur_dans_la_cuisse_cm"] == 0.0


def seuil_minimal(els, c, doigt, butee, balayage, seuil):
    ok = [libre(r, seuil) for r in balayage]
    if ok[0]:
        return {"abduction_deg": 0.0, "deja_libre_au_repos": True}
    if not any(ok):
        return {"abduction_deg": None, "au_dela_de_deg": A_MAX}
    i = ok.index(True)
    stable = all(ok[i:])
    lo, hi = balayage[i - 1]["abduction_deg"], balayage[i]["abduction_deg"]
    while hi - lo > 1e-3:
        m = (lo + hi) / 2
        if libre(mesurer(els, c, doigt, butee, m), seuil):
            hi = m
        else:
            lo = m
    return {"abduction_deg": round(hi, 3), "dernier_angle_en_defaut_deg": round(lo, 3),
            "a_l_angle": mesurer(els, c, doigt, butee, round(hi, 3)), "stable_jusqu_a_20_deg": stable}


def main():
    a = arguments()
    sc = ex.scene_vide()
    s_obj, _, _ = ex.silhouette(sc, Path(a.bundle), 2)
    import bpy
    bpy.data.objects.remove(s_obj, do_unlink=True)
    gabarits, _ = ex.preparer_gabarits(Path(a.refs))
    coupes, _ = sep.preparer_coupes(gabarits)
    coupes_j, _ = jb.preparer_coupes(gabarits)
    coupes.update(coupes_j)
    mat = ex.materiau(cv.MATERIAUX["sq"]["nom"], cv.MATERIAUX["sq"]["couleur"], cv.MATERIAUX["sq"]["rugosite"])
    els0 = scc.elements(coupes, gabarits, mat, main="dummy13", droite=sm.DROITE_SCENE)
    els = [e for e in els0 if not e.nom.startswith("D13_hand.")] + sm.elements_b5(mat)
    out = {"script": "fr3d/blender/abduction_degagement_majeur.py", "longueur_main_cm": B5.PARAMS.longueur_main,
           "facteurs_doigts": dict(B5.PARAMS.facteurs_doigts), "plancher_cm": cm.PLANCHER_CM, "seuil_cm": SEUIL_CM,
           "balayage": {"de_deg": 0.0, "a_deg": A_MAX, "pas_deg": PAS},
           "pose": "MCP seule à sa butée de flexion mesurée, IPP / IPD à 0°, autres doigts au repos ; épaule du côté "
                   "mesuré en abduction (coude tendu), le reste de l'ossature au repos",
           "doigts": {}}
    for c in ("L", "R"):
        out["doigts"][c] = {}
        for d in a.doigts.split(","):
            butee = cm.mesurer_butee(f"{d}_mcp", "flexion", c)["butee_deg"]
            bal = [mesurer(els, c, d, butee, k * PAS) for k in range(int(A_MAX / PAS) + 1)]
            e = {"butee_mcp_deg": butee, "a_zero": bal[0],
                 "contact_nul": seuil_minimal(els, c, d, butee, bal, cm.PLANCHER_CM),
                 "plus_0_10_cm": seuil_minimal(els, c, d, butee, bal, SEUIL_CM),
                 "balayage": [{k: r[k] for k in ("abduction_deg", "corps_cm", "profondeur_dans_la_cuisse_cm",
                                                 "paire_corps")} for r in bal]}
            out["doigts"][c][d] = e
            journal(f"{c} {d} : butée {butee}°, a=0 corps {bal[0]['corps_cm']} prof "
                    f"{bal[0]['profondeur_dans_la_cuisse_cm']} ; contact nul {e['contact_nul'].get('abduction_deg')}° ;"
                    f" +0,10 cm {e['plus_0_10_cm'].get('abduction_deg')}°")
    out["duree_s"] = round(time.time() - DEBUT, 1)
    Path(a.sortie).write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    journal(f"écrit {a.sortie}")


if __name__ == "__main__":
    main()

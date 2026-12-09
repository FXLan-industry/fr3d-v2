"""FR3DV2-29 passe 2, § 9.6 — un dégagement nul ou négatif à une butée de flexion MCP : la pose, la pièce, la PROFONDEUR,
et l'angle de MCP où le contact commence (ce que la butée devrait devenir pour l'éviter). Mesure seulement : aucune
butée n'est déplacée.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/contact_doigts_cuisse.py -- \
        --refs <références Dummy 13> --bundle <…>/human_base_meshes_bundle.blend --sortie <json> [--etat <nom>]

Même scène que `scene_mains.py` (ossature entière, côté droit en miroir, B5 au repos, bras pendant) ; pose de
`degagement_butee` : la charnière seule, les autres au repos. Pour chaque doigt long et chaque côté :
- distance (cm) de ce que porte la MCP à la cuisse (`D13_thigh.<c>`) et au corps, à la butée de flexion ;
- profondeur : plus grande distance d'un sommet des pièces du doigt AU-DEDANS de la cuisse (parité de rayons, vote 2/3,
  `enveloppes.point_dedans`), 0 si aucun ;
- angle de contact : plus grand angle de flexion MCP sans contact avec le corps (dichotomie à 0,001°), et la marge de
  jeu `PLANCHER` comprise (la distance doit rester > `cm.PLANCHER_CM`).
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


def journal(msg):
    print(f"[contact {time.time() - DEBUT:6.1f} s] {msg}", flush=True)


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--refs", required=True)
    p.add_argument("--bundle", required=True)
    p.add_argument("--sortie", required=True)
    p.add_argument("--etat", default="courant")
    return p.parse_args(argv)


def mesurer(els, c, doigt, angle):
    joint = f"{doigt}_mcp"
    sol = sm.poser(els, None, {c: cm._pose_joint(joint, angle)})
    aval = set(B5.os_aval(B5.os_du_joint(joint)))
    mob = [s for s in sol.values() if getattr(s.el, "os_b5", None) in aval and s.el.cote == c]
    corps = [s for s in sol.values() if not sm.est_main(s.el) and not (s.el.cote == c and s.el.bras == "main")]
    cuisse = [sol[n] for n in (f"D13_thigh.{c}",) if n in sol]
    d_corps, p_corps = sep.distance(mob, corps)
    d_cuisse, p_cuisse = sep.distance(mob, cuisse)
    prof, piece = 0.0, None
    for s in mob:
        for x in s.co.tolist():
            if np.any(np.array(x) < cuisse[0].lo) or np.any(np.array(x) > cuisse[0].hi):
                continue
            if point_dedans(cuisse[0].bvh, x):
                d = cuisse[0].bvh.find_nearest(Vector(x))[3]
                if d > prof:
                    prof, piece = float(d), s.el.nom
    return {"angle_deg": angle, "corps_cm": d_corps, "paire_corps": p_corps, "cuisse_cm": d_cuisse,
            "paire_cuisse": p_cuisse, "profondeur_dans_la_cuisse_cm": round(prof, 4), "piece_la_plus_profonde": piece}


def balayage_couple(els, c, doigt, pas=1.0):
    """La flexion COUPLÉE du doigt (un degré de liberté : MCP = 0,9 t, IPD = 0,7 t, `B5.angles_doigt`), t de 0 à la fin de
    course du couplage : plus petite distance au corps et où (la pose que le mécanisme couplé atteint)."""
    t_fin = cm.t_max_couplage()
    best = None
    t = 0.0
    while t <= t_fin + 1e-9:
        sol = sm.poser(els, None, {c: {"doigts": {doigt: t}}})
        aval = set(B5.os_aval(B5.os_du_joint(f"{doigt}_mcp")))
        mob = [s for s in sol.values() if getattr(s.el, "os_b5", None) in aval and s.el.cote == c]
        corps = [s for s in sol.values() if not sm.est_main(s.el) and not (s.el.cote == c and s.el.bras == "main")]
        d, p = sep.distance(mob, corps)
        if best is None or (d if d is not None else -1.0) < best["corps_cm"]:
            best = {"t_deg": round(t, 3), "angles_deg": B5.angles_doigt(t), "corps_cm": d, "paire": p}
        t += pas
    return {"t_fin_deg": round(t_fin, 3), "pas_deg": pas, "minimum": best}


def sans_contact(r):
    return r["corps_cm"] is not None and r["corps_cm"] > cm.PLANCHER_CM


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
    out = {"etat": a.etat, "longueur_main_cm": B5.PARAMS.longueur_main,
           "facteurs_doigts": dict(B5.PARAMS.facteurs_doigts), "plancher_cm": cm.PLANCHER_CM, "doigts": {}}
    for c in ("L", "R"):
        out["doigts"][c] = {}
        for d in B5.DOIGTS:
            butee = cm.mesurer_butee(f"{d}_mcp", "flexion", c)["butee_deg"]
            r = mesurer(els, c, d, butee)
            e = {"butee_deg": butee, "a_la_butee": r}
            if not sans_contact(r):
                lo, hi = 0.0, butee
                if not sans_contact(mesurer(els, c, d, lo)):
                    e["contact_au_repos"] = True
                else:
                    while hi - lo > 1e-3:
                        m = (lo + hi) / 2
                        if sans_contact(mesurer(els, c, d, m)):
                            lo = m
                        else:
                            hi = m
                    e["angle_dernier_sans_contact_deg"] = round(lo, 3)
                    e["au_dernier_angle_sans_contact"] = mesurer(els, c, d, round(lo, 3))
                    e["butee_a_retirer_deg"] = round(butee - lo, 3)
            e["flexion_couplee"] = balayage_couple(els, c, d)
            out["doigts"][c][d] = e
            journal(f"{c} {d} : butée {butee}° -> corps {r['corps_cm']} ({r['paire_corps']}), profondeur "
                    f"{r['profondeur_dans_la_cuisse_cm']} ; {({k: v for k, v in e.items() if k != 'a_la_butee'})}")
    out["duree_s"] = round(time.time() - DEBUT, 1)
    Path(a.sortie).write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    journal(f"écrit {a.sortie}")


if __name__ == "__main__":
    main()

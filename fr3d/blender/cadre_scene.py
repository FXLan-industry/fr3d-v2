"""Caméras des scènes vivantes cadrées sur l'OSSATURE (FR3DV2-4, passe du pied) — la dette de la PR C (§ 10), soldée.

Les cinq scènes vivantes (scene_colonne_cou, scene_epaule_poignet, scene_jambes, scene_orteils, scene_mains) passent
toutes par `camera` : le cadre est calculé par fr3d.render.cadrage.cadre_scene sur les sommets posés des pièces FR2_*
et sur des points nommés (sommet du crâne posé, repères de la scène) ; une pièce de Dummy 13 n'y entre jamais. Les
pièces provisoires ne servent qu'au contrôle de débord (`cadrage.debord`) : si l'une sort de l'image, la scène échoue.
"""
from __future__ import annotations

import bpy
import numpy as np
from mathutils import Vector

from fr3d.blender import exploration_dummy13 as ex
from fr3d.render import cadrage as cg
from fr3d.render.planches import VUES
from fr3d.squelette import os_du_squelette

QUEUE_TETE = next(o.queue for o in os_du_squelette() if o.nom == "FR2_os_tete")   # sommet du crâne, 160,00 cm


def sommet_crane(M_tete, decalage=(0.0, 0.0, 0.0)) -> tuple:
    """Le sommet du crâne posé : queue de l'os `tete` par la matrice du niveau `tete` du tronc, plus le décalage du
    corps sur la planche."""
    q = np.asarray(M_tete) @ np.array([*QUEUE_TETE, 1.0])
    return tuple(float(q[k] + decalage[k]) for k in range(3))


def points_ossature(objets) -> dict:
    """{nom de l'objet: sommets monde} des pièces du projet (FR2_*) parmi `objets` ; les pièces provisoires sont
    écartées ICI, par leur nom d'instance (une source D13_* serait de toute façon refusée par cadre_scene)."""
    out = {}
    for o in objets:
        inst = o.get("fr3d_instance", o.name.split("~")[0])
        if inst.startswith("FR2_") and not cg.provisoire(inst):
            out[o.name] = ex.sommets_monde(o)
    return out


def extremes(objets, d) -> dict:
    """Pour le contrôle de débord : par objet (toutes pièces), les sommets extrêmes dans le plan de l'image (min / max
    horizontal et vertical) — exacts pour une marge au bord du cadre."""
    r, _ = cg.axes_image(tuple(d))
    out = {}
    for o in objets:
        co = np.array(ex.sommets_monde(o), dtype=float)
        if not len(co):
            continue
        u = co @ np.array(r)
        idx = {int(u.argmin()), int(u.argmax()), int(co[:, 2].argmin()), int(co[:, 2].argmax())}
        out[o.name] = [tuple(co[i]) for i in sorted(idx)]
    return out


def camera(sc, nom, vue, points: dict, objets, resolution, part_corps: float, marge_largeur: float) -> dict:
    """Caméra orthographique de planche, cadre sur l'ossature (`points` : {source: sommets}, sans aucune D13_*),
    débord contrôlé sur `objets` (TOUTES les pièces montées de la planche)."""
    d = Vector(VUES[vue]).normalized()
    c = cg.cadre_scene(points, tuple(d), resolution, part_corps, marge_largeur)
    c["debord"] = cg.debord(c, tuple(d), resolution, extremes(objets, d))
    cam = bpy.data.cameras.new(nom)
    cam.type = "ORTHO"
    cam.ortho_scale = c["echelle_cm"]
    cam.clip_start = 1.0
    cam.clip_end = 10000.0
    oc = bpy.data.objects.new(nom, cam)
    oc.location = Vector(c["centre"]) - d * 2000.0
    oc.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(oc)
    return {"objet": nom, "ortho_scale_cm": c["echelle_cm"], "resolution": list(resolution), "cadre": c,
            **ex.releve_camera(oc, vue)}


def erreurs_debord(cams: dict) -> list[str]:
    """Une pièce (quelle qu'elle soit) qui sort de l'image : la planche n'est pas cadrée, la scène échoue."""
    return [f"caméra {k} : {c['cadre']['debord']['objet']} sort de l'image de {-c['cadre']['debord']['marge_min_px']} px"
            for k, c in sorted(cams.items()) if c.get("cadre") and c["cadre"]["debord"]["marge_min_px"] < 0]

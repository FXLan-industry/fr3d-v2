"""FR3DV2-39 — rendu large du coude sur la chair déformable, à une pose du balayage : la peau de U posée par DQS (poids
de la bande), les sommets croisés lus dans les résultats de la passe (jamais recalculés). Rouge : chair contre chair
(minorant > TOL) ; bleu : chair contre os ; violet : les deux ; jaune : bande de transition (0 < w < 1) non croisée.
Cycles CPU, 16 échantillons (Workbench plante sans OpenGL sur ce serveur).

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/chair_deformable_coude_rendu.py -- \
        --sortie <dossier de la passe> --pose b_+1450 --png <fichier sans extension>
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
from mathutils import Vector  # noqa: E402

from fr3d.blender import chair_coude_rendu as rendu  # noqa: E402
from fr3d.blender import chair_deformable_coude as cdc  # noqa: E402
from fr3d.checks import chair_coude as cc  # noqa: E402

COULEURS = {"A": (0.55, 0.55, 0.55, 0.22), "B": (0.85, 0.65, 0.40, 0.22), "bande": (0.95, 0.85, 0.20, 0.35),
            "cc": (0.90, 0.02, 0.02, 1), "os": (0.02, 0.20, 0.95, 1), "les_deux": (0.60, 0.0, 0.75, 1)}


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:]
    p = argparse.ArgumentParser()
    p.add_argument("--sortie", required=True)
    p.add_argument("--pose", required=True)
    p.add_argument("--png", required=True)
    return p.parse_args(argv)


def main():
    a = arguments()
    ctx = cdc.Contexte(argparse.Namespace(sortie=a.sortie))
    res = json.loads((Path(a.sortie) / "resultats_deformable" / f"{a.pose}.json").read_text(encoding="utf-8"))
    tab = np.load(Path(a.sortie) / "resultats_deformable" / f"{a.pose}.npz")
    q = res["q"]
    _, M = cdc.transfos_pose(ctx, q)
    X, T, w = ctx.d["peau_X"], ctx.d["peau_T"], ctx.d["peau_w"]
    n = len(X)
    Y = cdc.poser(ctx, M, X, ctx.d["peau_kb"], w)
    p_cc = (tab["lo_A_dans_B"][:n] > cc.TOL_CM) | (tab["lo_B_dans_A"][:n] > cc.TOL_CM)
    p_os = (tab["os_A"][:n] > cc.TOL_CM) | (tab["os_B"][:n] > cc.TOL_CM)
    col = np.where((w <= 0.5)[:, None], np.array(COULEURS["A"]), np.array(COULEURS["B"]))
    col[(w > 0) & (w < 1)] = COULEURS["bande"]
    col[p_cc] = COULEURS["cc"]
    col[p_os] = COULEURS["os"]
    col[p_cc & p_os] = COULEURS["les_deux"]
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    me = bpy.data.meshes.new("peau")
    me.from_pydata(Y.tolist(), [], T.tolist())
    me.update()
    attr = me.color_attributes.new("c", "FLOAT_COLOR", "POINT")
    attr.data.foreach_set("color", col.ravel())
    ob = bpy.data.objects.new("peau", me)
    ob.data.materials.append(rendu.materiau())
    bpy.context.scene.collection.objects.link(ob)
    # cadrage large : la peau à moins de 14 cm du centre de l'articulation posé
    c_art = cc.appliquer(M["avant_bras.L"], cc.appliquer(ctx.bd.T_d, np.array([ctx.bd.axe[0]], float)))[0]
    P = Y[np.linalg.norm(Y - c_art, axis=1) < 14.0]
    centre = P.mean(0)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 16
    sc.cycles.use_denoising = False
    sc.cycles.transparent_max_bounces = 16
    sc.render.resolution_x, sc.render.resolution_y = 1400, 1000
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.35
    sc.view_settings.view_transform = "Standard"
    soleil = bpy.data.objects.new("soleil", bpy.data.lights.new("soleil", "SUN"))
    soleil.data.energy = 3.0
    soleil.rotation_euler = (0.6, 0.3, 0.8)
    sc.collection.objects.link(soleil)
    rayon = float(np.linalg.norm(P - centre, axis=1).max())
    for nom, direction in (("laterale", Vector((1, 0, 0))), ("anterieure", Vector((0, -1, 0))),
                           ("mediale", Vector((-1, 0, 0)))):
        cam_d = bpy.data.cameras.new(nom)
        cam_d.type = "ORTHO"
        cam_d.ortho_scale = 2.2 * rayon
        cam = bpy.data.objects.new(nom, cam_d)
        sc.collection.objects.link(cam)
        cam.location = Vector(centre.tolist()) + direction * 200
        cam.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
        sc.camera = cam
        sc.render.filepath = f"{a.png}_{nom}.png"
        bpy.ops.render.render(write_still=True)
        print(f"rendu : {sc.render.filepath} ; sommets chair/chair {int(p_cc.sum())}, chair/os {int(p_os.sum())}",
              flush=True)


if __name__ == "__main__":
    main()

"""FR3DV2-24, phase 2, passe 3 du coude — vue large du coude plié à fond, avant et après le recul des pièces.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/rendu_coude_p3.py -- \
        --scene <dossier>/scene_rendu.npz --sortie <dossier> [--echantillons 48] [--largeur 1400]

La scène est préparée SANS Blender par `fr3d/blender/sous_couche_p3.py --rendu <dossier>` : chaque objet est déjà posé
(pose de flexion maximale), en coordonnées monde ; une pièce à reculer porte son plan de coupe (point, normale : la
matière du côté +normale est retirée). Ce script ne calcule rien : il construit les maillages, coupe, éclaire et rend.

Pour chaque vue : `<vue>_avant.png` (pièces telles que publiées) et `<vue>_apres.png` (pièces coupées par leur plan, la
matière retirée en rouge translucide). La nappe (sous-couche) est la même dans les deux : on ne la touche pas.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--scene", required=True)
    p.add_argument("--sortie", required=True)
    p.add_argument("--echantillons", type=int, default=48)
    p.add_argument("--largeur", type=int, default=1400)
    return p.parse_args(argv)


def materiau(nom, rgba, emission=0.0):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgba[:3], 1.0)
    b.inputs["Alpha"].default_value = rgba[3]
    b.inputs["Roughness"].default_value = 0.55
    if emission:
        b.inputs["Emission Color"].default_value = (*rgba[:3], 1.0)
        b.inputs["Emission Strength"].default_value = emission
    m.blend_method = "BLEND" if rgba[3] < 1 else "OPAQUE"
    return m


def objet(nom, co, tri, mat):
    me = bpy.data.meshes.new(nom)
    me.from_pydata(co.tolist(), [], tri.tolist())
    me.update()
    ob = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def couper(ob, point, normale, garder_dessous: bool):
    """Coupe plane (bisect) et rebouche : garde le côté −normale (la pièce reculée) ou +normale (la matière retirée)."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=Vector(point), plane_no=Vector(normale),
                               clear_outer=garder_dessous, clear_inner=not garder_dessous)
    bord = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    if bord:
        bmesh.ops.holes_fill(bm, edges=bord, sides=0)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()


def camera(sc, vue):
    cam = bpy.data.objects.get("cam") or bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    if cam.name not in sc.collection.objects:
        sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = vue["echelle"]
    cam.data.clip_end = 1000
    M = Matrix(vue["matrice"])   # regard calculé par la préparation (axe −Z de la caméra vers la cible)
    # cadrage : la boîte de tous les objets, vue dans le plan de l'image, centrée et remplie à 92 %
    Mi = M.inverted()
    xs, ys = [], []
    for ob in sc.objects:
        if ob.type != "MESH":
            continue
        for v in ob.data.vertices:
            p = Mi @ (ob.matrix_world @ v.co)
            xs.append(p.x)
            ys.append(p.y)
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    M.translation = M @ Vector((cx, cy, 0.0))
    aspect = sc.render.resolution_x / sc.render.resolution_y
    cam.data.ortho_scale = max(max(xs) - min(xs), (max(ys) - min(ys)) * aspect) / 0.92
    cam.matrix_world = M
    sc.camera = cam


def principal():
    a = arguments()
    sortie = Path(a.sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    z = np.load(a.scene)
    desc = json.loads(str(z["description"]))
    sc = bpy.context.scene
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = a.echantillons
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.render.resolution_x = a.largeur
    sc.render.resolution_y = int(a.largeur * 0.8)
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    monde = sc.world or bpy.data.worlds.new("monde")
    sc.world = monde
    monde.use_nodes = True
    monde.node_tree.nodes["Background"].inputs["Color"].default_value = (0.92, 0.92, 0.94, 1)
    monde.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.9
    soleil = bpy.data.objects.new("soleil", bpy.data.lights.new("soleil", "SUN"))
    soleil.data.energy = 3.0
    sc.collection.objects.link(soleil)
    rouge_fantome = materiau("retire", (0.95, 0.05, 0.05, 0.45), emission=0.4)
    objets = {}
    for k, o in enumerate(desc["objets"]):
        objets[o["nom"]] = (objet(o["nom"], z[f"co_{k}"], z[f"tri_{k}"], materiau("m_" + o["nom"], o["rgba"])), o)
    for vue in desc["vues"]:
        soleil.rotation_euler = Vector(vue["lumiere"]).to_track_quat("Z", "Y").to_euler()
        camera(sc, vue)
        for etat in ("avant", "apres"):
            fantomes = []
            if etat == "apres":
                for nom, (ob, o) in objets.items():
                    if not o.get("coupe"):
                        continue
                    g = ob.copy()
                    g.data = ob.data.copy()
                    g.data.materials.clear()
                    g.data.materials.append(rouge_fantome)
                    sc.collection.objects.link(g)
                    couper(g, o["coupe"]["point"], o["coupe"]["normale"], garder_dessous=False)
                    fantomes.append(g)
                    sauve = ob.data.copy()
                    o["_sauve"] = sauve
                    couper(ob, o["coupe"]["point"], o["coupe"]["normale"], garder_dessous=True)
            sc.render.filepath = str(sortie / f"{vue['nom']}_{etat}.png")
            bpy.ops.render.render(write_still=True)
            print(f"[rendu_coude_p3] {sc.render.filepath}", flush=True)
            for g in fantomes:
                bpy.data.objects.remove(g, do_unlink=True)
            for nom, (ob, o) in objets.items():
                if "_sauve" in o:
                    ob.data = o.pop("_sauve")


if __name__ == "__main__":
    principal()

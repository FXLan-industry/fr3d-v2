"""Rendu de contrôle des planches larges, Cycles sur CPU.

Lancé par `python build.py --rendu-controle`, jamais à la main :
  blender -b <fichier.blend> --python-exit-code 1 --python fr3d/blender/rendu.py -- \
      --dossier out/rendus --sujet hanche --echantillons 16 --largeur 960

Cadrage et noms viennent de fr3d.render.planches (Python pur, testé).
EEVEE est exclu : il exige OpenGL, absent du serveur.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

from fr3d.render.planches import ECHANTILLONS_CONTROLE, cadrage, nom_planche  # noqa: E402

VUES_PLANCHE = ("face", "trois-quarts", "profil")  # les trois vues obligatoires (PUBLIER.md §6)


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--dossier", required=True)
    p.add_argument("--sujet", required=True)
    p.add_argument("--pose", default="repos")
    p.add_argument("--echantillons", type=int, default=ECHANTILLONS_CONTROLE)
    p.add_argument("--largeur", type=int, default=960)
    return p.parse_args(argv)


def boite_scene(sc):
    pts = [o.matrix_world @ Vector(c) for o in sc.objects if o.type == "MESH" for c in o.bound_box]
    lo = tuple(min(p[k] for p in pts) for k in range(3))
    hi = tuple(max(p[k] for p in pts) for k in range(3))
    return lo, hi


def preparer(sc, args):
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = args.echantillons
    sc.cycles.use_denoising = False
    sc.render.resolution_x = args.largeur
    sc.render.resolution_y = round(args.largeur * 9 / 16)
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    if sc.world is None:
        sc.world = bpy.data.worlds.new("FR2_monde")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.9, 0.9, 0.9, 1.0)
    soleil = bpy.data.objects.new("FR2_eclairage_soleil", bpy.data.lights.new("FR2_eclairage_soleil", "SUN"))
    soleil.data.energy = 3.0
    soleil.rotation_euler = (0.8, 0.2, -0.6)
    sc.collection.objects.link(soleil)
    cam = bpy.data.objects.new("FR2_camera", bpy.data.cameras.new("FR2_camera"))
    cam.data.lens = 50.0
    cam.data.sensor_width = 36.0
    cam.data.clip_end = 100000.0
    sc.collection.objects.link(cam)
    sc.camera = cam
    return cam


def main():
    args = arguments()
    sc = bpy.context.scene
    cam = preparer(sc, args)
    boite = boite_scene(sc)
    dossier = Path(args.dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    for vue in VUES_PLANCHE:
        pos, cible = cadrage(boite, vue, cam.data.lens, cam.data.sensor_width,
                             sc.render.resolution_x / sc.render.resolution_y)
        cam.location = pos
        cam.rotation_euler = (Vector(cible) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = str((dossier / nom_planche(vue, args.pose, args.sujet)).resolve())
        bpy.ops.render.render(write_still=True)
        print(f"[rendu] {sc.render.filepath}")


main()

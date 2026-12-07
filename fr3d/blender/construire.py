"""Construit le .blend à partir de la géométrie Python, puis le contrôle dans Blender.

Lancé par build.py, jamais à la main :
  blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/construire.py -- \
      --sortie out/fr3d.blend --rapport out/blender_rapport.json

Le .blend est un produit du build : il n'est jamais versionné, jamais édité à la main.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import bmesh  # noqa: E402
import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

from fr3d import conventions as cv  # noqa: E402
from fr3d.articulations.registre import toutes_les_pieces  # noqa: E402
from fr3d.mesh.maillage import Maillage  # noqa: E402
from fr3d.squelette import os_du_squelette  # noqa: E402


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--sortie", required=True)
    p.add_argument("--rapport", required=True)
    return p.parse_args(argv)


def scene_vide():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = cv.BLENDER_SCALE_LENGTH
    sc.unit_settings.length_unit = cv.BLENDER_LENGTH_UNIT
    return sc


def materiaux():
    out = {}
    for couche, spec in sorted(cv.MATERIAUX.items()):
        mat = bpy.data.materials.new(spec["nom"])
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (*spec["couleur"], 1.0)
        bsdf.inputs["Roughness"].default_value = spec["rugosite"]
        bsdf.inputs["Metallic"].default_value = spec["metal"]
        mat.diffuse_color = (*spec["couleur"], 1.0)
        out[spec["nom"]] = mat
    return out


def armature(sc):
    data = bpy.data.armatures.new(cv.NOM_ARMATURE)
    obj = bpy.data.objects.new(cv.NOM_ARMATURE, data)
    sc.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")
    tous = os_du_squelette()
    for o in tous:
        b = data.edit_bones.new(o.nom)
        b.head, b.tail = o.tete, o.queue
    for o in tous:
        if o.parent:
            data.edit_bones[o.nom].parent = data.edit_bones[o.parent]
    bpy.ops.object.mode_set(mode="OBJECT")
    return obj


def pieces(sc, arm, mats):
    for p in toutes_les_pieces():
        me = bpy.data.meshes.new(p.nom)
        me.from_pydata([tuple(v) for v in p.maillage.sommets], [], [tuple(f) for f in p.maillage.faces])
        me.validate()
        me.update()
        me.materials.append(mats[cv.materiau_de(p.nom)])
        obj = bpy.data.objects.new(p.nom, me)
        sc.collection.objects.link(obj)
        # Une pièce = un seul os. Les sommets sont en repère squelette : l'inverse
        # de la matrice de l'os au repos garde la pièce en place.
        bone = arm.data.bones[p.os]
        mat_os = arm.matrix_world @ bone.matrix_local @ Matrix.Translation(Vector((0.0, bone.length, 0.0)))
        obj.parent = arm
        obj.parent_type = "BONE"
        obj.parent_bone = p.os
        obj.matrix_parent_inverse = mat_os.inverted()
    bpy.context.view_layer.update()


def controler(sc, arm) -> tuple[list[str], dict]:
    erreurs: list[str] = []
    attendu = {p.nom: p for p in toutes_les_pieces()}
    us = sc.unit_settings
    if abs(us.scale_length - cv.BLENDER_SCALE_LENGTH) > 1e-7 or us.length_unit != cv.BLENDER_LENGTH_UNIT:
        erreurs.append("unités de scène non conformes")

    mats_par_couche = {}
    for m in bpy.data.materials:
        if not cv.RE_MATERIAU.match(m.name):
            erreurs.append(f"matériau hors convention : {m.name}")
        mats_par_couche.setdefault(m.name, 0)
        mats_par_couche[m.name] += 1
    if sorted(mats_par_couche) != sorted(s["nom"] for s in cv.MATERIAUX.values()):
        erreurs.append(f"matériaux attendus un par couche, trouvés {sorted(mats_par_couche)}")

    noms_os = {b.name for b in arm.data.bones}
    for n in sorted(noms_os):
        if not cv.RE_OS.match(n):
            erreurs.append(f"os hors convention : {n}")

    empreintes = {}
    for obj in sorted((o for o in sc.objects if o.type == "MESH"), key=lambda o: o.name):
        n = obj.name
        if n not in attendu:
            erreurs.append(f"objet inattendu : {n}")
            continue
        if [s.material.name if s.material else None for s in obj.material_slots] != [cv.materiau_de(n)]:
            erreurs.append(f"{n} : doit porter exactement le matériau {cv.materiau_de(n)}")
        if obj.parent != arm or obj.parent_type != "BONE" or obj.parent_bone != attendu[n].os:
            erreurs.append(f"{n} : doit être attaché au seul os {attendu[n].os}")
        mw = obj.matrix_world
        # rotation à 1e-6 ; translation à PRECISION (1 µm) : Blender compose les matrices d'os en simple
        # précision, et un os oblique (avant-bras du coude) à ~100 cm de l'origine laisse ~1e-5 cm d'arrondi
        ecart_rot = max(abs(mw[i][j] - (1.0 if i == j else 0.0)) for i in range(3) for j in range(3))
        ecart_tr = max(abs(mw[i][3]) for i in range(3))
        if ecart_rot > 1e-6 or ecart_tr > cv.PRECISION or any(abs(mw[3][j] - (1.0 if j == 3 else 0.0)) > 1e-9
                                                              for j in range(4)):
            erreurs.append(f"{n} : matrice monde non identité au repos (rotation {ecart_rot:.1e}, "
                           f"translation {ecart_tr:.1e} cm)")
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        if not all(e.is_manifold and e.is_contiguous for e in bm.edges):
            erreurs.append(f"{n} : maillage non fermé ou mal orienté (bmesh)")
        bm.free()
        relu = Maillage(tuple(tuple(v.co) for v in obj.data.vertices),
                        tuple(tuple(p.vertices) for p in obj.data.polygons))
        e_blender = relu.empreinte()
        e_python = attendu[n].maillage.en_float32().empreinte()
        if e_blender != e_python:
            erreurs.append(f"{n} : empreinte Blender {e_blender} != Python {e_python}")
        empreintes[n] = e_blender
    manquants = sorted(set(attendu) - set(empreintes))
    if manquants:
        erreurs.append(f"pièces absentes du .blend : {manquants}")
    return erreurs, {"empreintes": empreintes, "os": sorted(noms_os), "materiaux": sorted(mats_par_couche)}


def main():
    args = arguments()
    sc = scene_vide()
    mats = materiaux()
    arm = armature(sc)
    pieces(sc, arm, mats)
    erreurs, details = controler(sc, arm)
    sortie = Path(args.sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(sortie.resolve()), compress=False)
    rapport = {"blender": bpy.app.version_string, "fichier": sortie.as_posix(), "erreurs": erreurs, **details}
    Path(args.rapport).write_text(json.dumps(rapport, indent=2, ensure_ascii=False), encoding="utf-8")
    if erreurs:
        raise SystemExit(1)


main()

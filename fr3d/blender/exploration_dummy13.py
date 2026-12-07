"""Scène de comparaison FR3DV2-15 : silhouette de 1,60 m à gauche, ossature nue de Dummy 13 à droite.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/exploration_dummy13.py -- \
        --refs C:/Sessions/_refs/fr3dv2-dummy13 \
        --bundle <dossier>/human_base_meshes_bundle.blend \
        --sortie out/exploration-dummy13/exploration-dummy13.blend \
        --mesures out/exploration-dummy13/mesures.json

Ce que fait le script, dans l'ordre :
1. silhouette : base mesh féminine réaliste du bundle Blender (CC0), multirésolution figée au
   niveau demandé, posée Z en haut, pieds à z = 0, regard -Y, origine au sol à mi-distance des
   talons, puis mise à 160,00 cm **en déplaçant les sommets** (aucune échelle d'objet) ;
   hauteur re-mesurée sur les sommets ;
2. mesure de la silhouette sur ses sommets (fr3d.exploration.silhouette) ;
3. ossature : import de TOUS les fichiers de la figurine (ossature et coques), déshabillage
   (les coques sont supprimées de bpy.data), montage de l'ossature nue à l'échelle 160 / H ;
   chaque liaison de la chaîne est re-vérifiée dans Blender ;
4. sol, éclairage doux, trois caméras fixes (face, trois-quarts, profil), même cadrage ;
5. sauvegarde du .blend (produit, jamais versionné) et des mesures en JSON.

Les deux figures sont décalées en diagonale (silhouette en (-A, -A), ossature en (+A, +A)) : ainsi
elles restent côte à côte, silhouette à gauche, dans les trois vues. Caméras orthographiques :
aucune perspective, une hauteur se compare d'une figure à l'autre.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import bpy  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

from fr3d import conventions as cv  # noqa: E402
from fr3d.blender.deshabillage import deshabiller, importer_stl  # noqa: E402
from fr3d.exploration import dummy13 as d13  # noqa: E402
from fr3d.exploration import silhouette as sil  # noqa: E402
from fr3d.render.planches import VUES  # noqa: E402

OBJET_BUNDLE = "GEO-body_female_realistic"
TAILLE = 160.0
DECALAGE = 35.0  # cm, demi-écart diagonal entre les deux figures
VUES_SCENE = ("face", "trois-quarts", "profil")
RESOLUTION = (1920, 1600)


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--refs", required=True, help="dossier des fichiers Dummy 13 / Lady 13 décompressés")
    p.add_argument("--bundle", required=True, help="human_base_meshes_bundle.blend (Blender, CC0)")
    p.add_argument("--sortie", required=True)
    p.add_argument("--mesures", required=True)
    p.add_argument("--torse", default="torse_feminin", choices=["dummy13", "torse_feminin"])
    p.add_argument("--multires", type=int, default=2, help="niveau de multirésolution figé (0-3)")
    return p.parse_args(argv)


def sha256(chemin: Path) -> str:
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def scene_vide():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = cv.BLENDER_SCALE_LENGTH
    sc.unit_settings.length_unit = cv.BLENDER_LENGTH_UNIT
    return sc


def materiau(nom, couleur, rugosite):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*couleur, 1.0)
    b.inputs["Roughness"].default_value = rugosite
    m.diffuse_color = (*couleur, 1.0)
    return m


def sommets_monde(o) -> list[tuple[float, float, float]]:
    me = o.data
    co = [0.0] * (len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    M = o.matrix_world
    if M == Matrix.Identity(4):
        return [tuple(co[i:i + 3]) for i in range(0, len(co), 3)]
    return [tuple(M @ Vector(co[i:i + 3])) for i in range(0, len(co), 3)]


def etendue(pts):
    return [min(p[k] for p in pts) for k in range(3)], [max(p[k] for p in pts) for k in range(3)]


# ------------------------------------------------------------------------------------------ silhouette
def silhouette(sc, bundle: Path, niveau: int):
    with bpy.data.libraries.load(str(bundle), link=False) as (src, dst):
        if OBJET_BUNDLE not in src.objects:
            raise RuntimeError(f"{OBJET_BUNDLE} absent de {bundle}")
        dst.objects = [OBJET_BUNDLE]
    o = dst.objects[0]
    sc.collection.objects.link(o)
    mr = [m for m in o.modifiers if m.type == "MULTIRES"]
    for m in mr:
        m.levels = min(niveau, m.total_levels)
    bpy.context.view_layer.update()
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = bpy.data.meshes.new_from_object(ev)
    me.transform(o.matrix_world)          # pose du bundle -> monde
    me.transform(Matrix.Scale(100.0, 4))  # m -> cm
    bpy.data.objects.remove(o, do_unlink=True)
    me.name = "REF_silhouette"
    s = bpy.data.objects.new("REF_silhouette", me)
    sc.collection.objects.link(s)

    pts = sommets_monde(s)
    lo, hi = etendue(pts)
    h_brute = hi[2] - lo[2]
    xc = (lo[0] + hi[0]) / 2
    talon = max(p[1] for p in pts if p[2] < lo[2] + 3.0)  # le plus en arrière des pieds (+Y : regard -Y)
    me.transform(Matrix.Translation((-xc, -talon, -lo[2])))
    me.transform(Matrix.Scale(TAILLE / h_brute, 4))
    me.update()
    pts = sommets_monde(s)
    lo, hi = etendue(pts)
    info = {
        "objet_bundle": OBJET_BUNDLE,
        "niveau_multires": min(niveau, mr[0].total_levels) if mr else None,
        "sommets": len(pts),
        "hauteur_brute_cm": round(h_brute, 4),
        "hauteur_mesuree_cm": round(hi[2] - lo[2], 4),
        "z_min_cm": round(lo[2], 6),
        "x_etendue_cm": [round(lo[0], 3), round(hi[0], 3)],
        "y_etendue_cm": [round(lo[1], 3), round(hi[1], 3)],
    }
    if abs(info["hauteur_mesuree_cm"] - TAILLE) > 1e-3 or abs(lo[2]) > 1e-3:
        raise RuntimeError(f"silhouette mal posée : {info}")
    return s, pts, info


# ------------------------------------------------------------------------------------------ ossature
def ossature(sc, refs: Path, torse: str, mat):
    # 1. tout importer (ossature ET coques), 2. déshabiller : c'est le geste rejouable
    cles = sorted(k for k, (_, paquet) in d13.CATALOGUE.items() if paquet in ("dummy13", "torse_feminin"))
    importes = importer_stl(refs, cles)
    gardes, retirees = deshabiller(importes)
    gabarits = {o["fr3d_source"]: o for o in gardes}
    f = d13.figurine(torse)
    s = TAILLE / f.hauteur
    decal = Vector((DECALAGE, DECALAGE, 0.0))
    places = []
    for p in d13.placements(torse):
        g = gabarits[p.cle]
        o = g.copy()  # même maillage, objet propre à l'instance
        o.name = p.instance
        sc.collection.objects.link(o)
        cx, cy, cz = p.colonnes()
        R = Matrix(((cx[0], cy[0], cz[0], 0), (cx[1], cy[1], cz[1], 0), (cx[2], cy[2], cz[2], 0), (0, 0, 0, 1)))
        a = Vector(d13.REPERES[p.piece][p.ancre])
        o.matrix_world = (Matrix.Translation(decal + s * Vector(p.monde)) @ Matrix.Scale(s, 4) @ R
                          @ Matrix.Translation(-a))
        o.data.materials.clear()
        o.data.materials.append(mat)
        places.append(o)
    non_montees = sorted(o.name for o in gardes)
    for o in gardes:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()

    # contrôle des liaisons dans Blender (cm de scène)
    par_nom = {o.name: o for o in places}
    piece_de = {p.instance: p.piece for p in d13.placements(torse)}
    erreurs = []
    for (i1, r1), (i2, r2) in d13.liaisons(torse):
        a = par_nom[i1].matrix_world @ Vector(d13.REPERES[piece_de[i1]][r1])
        b = par_nom[i2].matrix_world @ Vector(d13.REPERES[piece_de[i2]][r2])
        if (a - b).length > 1e-3:
            erreurs.append(f"{i1}.{r1} -> {i2}.{r2} : {(a - b).length:.4f} cm")
    pts = [q for o in places for q in sommets_monde(o)]
    lo, hi = etendue(pts)
    info = {
        "torse": torse,
        "hauteur_figurine_cm_de_figurine": f.hauteur,
        "echelle": round(s, 6),
        "objets_montes": sorted(o.name for o in places),
        "coques_importees_puis_supprimees": retirees,
        "ossature_importee_non_montee": non_montees,
        "liaisons_controlees": len(d13.liaisons(torse)),
        "liaisons_en_erreur": erreurs,
        "sommet_ossature_cm": round(hi[2], 3),
        "bas_ossature_cm": round(lo[2], 3),
        "reperes_a_160_cm": {k: [round(decal[i] + s * v[i], 3) for i in range(3)] for k, v in sorted(f.reperes.items())},
    }
    if erreurs:
        raise RuntimeError(f"liaisons non fermées : {erreurs}")
    return places, pts, info


# ------------------------------------------------------------------------------------------ mise en scène
def mise_en_scene(sc, pts_tous):
    sol = bpy.data.meshes.new("REF_sol")
    t = 800.0
    sol.from_pydata([(-t, -t, 0.0), (t, -t, 0.0), (t, t, 0.0), (-t, t, 0.0)], [], [(0, 1, 2, 3)])
    sol.materials.append(materiau("REF_mat_sol", (0.62, 0.62, 0.60), 1.0))
    o = bpy.data.objects.new("REF_sol", sol)
    sc.collection.objects.link(o)

    sc.world = bpy.data.worlds.new("REF_monde")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.78, 0.78, 0.78, 1.0)
    sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.9
    for nom, energie, rot in (("REF_lumiere_cle", 2.2, (math.radians(50), 0.0, math.radians(-35))),
                              ("REF_lumiere_contre", 0.8, (math.radians(60), 0.0, math.radians(150)))):
        L = bpy.data.lights.new(nom, "SUN")
        L.energy = energie
        L.angle = math.radians(35)  # soleil large : ombres douces
        lo = bpy.data.objects.new(nom, L)
        lo.rotation_euler = rot
        sc.collection.objects.link(lo)

    sc.render.resolution_x, sc.render.resolution_y = RESOLUTION
    ratio = RESOLUTION[0] / RESOLUTION[1]
    haut = Vector((0, 0, 1))
    cadrages = {}
    for vue in VUES_SCENE:
        d = Vector(VUES[vue]).normalized()
        droite = d.cross(haut).normalized()
        us = [Vector(p).dot(droite) for p in pts_tous]
        vs = [p[2] for p in pts_tous]
        cadrages[vue] = (d, droite, (min(us), max(us)), (min(vs), max(vs)))
    echelle = 1.08 * max(max(u[1] - u[0], (v[1] - v[0]) * ratio) for _, _, u, v in cadrages.values())
    cams = {}
    for vue, (d, droite, u, v) in cadrages.items():
        cam = bpy.data.cameras.new(f"REF_camera_{vue}")
        cam.type = "ORTHO"
        cam.ortho_scale = echelle
        cam.clip_start = 1.0
        cam.clip_end = 10000.0
        oc = bpy.data.objects.new(f"REF_camera_{vue}", cam)
        centre = droite * ((u[0] + u[1]) / 2) + haut * ((v[0] + v[1]) / 2)
        oc.location = centre - d * 2000.0
        oc.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(oc)
        cams[vue] = {"objet": oc.name, "ortho_scale_cm": round(echelle, 3)}
    sc.camera = bpy.data.objects["REF_camera_face"]
    return cams


def main():
    args = arguments()
    sc = scene_vide()
    bundle = Path(args.bundle)
    s_obj, s_pts, s_info = silhouette(sc, bundle, args.multires)
    s_info["bundle_sha256"] = sha256(bundle)
    m = sil.mesurer(s_pts)
    s_obj.data.materials.append(materiau("REF_mat_silhouette", (0.70, 0.70, 0.70), 0.8))
    s_obj.data.transform(Matrix.Translation((-DECALAGE, -DECALAGE, 0.0)))
    s_obj.data.update()

    mat = materiau(cv.MATERIAUX["sq"]["nom"], cv.MATERIAUX["sq"]["couleur"], cv.MATERIAUX["sq"]["rugosite"])
    places, o_pts, o_info = ossature(sc, Path(args.refs), args.torse, mat)
    cams = mise_en_scene(sc, sommets_monde(s_obj) + o_pts)

    sortie = Path(args.sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(sortie.resolve()), compress=True)
    rapport = {
        "blender": bpy.app.version_string,
        "fichier": sortie.name,
        "silhouette": s_info,
        "mesures_silhouette_cm": {k: (None if v is None else round(v, 4)) for k, v in m["mesures"].items()},
        "methodes_silhouette": sil.METHODES,
        "details_silhouette": m["details"],
        "ossature": o_info,
        "mesures_figurine_cm_de_figurine": {k: round(v, 4) for k, v in d13.mesures_figurine(args.torse).items()},
        "cameras": cams,
        "coques_dans_la_scene": sorted(o.name for o in bpy.data.objects
                                       if "fr3d_source" in o.keys() and d13.classer(o["fr3d_source"]) == d13.COQUE),
    }
    Path(args.mesures).parent.mkdir(parents=True, exist_ok=True)
    Path(args.mesures).write_text(json.dumps(rapport, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[exploration] silhouette {s_info['hauteur_mesuree_cm']} cm, ossature x{o_info['echelle']}, "
          f"{len(places)} pièces, {len(o_info['coques_importees_puis_supprimees'])} coques supprimées")


main()

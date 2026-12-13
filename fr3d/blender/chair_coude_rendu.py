"""FR3DV2-24, § 9.5 — rendu de contrôle : le coude à une pose du balayage, SANS la couche, la peau du bras et de
l'avant-bras posée rigidement avec son os, les sommets croisés en couleur (lus dans les résultats de la passe, jamais
recalculés). Rouge : chair contre chair ; bleu : chair contre os ; violet : les deux. Matière à moitié transparente (Cycles
CPU, 16 échantillons) pour voir les parties enfouies.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/chair_coude_rendu.py -- \
        --sortie <dossier de la passe> --pose b_+1450 --png <fichier sans extension>
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

from fr3d.blender import chair_coude as ch  # noqa: E402
from fr3d.checks import chair_coude as cc  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402

# alpha = opacité : la chair non croisée est translucide (0,25), les zones croisées opaques
COULEURS = {"bras": (0.55, 0.55, 0.55, 0.25), "avant_bras": (0.85, 0.65, 0.40, 0.25), "cc": (0.90, 0.02, 0.02, 1),
            "os": (0.02, 0.20, 0.95, 1), "les_deux": (0.60, 0.0, 0.75, 1)}


def materiau():
    """Couleur par sommet (attribut « c »), à moitié transparente : les zones croisées, enfouies dans l'autre chair,
    restent visibles."""
    m = bpy.data.materials.get("chair") or bpy.data.materials.new("chair")
    if m.use_nodes and "Attribut" in m.node_tree.nodes:
        return m
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    att = nt.nodes.new("ShaderNodeAttribute")
    att.name = "Attribut"
    att.attribute_name = "c"
    dif = nt.nodes.new("ShaderNodeBsdfDiffuse")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs[1].default_value = 0.15
    add = nt.nodes.new("ShaderNodeAddShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    inv = nt.nodes.new("ShaderNodeMath")
    inv.operation = "SUBTRACT"
    inv.inputs[0].default_value = 1.0
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(att.outputs["Color"], dif.inputs["Color"])
    nt.links.new(att.outputs["Color"], em.inputs["Color"])
    nt.links.new(dif.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(att.outputs["Alpha"], inv.inputs[1])
    nt.links.new(inv.outputs[0], mix.inputs[0])
    nt.links.new(add.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:]
    p = argparse.ArgumentParser()
    p.add_argument("--sortie", required=True)
    p.add_argument("--pose", required=True)
    p.add_argument("--png", required=True)
    return p.parse_args(argv)


def main():
    a = arguments()
    sortie = Path(a.sortie)
    prep = json.loads((sortie / "prep.json").read_text(encoding="utf-8"))
    res = json.loads((sortie / "resultats" / f"{a.pose}.json").read_text(encoding="utf-8"))
    tab = np.load(sortie / "resultats" / f"{a.pose}.npz")
    ev = ch.charger_scene_ref(sortie)
    g = np.load(sortie / "grille.npz")
    lo, h, shape = g["lo"], float(g["h"]), g["shape"]
    m = np.load(sortie / "scene_ref.npz")
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    # la même peau que la passe (même remaillage, même ordre), étiquetée comme dans prep
    co, tri = ch.remaillage(m["co_sil"], m["tri_sil"], ev.sil, prep["pas_peau_cm"])
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    dans = np.all((co >= lo) & (co <= lo + (shape - 1) * h), axis=1)
    idx = np.nonzero(dans)[0]
    co_b = np.array([tuple(ev.sil.find_nearest(tuple(v))[0]) for v in co[idx].tolist()])
    s_p, di, dh, _ = ev.evaluer(co_b)
    cin = ce.Cinematique(ce.ddl_depuis_artefacts(RACINE))
    q = res["q"]
    pts_monde = []
    for grp in ch.GROUPES:
        mg = (dh[grp] - di[grp]) > 0
        if int(mg.sum()) != prep[f"peau_{grp}"]["sommets"]:
            raise SystemExit(f"peau {grp} : {int(mg.sum())} sommets ≠ {prep[f'peau_{grp}']['sommets']} de la passe")
        autre = ch.AUTRE[grp]
        n = int(mg.sum())
        p_cc = tab[f"prof_{grp}_dans_{autre}"][:n] > cc.TOL_CM
        p_os = tab[f"os_{grp}_dans_{autre}"][:n] > cc.TOL_CM
        glob = np.full(len(co), -1)
        glob[idx[mg]] = np.arange(n)
        t_ok = tri[np.all(glob[tri] >= 0, axis=1)]
        T = np.array(cin.monde(ch.REPERE[grp], q), float) @ cc.inv(np.array(cin.monde(ch.REPERE[grp], prep["q_ref"])))
        V = cc.appliquer(T, co_b[mg])
        pts_monde.append(V)
        me = bpy.data.meshes.new(grp)
        me.from_pydata(V.tolist(), [], glob[t_ok].tolist())
        me.update()
        attr = me.color_attributes.new("c", "FLOAT_COLOR", "POINT")
        col = np.tile(COULEURS[grp], (n, 1))
        col[p_cc] = COULEURS["cc"]
        col[p_os] = COULEURS["os"]
        col[p_cc & p_os] = COULEURS["les_deux"]
        attr.data.foreach_set("color", col.ravel())
        ob = bpy.data.objects.new(grp, me)
        ob.data.materials.append(materiau())
        bpy.context.scene.collection.objects.link(ob)
    P = np.concatenate(pts_monde)
    centre = P.mean(0)
    sc = bpy.context.scene
    # Cycles CPU (le serveur n'a pas d'OpenGL : Workbench plante), 16 échantillons, fond blanc, lumière d'ambiance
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
    for nom, direction in (("laterale", Vector((1, 0, 0))), ("anterieure", Vector((0, -1, 0)))):
        cam_d = bpy.data.cameras.new(nom)
        cam_d.type = "ORTHO"
        cam_d.ortho_scale = 2.1 * rayon
        cam = bpy.data.objects.new(nom, cam_d)
        sc.collection.objects.link(cam)
        cam.location = Vector(centre.tolist()) + direction * 200
        cam.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
        sc.camera = cam
        sc.render.filepath = f"{a.png}_{nom}.png"
        bpy.ops.render.render(write_still=True)
        print(f"rendu : {sc.render.filepath}", flush=True)


if __name__ == "__main__":
    main()

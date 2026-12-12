"""FR3DV2-27 § 34.5 — planche finale (clôture). Copie de `planche_s32.py` (branche d'exploration, outil seul) plus
le GABARIT : la main au repos vue de la paume (C, MCP 2, bout de l'index lus dans le JSON). Repris du § 32.5 : pose 1
(pulpe au pli de la MCP de l'index), pose 2 (pulpe du pouce / pulpe de l'annulaire), poing — de face et de trois-quarts, vue
large (main entière, poignet B4, début d'avant-bras), 40 px/cm. Dérivé de `planche_s31.py` (§ 31.7) ; différence :
le POING est rendu SUR LE MODÈLE À ÉVENTAIL (k = 31°, MC1 48 / 39, pivot à l'amplitude figée, arche engagée — le
modèle que `test_poing_sans_croisement_annulaire_auriculaire` contrôle), plus sur B5 seul. Les poses sont LUES dans
le JSON de `fr3d/checks/planche_s32_mesures.py` ; base de la CMC 1 relue (écart > 1e-3 cm -> vue refusée).

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/planche_s34.py -- \\
        --racine <arbre> --mesures <json> --etat s34 --dossier <dossier> [--echantillons 32]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    a = argparse.ArgumentParser()
    a.add_argument("--racine", required=True)
    a.add_argument("--mesures", required=True)
    a.add_argument("--etat", required=True, choices=("s34",))
    a.add_argument("--dossier", required=True)
    a.add_argument("--echantillons", type=int, default=32)
    return a.parse_args(argv)


ARGS = arguments()
sys.path.insert(0, str(Path(ARGS.racine).resolve()))

import bpy  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

from fr3d.articulations import b4_poignet as B4  # noqa: E402
from fr3d.articulations import b5_main as B5  # noqa: E402
from fr3d.checks import arche_flexion as A  # noqa: E402

COTE = "L"
PX_PAR_CM = 40.0
BORD_CM = 0.8
TROIS_QUARTS_DEG = 45.0
VUES = ("face", "trois_quarts")
GESTES = ("gabarit", "pose1", "pose2", "poing")
VISE = {"gabarit": "index", "pose1": "index", "pose2": "annulaire", "poing": None}
COULEURS = {"pouce": (0.95, 0.45, 0.10), "thenar": (0.98, 0.70, 0.45), "vise": (0.10, 0.35, 0.85),
            "doigt": (0.30, 0.31, 0.34), "paume": (0.80, 0.74, 0.55), "poignet": (0.52, 0.54, 0.57),
            "main": (0.62, 0.62, 0.60)}


def V(t) -> Vector:
    return Vector((float(t[0]), float(t[1]), float(t[2])))


def axes():
    r = B5.repere()
    u = V(r["u"]).normalized()
    w = V(r["w"])
    w = (w - w.dot(u) * u).normalized()
    v = V(r["v"])
    v = (v - v.dot(u) * u - v.dot(w) * w).normalized()
    return u, v, w


def vue(nom: str):
    u, v, w = axes()
    Z = w if nom == "face" else (w * math.cos(math.radians(TROIS_QUARTS_DEG))
                                 - v * math.sin(math.radians(TROIS_QUARTS_DEG))).normalized()
    return u.cross(Z).normalized(), u, Z


def classe(nom: str, os_: str, vise: str | None) -> str:
    b = nom.replace("FR2_sq_main_", "").replace(".L", "")
    if b == "paume_thenar":
        return "thenar"
    if "pouce" in os_:
        return "pouce"
    if vise and f"_os_{vise}_" in os_:
        return "vise"
    if any(f"_os_{d}_" in os_ for d in B5.DOIGTS):
        return "doigt"
    return "paume" if b.startswith("paume") else "main"


def materiau(nom, rgb):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1.0)
    b.inputs["Roughness"].default_value = 0.55
    return m


def monter(posees, mats):
    coll = bpy.data.collections.get("MAIN")
    if coll:
        for o in list(coll.objects):
            me = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            if me is not None and me.users == 0:
                bpy.data.meshes.remove(me)
    else:
        coll = bpy.data.collections.new("MAIN")
        bpy.context.scene.collection.children.link(coll)
    for nom, cl, m in posees:
        me = bpy.data.meshes.new(nom)
        me.from_pydata([tuple(q) for q in m.sommets], [], [tuple(f) for f in m.faces])
        me.update()
        me.materials.append(mats[cl])
        o = bpy.data.objects.new(nom, me)
        coll.objects.link(o)


def scene_vide(a):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = a.echantillons
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("MONDE")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.93, 0.93, 0.95, 1.0)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    sc.world = w
    for nom, force in (("CLE", 2.6), ("CONTRE", 0.6)):
        L = bpy.data.lights.new(nom, "SUN")
        L.energy = force
        L.angle = math.radians(8)
        sc.collection.objects.link(bpy.data.objects.new(nom, L))
    cam = bpy.data.objects.new("CAMERA", bpy.data.cameras.new("CAMERA"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    return sc, cam


def cadre(points, X, Y):
    xs = [q.dot(X) for q in points]
    ys = [q.dot(Y) for q in points]
    x0, x1, y0, y1 = min(xs) - BORD_CM, max(xs) + BORD_CM, min(ys) - BORD_CM, max(ys) + BORD_CM
    return ((x0 + x1) / 2, (y0 + y1) / 2), (x1 - x0, y1 - y0)


def poser_camera(sc, cam, X, Y, Z, centre, taille, ancre: Vector):
    w_px, h_px = int(round(taille[0] * PX_PAR_CM)), int(round(taille[1] * PX_PAR_CM))
    sc.render.resolution_x, sc.render.resolution_y = w_px, h_px
    P = centre[0] * X + centre[1] * Y + (ancre.dot(Z) + 60.0) * Z
    R = Matrix((X, Y, Z)).transposed()
    cam.matrix_world = Matrix.Translation(P) @ R.to_4x4()
    cam.data.type = "ORTHO"
    cam.data.sensor_fit = "VERTICAL"
    cam.data.ortho_scale = h_px / PX_PAR_CM
    cam.data.clip_start = 1.0
    cam.data.clip_end = 200.0
    bpy.data.objects["CLE"].matrix_world = (R @ Matrix.Rotation(math.radians(-25), 3, "X")
                                            @ Matrix.Rotation(math.radians(-20), 3, "Y")).to_4x4()
    bpy.data.objects["CONTRE"].matrix_world = (R @ Matrix.Rotation(math.radians(150), 3, "X")).to_4x4()
    bpy.context.view_layer.update()
    return w_px, h_px


def lire(a) -> dict:
    from fr3d.checks import eventail as E
    from fr3d.checks import mesure_eventail as ME
    M = json.loads(Path(a.mesures).read_text(encoding="utf-8"))
    out = {}
    for g in GESTES:
        s = M[g]
        pose = s["pose"]
        if g == "poing":     # § 32.5 : le modèle à éventail, celui qui est contrôlé
            k, p = E.modele_retenu()
            arche = A.configurations()[ME.ARCHE]
            E.installer(k, ME.amplitude_figee(1.0), arche)
            try:
                brut = E.pieces_posees(pose, arche, p, COTE)
                T = B5.transformations(pose, p, COTE)
                C = list(T["pouce_mc"].point(B5.local(p.cmc)))
            finally:
                E.desinstaller()
        else:
            p = B5.PARAMS
            brut = A.pieces_posees(pose, {}, p, COTE)
            T = B5.transformations(pose, p, COTE)
            C = list(T["pouce_mc"].point(B5.local(p.cmc)))
        posees = [(n, classe(n, o, VISE[g]), mm) for n, o, mm in brut]
        ecart = max(abs(x - y) for x, y in zip(C, s["centres"]["C"]))
        out[g] = {"posees": posees + [(x.nom, "poignet", x.maillage) for x in B4.pieces(COTE)],
                  "points": {"cible": s["cible_monde"], **s["centres"],
                             **({"mcp2": s["mcp2"], "bout_index": s["bout_index"]} if g == "gabarit" else {})},
                  "refus": None if ecart <= 1e-3 else f"base de la CMC relue à {ecart:.6f} cm de la mesure"}
    return {"sha": M["racine_sha"], "gestes": out}


def main():
    a = ARGS
    t0 = time.time()
    dossier = Path(a.dossier).resolve()
    dossier.mkdir(parents=True, exist_ok=True)
    sc, cam = scene_vide(a)
    mats = {k: materiau(f"MAT_{k}", c) for k, c in COULEURS.items()}
    lu = lire(a)
    ancre = V(B5.repere()["W"])
    pts = [V(q) for o in lu["gestes"].values() for _, _, m in o["posees"] for q in m.sommets]
    cadres = {v_: cadre(pts, *vue(v_)[:2]) for v_ in VUES}
    rapport = {"etat": a.etat, "sha": lu["sha"], "blender": bpy.app.version_string, "px_par_cm": PX_PAR_CM,
               "echantillons": a.echantillons, "images": {}}
    for g, o in lu["gestes"].items():
        for v_ in VUES:
            nom = f"{a.etat}_{g}_{v_}"
            if o["refus"]:
                rapport["images"][nom] = {"rendu": False, "raison": o["refus"]}
                continue
            monter(o["posees"], mats)
            w_px, h_px = poser_camera(sc, cam, *vue(v_), *cadres[v_], ancre)
            px = {}
            for k, q in o["points"].items():
                c = world_to_camera_view(sc, cam, V(q))
                px[k] = [round(c.x * w_px, 1), round((1.0 - c.y) * h_px, 1)]
            f = dossier / f"{nom}.png"
            sc.render.filepath = str(f)
            bpy.ops.render.render(write_still=True)
            rapport["images"][nom] = {"rendu": True, "fichier": f.name, "geste": g, "vue": v_,
                                      "resolution": [w_px, h_px], "points_px": px}
            print(f"[planche] {f.name} écrit", flush=True)
    rapport["duree_totale_s"] = round(time.time() - t0, 1)
    (dossier / f"planche_s34_{a.etat}.json").write_text(json.dumps(rapport, indent=1, ensure_ascii=False),
                                                        encoding="utf-8")


if __name__ == "__main__":
    main()

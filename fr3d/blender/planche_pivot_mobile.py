"""FR3DV2-27 § 20.5 — planche pour Tony : pivot FIXE (= 306772b) et pivot MOBILE (translation du repère complet de la
CMC, HYPOTHÈSE) côte à côte, trois oppositions (index, annulaire, auriculaire), deux vues chacune (de face = vue de la
paume ; de trois-quarts), main entière avec poignet B4 et début d'avant-bras. RENDU SEUL : aucune pièce, aucun
paramètre, aucune butée de B5 n'est modifié ; aucun build.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/planche_pivot_mobile.py -- \
        --dossier <dossier> [--echantillons 32]

Poses LUES dans `fr3d/articulations/mesures_pivot_mobile.json` (× 1,0 ; configurations `pivot_fixe` et
`pivot_mobile`), jamais recalculées. Pièces posées par `pivot_mobile.pieces_posees` (arche engagée du § 18.2, pivot
installé dans le processus, axe et bras de CMC sur le repère translaté) — la pose est relue : la base du 1ᵉʳ
métacarpien recalculée est comparée à l'artefact, écart > 2e-4 cm -> la vue est refusée, la raison écrite.

Une caméra par direction pour les six images (même cadre, même échelle, `PX_PAR_CM`). La base du pouce (C emporté par
`pouce_mc`) est projetée dans chaque image : sa position en pixels est écrite dans `planche_pivot_mobile.json`, le
cercle est tracé par `legendes_pivot_mobile.py` (Python système, Pillow), qui écrit aussi toutes les étiquettes dans la
marge grise.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import bpy  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

from fr3d.articulations import b4_poignet as B4  # noqa: E402
from fr3d.articulations import b5_main as B5  # noqa: E402
from fr3d.checks import arche_flexion as A  # noqa: E402
from fr3d.checks import mesure_pivot_mobile as MP  # noqa: E402
from fr3d.checks import pivot_mobile as PM  # noqa: E402

COTE = "L"
FACTEUR = 1.0
PX_PAR_CM = 40.0
BORD_CM = 0.8
TROIS_QUARTS_DEG = 45.0      # la vue de trois-quarts : la vue de face tournée de 45° autour de u, vers le pouce (−v)
CONFIGS = ("pivot_fixe", "pivot_mobile")
DOIGTS = ("index", "annulaire", "auriculaire")
VUES = ("face", "trois_quarts")
COULEURS = {"paume_rigide": (0.80, 0.74, 0.55), "doigt": (0.30, 0.31, 0.34), "rayon_arche": (0.42, 0.36, 0.55),
            "pouce": (0.95, 0.45, 0.10), "vise": (0.10, 0.35, 0.85), "repere_cmc": (0.15, 0.55, 0.35),
            "poignet": (0.52, 0.54, 0.57), "main": (0.62, 0.62, 0.60)}


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    a = argparse.ArgumentParser()
    a.add_argument("--dossier", required=True)
    a.add_argument("--echantillons", type=int, default=32)
    # § 22.6 : les colonnes (configurations de `pivot_mobile.configurations`) ; défaut : la planche du § 20.5
    a.add_argument("--configs", default=",".join(CONFIGS))
    a.add_argument("--rapport", default="planche_pivot_mobile.json")
    return a.parse_args(argv)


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
    """(X, Y, Z) de la caméra, Z vers la caméra, X = Y × Z ; Y = u (doigts vers le haut)."""
    u, v, w = axes()
    if nom == "face":
        Z = w
    elif nom == "trois_quarts":
        a = math.radians(TROIS_QUARTS_DEG)
        Z = (w * math.cos(a) - v * math.sin(a)).normalized()
    else:
        raise ValueError(nom)
    return u.cross(Z).normalized(), u, Z


def classe(nom: str, os_: str, vise: str) -> str:
    if PM.REPERE_CMC in os_:
        return "repere_cmc"
    if "pouce" in os_:
        return "pouce"
    doigt = next((d for d in B5.DOIGTS if f"_os_{d}_" in os_), None)
    if doigt == vise:
        return "vise"
    if "_mc_arche" in os_ or doigt in A.RAYONS:
        return "rayon_arche"
    if doigt:
        return "doigt"
    return "paume_rigide" if "_main_paume" in nom else "main"


def lire(p, configs=CONFIGS) -> dict:
    m = json.loads(MP.SORTIE.read_text(encoding="utf-8"))
    arche = A.configurations()[MP.ARCHE]
    out = {}
    for conf in configs:
        amp = PM.configurations(p)[conf]
        for d in DOIGTS:
            s = m["oppositions"][conf][d][f"x{FACTEUR}"]
            pose = MP.pose_de({**s, "doigt": d})
            PM.installer(amp, arche)
            try:
                base = PM.base_mc1(pose, p)
                C = B5.transformations(pose, p, COTE)["pouce_mc"].point(B5.local(p.cmc))
                posees = [(n, classe(n, o, d), mm) for n, o, mm in PM.pieces_posees(pose, arche, p, COTE)]
            finally:
                PM.desinstaller()
            ecart = max(abs(a - b) for a, b in zip(base, s["base"]["base_uvw_cm"]))
            out[(conf, d)] = {"pose": pose, "posees": posees + [(x.nom, "poignet", x.maillage) for x in B4.pieces(COTE)],
                              "base_monde": list(C), "residu_cm": s["residu_cm"], "exacte": s["exacte"],
                              "face_a_face_deg": s["face_a_face_deg"],
                              "angles": [s["cmc_flexion_deg"], s["cmc_abduction_deg"]],
                              "ecart_relecture_base_cm": round(ecart, 6),
                              "refus": None if ecart <= 2e-4 else f"base relue à {ecart:.6f} cm de l'artefact"}
    return {"b5_au_commit_artefact": m["b5_au_commit"], "amplitudes_cm": m["pivot"]["amplitudes_cm"],
            "composante_w_cm": m["pivot"]["composante_w_cm"], "phi_plafond_deg": m["pivot"]["phi_plafond_deg"],
            "poses": out}


# ------------------------------------------------------------------------------------------------ Blender
def materiau(nom, rgb):
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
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


def main():
    a = arguments()
    t0 = time.time()
    dossier = Path(a.dossier).resolve()
    dossier.mkdir(parents=True, exist_ok=True)
    sc, cam = scene_vide(a)
    mats = {k: materiau(f"MAT_{k}", c) for k, c in COULEURS.items()}
    p = B5.avec_longueur(B5.PARAMS.longueur_main * FACTEUR)
    assert p == B5.PARAMS
    configs = tuple(a.configs.split(","))
    lu = lire(p, configs)
    ancre = V(B5.repere()["W"])
    # § 22.6 : l'axe du 2ᵉ métacarpien (droite de `pivot_mobile.axe_mc2`, plan de la paume w = 0), deux points loin
    # l'un de l'autre, projetés dans les vues de face par la même caméra : le trait fin est tracé par les légendes
    (u0, v0), (du, dv) = PM.axe_mc2(p)
    axe_monde = [V(B5.local((u0 + t * du, v0 + t * dv, 0.0))) for t in (-40.0, 10.0)]
    pts = [V(q) for o in lu["poses"].values() for _, _, m in o["posees"] for q in m.sommets]
    cadres = {v_: cadre(pts, *vue(v_)[:2]) for v_ in VUES}
    rapport = {"ticket": "FR3DV2-27", "section": "docs/FR3DV2-27-arche-palmaire-methode.md § 20.5",
               "script": "fr3d/blender/planche_pivot_mobile.py", "blender": bpy.app.version_string,
               "nature": "rendu seul ; B5 non modifiée ; poses lues dans mesures_pivot_mobile.json",
               "facteur_longueur": FACTEUR, "px_par_cm": PX_PAR_CM, "echantillons": a.echantillons,
               "trois_quarts_deg": TROIS_QUARTS_DEG, "b5_au_commit_artefact": lu["b5_au_commit_artefact"],
               "amplitudes_cm": lu["amplitudes_cm"], "composante_w_cm": lu["composante_w_cm"],
               "phi_plafond_deg": lu["phi_plafond_deg"], "configs": list(configs),
               "cadres": {k: {"centre": list(c), "taille_cm": list(t)} for k, (c, t) in cadres.items()},
               "images": {}}
    for (conf, d), o in lu["poses"].items():
        for v_ in VUES:
            nom = f"{conf}_{d}_{v_}"
            if o["refus"]:
                rapport["images"][nom] = {"rendu": False, "raison": o["refus"]}
                continue
            ti = time.time()
            monter(o["posees"], mats)
            w_px, h_px = poser_camera(sc, cam, *vue(v_), *cadres[v_], ancre)
            q = world_to_camera_view(sc, cam, V(o["base_monde"]))
            f = dossier / f"{nom}.png"
            sc.render.filepath = str(f)
            bpy.ops.render.render(write_still=True)
            rapport["images"][nom] = {"rendu": True, "fichier": f.name, "config": conf, "doigt": d, "vue": v_,
                                      "resolution": [w_px, h_px],
                                      "base_pouce_px": [round(q.x * w_px, 1), round((1.0 - q.y) * h_px, 1)],
                                      "axe_mc2_px": [[round(z.x * w_px, 1), round((1.0 - z.y) * h_px, 1)]
                                                     for z in (world_to_camera_view(sc, cam, x) for x in axe_monde)],
                                      "residu_cm": o["residu_cm"], "exacte": o["exacte"],
                                      "face_a_face_deg": o["face_a_face_deg"], "cmc_deg": o["angles"],
                                      "ecart_relecture_base_cm": o["ecart_relecture_base_cm"],
                                      "duree_s": round(time.time() - ti, 1)}
            rapport["duree_totale_s"] = round(time.time() - t0, 1)
            (dossier / a.rapport).write_text(json.dumps(rapport, indent=1, ensure_ascii=False),
                                                               encoding="utf-8")
            print(f"[planche] {f.name} écrit ({rapport['images'][nom]['duree_s']} s)", flush=True)
    rapport["duree_totale_s"] = round(time.time() - t0, 1)
    (dossier / a.rapport).write_text(json.dumps(rapport, indent=1, ensure_ascii=False),
                                                       encoding="utf-8")


if __name__ == "__main__":
    main()

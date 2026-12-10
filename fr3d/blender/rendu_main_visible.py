"""FR3DV2-27 — rendre la main B5 VISIBLE (rendu seul, purement additif : aucune pièce, aucun paramètre, aucune butée,
aucun marqueur, aucune enveloppe n'est touché ; aucun build).

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/rendu_main_visible.py -- \
        --dossier <dossier> [--echantillons 64] [--largeur 1200 --hauteur 1500] [--seulement nom1,nom2]

La main GAUCHE de B5, seule (ni corps, ni poignet B4), à la longueur publiée (× 1,0) :
- repos : `B5.transformations(None)` (la main au repos, source unique) — paume, dos, côté radial (pouce) ;
- oppositions : la pose est LUE dans les artefacts publiés (`mesures_arche_m1.json` pour l'index, la pince ;
  `mesures_arche_m0.json` pour l'annulaire et l'auriculaire), jamais recalculée par un solveur. Le résidu est relu par
  `cm._residu` sur la pose lue et comparé à l'artefact (écart > 1e-4 cm : la vue est refusée, la raison écrite).

Échelle : UNE échelle orthographique pour toutes les images (repos et oppositions), avec la même caméra (même centre,
même direction) pour toutes les oppositions d'une direction : l'os `main` ne bouge pas d'une pose à l'autre, donc
un doigt qui n'atteint pas se voit comme un écart, jamais comme un cadrage différent.

Couleurs : paume gris clair, doigts gris, pouce orange, doigt visé bleu. Trait rouge : du centre du bout du pouce au
point où il devrait être (devant le bout du doigt visé, à r_doigt + r_pouce + 0,05 cm) — sa longueur EST le résidu.

Chaque image est écrite dès qu'elle est rendue ; `rendu_main_visible.json` (poses, résidus relus, échelles, durées)
est réécrit après chaque image. Légendes : fr3d/blender/legendes_main_visible.py (Python système, Pillow).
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
from mathutils import Matrix, Vector  # noqa: E402

from fr3d.articulations import b5_main as B5  # noqa: E402
from fr3d.checks import main as cm  # noqa: E402

COTE = "L"
FACTEUR = 1.0
MARGE = 1.10
ART = {"m0": RACINE / "fr3d/articulations/mesures_arche_m0.json",
       "m1": RACINE / "fr3d/articulations/mesures_arche_m1.json"}
OPPOSITIONS = (("opposition_index", "index", "m1"), ("opposition_annulaire", "annulaire", "m0"),
               ("opposition_auriculaire", "auriculaire", "m0"))
COULEURS = {"paume": (0.62, 0.62, 0.60), "doigt": (0.30, 0.31, 0.34), "pouce": (0.95, 0.45, 0.10),
            "vise": (0.10, 0.35, 0.85), "trait": (0.90, 0.05, 0.05)}


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    a = argparse.ArgumentParser()
    a.add_argument("--dossier", required=True)
    a.add_argument("--echantillons", type=int, default=64)
    a.add_argument("--largeur", type=int, default=1200)
    a.add_argument("--hauteur", type=int, default=1500)
    a.add_argument("--seulement", default=None)
    return a.parse_args(argv)


def V(t) -> Vector:
    return Vector((float(t[0]), float(t[1]), float(t[2])))


# ------------------------------------------------------------------------------------------------ repère et vues
def axes():
    r = B5.repere()
    u = V(r["u"]).normalized()
    w = V(r["w"])
    w = (w - w.dot(u) * u).normalized()
    v = V(r["v"])
    v = (v - v.dot(u) * u - v.dot(w) * w).normalized()
    return u, v, w


def vue(nom: str):
    """(X, Y, Z) de la caméra (Z = vers la caméra) : Y = u (doigts vers le haut)."""
    u, v, w = axes()
    Z = {"paume": w, "dos": -w, "cote": -v}[nom]      # côté = radial (pouce), v est cubital
    X = u.cross(Z)
    return X.normalized(), u, Z


# ------------------------------------------------------------------------------------------------ main posée
def pieces_posees(pose, p):
    """Pièces prises par l'accesseur des scènes (`scene_epaule_poignet.pieces_b5`, base identité : la pose de main,
    repos compris, est appliquée ici par `B5.transformations`), à la longueur publiée (× 1,0 : `p` == `B5.PARAMS`)."""
    from fr3d.blender import scene_epaule_poignet as sep
    assert p == B5.PARAMS, "pieces_b5 prend les pièces à B5.PARAMS : ce rendu est à × 1,0"
    T = B5.transformations(pose, p, COTE)
    return [(x.nom, o, T[o].maillage(x.maillage)) for x, o, _ in sep.pieces_b5(COTE, au_repos=False)]


def classe(os_: str, vise: str | None) -> str:
    if os_ == "main":
        return "paume"
    if os_.startswith("pouce"):
        return "pouce"
    if vise and os_.startswith(vise + "_"):
        return "vise"
    return "doigt"


def materiau(nom, rgb):
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1.0)
    b.inputs["Roughness"].default_value = 0.55
    return m


def vider_main():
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
    return coll


def monter(posees, vise, mats):
    coll = vider_main()
    for nom, os_, m in posees:
        me = bpy.data.meshes.new(nom)
        me.from_pydata([tuple(q) for q in m.sommets], [], [tuple(f) for f in m.faces])
        me.update()
        for poly in me.polygons:
            poly.use_smooth = False
        me.materials.append(mats[classe(os_, vise)])
        o = bpy.data.objects.new(nom, me)
        coll.objects.link(o)
    return coll


def cylindre(coll, a: Vector, b: Vector, r: float, mat, nom):
    d = b - a
    L = d.length
    if L < 1e-4:
        return
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=r, depth=L, location=(a + b) / 2)
    o = bpy.context.active_object
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d.normalized())
    o.name = nom
    o.data.materials.append(mat)
    for c in list(o.users_collection):
        c.objects.unlink(o)
    coll.objects.link(o)


def sphere(coll, c: Vector, r: float, mat, nom):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=r, location=c)
    o = bpy.context.active_object
    o.name = nom
    o.data.materials.append(mat)
    for k in list(o.users_collection):
        k.objects.unlink(o)
    coll.objects.link(o)


# ------------------------------------------------------------------------------------------------ cadrage
def etendue(points, X, Y):
    xs = [q.dot(X) for q in points]
    ys = [q.dot(Y) for q in points]
    return min(xs), max(xs), min(ys), max(ys)


def cadre(liste_points, X, Y, aspect):
    """Centre (x, y) et ortho_scale qui contiennent TOUTES les listes de points (même caméra pour toutes)."""
    e = [etendue(P, X, Y) for P in liste_points]
    x0, x1 = min(q[0] for q in e), max(q[1] for q in e)
    y0, y1 = min(q[2] for q in e), max(q[3] for q in e)
    w, h = x1 - x0, y1 - y0
    echelle = max(h, w * aspect) * MARGE        # portrait : ortho_scale = la hauteur visible
    return ((x0 + x1) / 2, (y0 + y1) / 2), echelle


def poser_camera(cam, X, Y, Z, centre_xy, echelle, ancre: Vector):
    P = centre_xy[0] * X + centre_xy[1] * Y + (ancre.dot(Z) + 60.0) * Z
    R = Matrix((X, Y, Z)).transposed()
    cam.matrix_world = Matrix.Translation(P) @ R.to_4x4()
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = echelle
    cam.data.clip_start = 1.0
    cam.data.clip_end = 200.0
    # lumière clé : de face, un peu au-dessus et à gauche de la caméra ; contre-jour doux
    cle = bpy.data.objects["CLE"]
    cle.matrix_world = (R @ Matrix.Rotation(math.radians(-25), 3, "X") @ Matrix.Rotation(math.radians(-20), 3, "Y")
                        ).to_4x4()
    dos = bpy.data.objects["CONTRE"]
    dos.matrix_world = (R @ Matrix.Rotation(math.radians(150), 3, "X")).to_4x4()


# ------------------------------------------------------------------------------------------------ scène
def scene_vide(a):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = a.echantillons
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.render.resolution_x, sc.render.resolution_y = a.largeur, a.hauteur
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


# ------------------------------------------------------------------------------------------------ poses publiées
def oppositions(p):
    out = {}
    for nom, doigt, art in OPPOSITIONS:
        try:
            d = json.loads(ART[art].read_text(encoding="utf-8"))
            s = d["resultats"][doigt][f"x{FACTEUR}"]
            x = (s["t_index_deg"], s["cmc_flexion_deg"], s["cmc_abduction_deg"], s["flexion_pouce_deg"])
            res = cm._residu(x, COTE, p, doigt)
            r = math.sqrt(sum(c * c for c in res))
            ecart = abs(r - s["residu_cm"])
            q = cm.bouts(cm._pose_pince(x, doigt), COTE, p, doigt)
            cible = V(q["index"]) + V(q["dir_index"]) * (q["r_index"] + q["r_pouce"] + cm.ECART_PINCE_CM)
            out[nom] = {"doigt": doigt, "artefact": str(ART[art].relative_to(RACINE)).replace("\\", "/"),
                        "b5_au_commit_artefact": d.get("b5_au_commit"), "x": list(x),
                        "pose": cm._pose_pince(x, doigt), "residu_artefact_cm": s["residu_cm"],
                        "residu_relu_cm": round(r, 6), "ecart_relecture_cm": round(ecart, 6),
                        "face_a_face_deg": s["face_a_face_deg"], "exacte": s["exacte"],
                        "pouce": list(q["pouce"]), "cible": list(cible),
                        "refus": None if ecart <= 1e-4 else f"résidu relu {r:.6f} ≠ artefact {s['residu_cm']}"}
        except Exception as e:  # une pose qui ne se calcule pas : la vue est refusée, la raison écrite
            out[nom] = {"doigt": doigt, "refus": f"{type(e).__name__}: {e}"}
    return out


def main():
    a = arguments()
    t0 = time.time()
    dossier = Path(a.dossier).resolve()
    dossier.mkdir(parents=True, exist_ok=True)
    sc, cam = scene_vide(a)
    mats = {k: materiau(f"MAT_{k}", c) for k, c in COULEURS.items()}
    p = B5.avec_longueur(B5.PARAMS.longueur_main * FACTEUR)
    aspect = a.hauteur / a.largeur
    ancre = V(B5.repere()["W"])

    repos = pieces_posees(None, p)
    pts_repos = [V(q) for _, _, m in repos for q in m.sommets]
    opp = oppositions(p)
    posees_opp = {n: pieces_posees(o["pose"], p) for n, o in opp.items() if not o["refus"]}

    # cadres : une échelle pour les trois vues de repos ; une caméra (paume) pour toutes les oppositions
    cadres_repos = {v_: cadre([pts_repos], *vue(v_)[:2], aspect) for v_ in ("paume", "dos", "cote")}
    ech_repos = max(c[1] for c in cadres_repos.values())
    # oppositions : une caméra par direction (paume ; côté radial pour la profondeur), la même pour les trois doigts,
    # et une seule échelle pour les deux directions
    listes_opp = [[V(q) for _, _, m in P for q in m.sommets] for P in posees_opp.values()]
    cadres_opp = {v_: cadre(listes_opp, *vue(v_)[:2], aspect) for v_ in ("paume", "cote")} if listes_opp else {}
    ech_opp = max(c[1] for c in cadres_opp.values()) if cadres_opp else None
    # UNE échelle pour toutes les images (repos et oppositions) : la plus grande des deux
    ech_repos = ech_opp = max(ech_repos, ech_opp or 0.0)
    cadre_opp = (None, ech_opp) if cadres_opp else None

    images = [("poing_repos_paume", "paume", None), ("poing_repos_dos", "dos", None),
              ("poing_repos_cote", "cote", None)] + [(n, "paume", n) for n, _, _ in OPPOSITIONS] \
        + [(f"{n}_cote", "cote", n) for n, _, _ in OPPOSITIONS]
    garde = set(a.seulement.split(",")) if a.seulement else None
    rapport = {"ticket": "FR3DV2-27", "script": "fr3d/blender/rendu_main_visible.py", "blender": bpy.app.version_string,
               "nature": "rendu seul ; B5 non modifiée ; poses lues dans les artefacts publiés",
               "cote": COTE, "facteur_longueur": FACTEUR, "longueur_main_cm": p.longueur_main,
               "resolution": [a.largeur, a.hauteur], "echantillons": a.echantillons,
               "echelle_repos_cm": round(ech_repos, 4),
               "echelle_oppositions_cm": round(cadre_opp[1], 4) if cadre_opp else None,
               "px_par_cm_repos": round(a.hauteur / ech_repos, 2),
               "px_par_cm_oppositions": round(a.hauteur / cadre_opp[1], 2) if cadre_opp else None,
               "oppositions": opp, "images": {}}
    for nom, v_, cle in images:
        if garde and nom not in garde:
            continue
        ti = time.time()
        if cle is None:
            coll = monter(repos, None, mats)
            X, Y, Z = vue(v_)
            poser_camera(cam, X, Y, Z, cadres_repos[v_][0], ech_repos, ancre)
        else:
            o = opp[cle]
            if o["refus"]:
                rapport["images"][nom] = {"rendu": False, "raison": o["refus"]}
                print(f"[main_visible] {nom} REFUSÉ : {o['refus']}", flush=True)
                continue
            coll = monter(posees_opp[cle], o["doigt"], mats)
            if not o["exacte"]:
                A, B = V(o["pouce"]), V(o["cible"])
                cylindre(coll, A, B, 0.09, mats["trait"], "TRAIT_residu")
                sphere(coll, B, 0.22, mats["trait"], "CIBLE")
            poser_camera(cam, *vue(v_), cadres_opp[v_][0], ech_opp, ancre)
        f = dossier / f"{nom}.png"
        sc.render.filepath = str(f)
        bpy.ops.render.render(write_still=True)
        rapport["images"][nom] = {"rendu": True, "fichier": f.name, "vue": v_, "duree_s": round(time.time() - ti, 1)}
        rapport["duree_totale_s"] = round(time.time() - t0, 1)
        (dossier / "rendu_main_visible.json").write_text(json.dumps(rapport, indent=1, ensure_ascii=False),
                                                         encoding="utf-8")
        print(f"[main_visible] {f.name} écrit ({rapport['images'][nom]['duree_s']} s)", flush=True)
    rapport["duree_totale_s"] = round(time.time() - t0, 1)
    (dossier / "rendu_main_visible.json").write_text(json.dumps(rapport, indent=1, ensure_ascii=False),
                                                     encoding="utf-8")


if __name__ == "__main__":
    main()

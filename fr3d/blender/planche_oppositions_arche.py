"""FR3DV2-27 § 17.3 — planche des trois oppositions (pouce -> index, annulaire, auriculaire), H2 = 0° (HYPOTHÈSE),
arche engagée sur les rayons 4 et 5 (β = 90°, à la borne haute de leur domaine de recherche : Buffi 2013, 8,44° et
27,30°, marge de 5° comprise -> 3,44° et 22,30°). RENDU SEUL : aucune pièce, aucun paramètre, aucune butée de B5 n'est
modifié ; aucun build.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/planche_oppositions_arche.py -- \
        --dossier <dossier> [--echantillons 64]

Poses LUES dans `fr3d/articulations/mesures_axes_publies.json` (torsion +0, × 1,0 ; index : `sans_arche`, la pince ;
annulaire / auriculaire : `avec_arche`), jamais recalculées. Le résidu est relu (`cm._residu`, arche du doigt visé
installée comme dans la mesure) et comparé à l'artefact : écart > 1e-4 cm -> la vue est refusée, la raison écrite.

Ce qui suit son os, dans ce rendu (transformations de pièces EXISTANTES de B5, sans toucher à leur géométrie) :
- doigts, pouce : `B5.transformations` (la pose) ;
- rayons 4 et 5 : la barre `<d>_mc`, les femelles de la MCP `<d>_mcp_*` et toute la chaîne du doigt suivent la rotation
  d'arche de leur rayon (`mesure_arche.rigide_arche`, celle de la mesure) — pour le doigt visé comme pour l'autre ;
- poignet B4 et début d'avant-bras (collerettes, secteur, tourillon) : au repos, tels que B4 les pose.
Ce qui NE PEUT PAS suivre son os sans toucher la géométrie de B5 (montré, pas modifié) :
- la PAUME `FR2_sq_main_paume` est UN bloc rigide de 8 sommets sur l'os `main` : la faire suivre les métacarpiens 4 et
  5 demande de la découper par rayon ou de la déformer — une géométrie que B5 n'a pas (et que ses contrôles
  d'interpénétration ne verraient pas). Elle est rendue telle quelle, dans une couleur à part ;
- l'ÉMINENCE THÉNAR n'existe pas dans B5 (aucune pièce entre le pouce et la paume) : rien à faire suivre au 1ᵉʳ
  métacarpien.

Caméra et échelle : celles de la planche `1b35436` (`rendu_main_visible.py`) — vue de la paume (Z = w, Y = u),
83,11 px/cm, une seule caméra pour les trois oppositions ; le cadre est élargi pour la main entière avec poignet et
début d'avant-bras (même échelle, plus de pixels). Plus une vue EN BOUT DE DOIGTS (Z = u, Y = w : la paume vers le haut),
même échelle. `planche_oppositions_arche.json` : poses, résidus relus, échelles, ce qui suit et ce qui ne suit pas.
Légendes : `fr3d/blender/legendes_oppositions_arche.py` (Python système, Pillow), dans la marge grise.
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

from fr3d.articulations import b4_poignet as B4  # noqa: E402
from fr3d.articulations import b5_main as B5  # noqa: E402
from fr3d.checks import main as cm  # noqa: E402
from fr3d.checks import mesure_arche as ma  # noqa: E402

COTE = "L"
FACTEUR = 1.0
TORSION = "+0"
PX_PAR_CM = 83.11          # l'échelle de la planche 1b35436 (rendu_main_visible.json : px_par_cm_oppositions)
BORD_CM = 0.8              # air autour du modèle, de chaque côté
ART = RACINE / "fr3d/articulations/mesures_axes_publies.json"
OPPOSITIONS = (("index", "sans_arche"), ("annulaire", "avec_arche"), ("auriculaire", "avec_arche"))
RAYONS_ARCHE = ("annulaire", "auriculaire")
COULEURS = {"paume_rigide": (0.80, 0.74, 0.55), "doigt": (0.30, 0.31, 0.34), "rayon_arche": (0.42, 0.36, 0.55),
            "pouce": (0.95, 0.45, 0.10), "vise": (0.10, 0.35, 0.85), "trait": (0.90, 0.05, 0.05),
            "poignet": (0.52, 0.54, 0.57), "main": (0.62, 0.62, 0.60)}


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    a = argparse.ArgumentParser()
    a.add_argument("--dossier", required=True)
    a.add_argument("--echantillons", type=int, default=64)
    a.add_argument("--seulement", default=None)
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
    """(X, Y, Z) de la caméra, Z vers la caméra, X = Y × Z."""
    u, v, w = axes()
    if nom == "paume":                     # celle de 1b35436 : Y = u (doigts vers le haut), Z = w
        return u.cross(w).normalized(), u, w
    if nom == "bout":                      # en bout de doigts : Z = u (caméra devant les bouts), Y = w (paume en haut)
        return w.cross(u).normalized(), w, u
    raise ValueError(nom)


# ------------------------------------------------------------------------------------------------ poses et arche
def angles_arche() -> dict:
    """Angle d'arche posé de chaque rayon : borne haute du domaine de recherche (butée de Buffi − marge)."""
    return {d: cm.bornes_arche({d: ma.BUTEES_ARCHE_BUFFI_DEG[d]})[d][1] for d in RAYONS_ARCHE}


def lire_poses(p) -> dict:
    d = json.loads(ART.read_text(encoding="utf-8"))
    arche = angles_arche()
    out = {}
    for doigt, cas in OPPOSITIONS:
        s = d["resultats"][TORSION][cas][doigt][f"x{FACTEUR}"]
        x = (s["t_index_deg"], s["cmc_flexion_deg"], s["cmc_abduction_deg"], s["flexion_pouce_deg"])
        if cas == "avec_arche":
            ma.installer_arche(doigt, ma.BETA_COMBINEE_DEG, arche[doigt], "buchholz")
        else:
            ma.installer_arche(None)
        res = cm._residu(x, COTE, p, doigt)
        q = cm.bouts(cm._pose_pince(x, doigt), COTE, p, doigt)
        ma.installer_arche(None)
        r = math.sqrt(sum(c * c for c in res))
        ecart = abs(r - s["residu_cm"])
        cible = V(q["index"]) + V(q["dir_index"]) * (q["r_index"] + q["r_pouce"] + cm.ECART_PINCE_CM)
        out[doigt] = {"cas_mesure": cas, "x": list(x), "pose": cm._pose_pince(x, doigt),
                      "residu_artefact_cm": s["residu_cm"], "residu_relu_cm": round(r, 6),
                      "ecart_relecture_cm": round(ecart, 6), "exacte": s["exacte"],
                      "face_a_face_deg": s["face_a_face_deg"], "arche_posee_deg_mesure": s["arche_posee_deg"],
                      "pouce": list(q["pouce"]), "cible": list(cible),
                      "refus": None if ecart <= 1e-4 else f"résidu relu {r:.6f} ≠ artefact {s['residu_cm']}"}
    return {"b5_au_commit_artefact": d.get("b5_au_commit"), "arche_deg": arche, "oppositions": out}


def pieces_posees(pose, p, arche: dict, vise: str | None):
    """[(nom, classe, maillage)] : B5 posée (pièces existantes, géométrie inchangée), arche des rayons 4 et 5 portée
    par leurs pièces existantes ; B4 au repos."""
    T = ma._ORIGINAL(pose, p, COTE)
    R = {d: ma.rigide_arche(d, ma.BETA_COMBINEE_DEG, a, "buchholz", p) for d, a in arche.items()}
    out = []
    for x in B5.pieces(COTE, p):
        o = B5.os_de_piece(x)
        brut = x.nom.split("_sq_main_")[1][:-2] if "_sq_main_" in x.nom else x.nom
        if o == "main":
            rayon = next((d for d in R if brut == f"{d}_mc" or brut.startswith(f"{d}_mcp_")), None)
            if rayon:
                out.append((x.nom, "vise" if rayon == vise else "rayon_arche", R[rayon].maillage(x.maillage)))
            else:
                out.append((x.nom, "paume_rigide" if brut == "paume" else "main", T[o].maillage(x.maillage)))
            continue
        doigt = next((d for d in B5.DOIGTS if o.startswith(d + "_")), None)
        m = T[o].maillage(x.maillage)
        if doigt in R:
            m = R[doigt].maillage(m)
        cl = "pouce" if o.startswith("pouce") else ("vise" if doigt == vise else
                                                     ("rayon_arche" if doigt in R else "doigt"))
        out.append((x.nom, cl, m))
    for x in B4.pieces(COTE):
        out.append((x.nom, "poignet", x.maillage))
    return out


# ------------------------------------------------------------------------------------------------ Blender
def materiau(nom, rgb):
    m = bpy.data.materials.get(nom) or bpy.data.materials.new(nom)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1.0)
    b.inputs["Roughness"].default_value = 0.55
    return m


def vider():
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


def monter(posees, mats):
    coll = vider()
    for nom, cl, m in posees:
        me = bpy.data.meshes.new(nom)
        me.from_pydata([tuple(q) for q in m.sommets], [], [tuple(f) for f in m.faces])
        me.update()
        me.materials.append(mats[cl])
        o = bpy.data.objects.new(nom, me)
        coll.objects.link(o)
    return coll


def cylindre(coll, a: Vector, b: Vector, r: float, mat, nom):
    d = b - a
    if d.length < 1e-4:
        return
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=r, depth=d.length, location=(a + b) / 2)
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


def cadre(listes, X, Y):
    xs = [q.dot(X) for P in listes for q in P]
    ys = [q.dot(Y) for P in listes for q in P]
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
    cam.data.ortho_scale = h_px / PX_PAR_CM          # ortho_scale = la hauteur visible : px / cm identique
    cam.data.clip_start = 1.0
    cam.data.clip_end = 200.0
    bpy.data.objects["CLE"].matrix_world = (R @ Matrix.Rotation(math.radians(-25), 3, "X")
                                            @ Matrix.Rotation(math.radians(-20), 3, "Y")).to_4x4()
    bpy.data.objects["CONTRE"].matrix_world = (R @ Matrix.Rotation(math.radians(150), 3, "X")).to_4x4()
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
    lu = lire_poses(p)
    ancre = V(B5.repere()["W"])
    posees = {d: pieces_posees(o["pose"], p, lu["arche_deg"], d) for d, o in lu["oppositions"].items()
              if not o["refus"]}
    pts = [[V(q) for _, _, m in P for q in m.sommets] for P in posees.values()]
    cadres = {v_: cadre(pts, *vue(v_)[:2]) for v_ in ("paume", "bout")}     # une caméra par direction, pour les trois
    rapport = {"ticket": "FR3DV2-27", "section": "docs/FR3DV2-27-arche-palmaire-methode.md § 17.3",
               "script": "fr3d/blender/planche_oppositions_arche.py", "blender": bpy.app.version_string,
               "nature": "rendu seul ; B5 non modifiée ; poses lues dans mesures_axes_publies.json",
               "h2_trapeze_torsion_deg": 0.0, "h2": "hypothèse", "facteur_longueur": FACTEUR,
               "px_par_cm": PX_PAR_CM, "echantillons": a.echantillons, **lu,
               "suit_son_os": ["doigts et pouce (B5.transformations)",
                               "rayons 4 et 5 : barre <d>_mc, femelles <d>_mcp_*, chaîne du doigt (rotation d'arche)",
                               "poignet B4 et début d'avant-bras, au repos"],
               "ne_suit_pas": {"FR2_sq_main_paume": "un bloc rigide de 8 sommets sur l'os main : suivre MC4 / MC5 "
                                                    "demande de le découper ou de le déformer (géométrie de B5)",
                               "eminence_thenar": "absente de B5 : aucune pièce à faire suivre au 1er métacarpien"},
               "cadres": {k: {"centre": list(c), "taille_cm": list(t)} for k, (c, t) in cadres.items()},
               "images": {}}
    garde = set(a.seulement.split(",")) if a.seulement else None
    for doigt, o in lu["oppositions"].items():
        for v_ in ("paume", "bout"):
            nom = f"opposition_{doigt}_{v_}"
            if garde and nom not in garde:
                continue
            if o["refus"]:
                rapport["images"][nom] = {"rendu": False, "raison": o["refus"]}
                continue
            ti = time.time()
            coll = monter(posees[doigt], mats)
            if not o["exacte"]:
                A, B = V(o["pouce"]), V(o["cible"])
                cylindre(coll, A, B, 0.09, mats["trait"], "TRAIT_residu")
                sphere(coll, B, 0.22, mats["trait"], "CIBLE")
            w_px, h_px = poser_camera(sc, cam, *vue(v_), *cadres[v_], ancre)
            f = dossier / f"{nom}.png"
            sc.render.filepath = str(f)
            bpy.ops.render.render(write_still=True)
            rapport["images"][nom] = {"rendu": True, "fichier": f.name, "vue": v_, "resolution": [w_px, h_px],
                                      "duree_s": round(time.time() - ti, 1)}
            rapport["duree_totale_s"] = round(time.time() - t0, 1)
            (dossier / "planche_oppositions_arche.json").write_text(
                json.dumps(rapport, indent=1, ensure_ascii=False), encoding="utf-8")
            print(f"[planche] {f.name} écrit ({rapport['images'][nom]['duree_s']} s)", flush=True)
    rapport["duree_totale_s"] = round(time.time() - t0, 1)
    (dossier / "planche_oppositions_arche.json").write_text(json.dumps(rapport, indent=1, ensure_ascii=False),
                                                            encoding="utf-8")


if __name__ == "__main__":
    main()

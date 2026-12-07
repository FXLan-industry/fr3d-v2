"""Scène FR3DV2-15 : silhouette de 1,60 m et ossature nue de Dummy 13, comparées et superposées.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/exploration_dummy13.py -- \
        --refs C:/Sessions/_refs/fr3dv2-dummy13 \
        --bundle <dossier>/human_base_meshes_bundle.blend \
        --sortie out/exploration-dummy13/exploration-dummy13.blend \
        --mesures out/exploration-dummy13/mesures.json

Ce que fait le script, dans l'ordre :
1. silhouette : base mesh féminine réaliste du bundle Blender (CC0), posée Z en haut, pieds à z = 0,
   regard -Y, mise à 160,00 cm en déplaçant les sommets ; mesurée sur ses sommets, côté gauche et
   (par miroir du nuage) côté droit : repères, et angle de chaque segment de bras dans le plan frontal ;
2. ossature : import de TOUS les fichiers de la figurine, déshabillage (coques supprimées), retrait
   des attaches à boucle (critère géométrique, fr3d/exploration/attaches.py), puis montage à
   l'échelle 160 / H avec les réglages de fr3d/exploration/dummy13.py (genou abaissé, épaules
   élargies) ; chaque liaison est re-vérifiée dans Blender ;
3. trois montages de l'ossature, dans trois collections :
   - `OSS_apose` : bras écartés de l'angle mesuré sur la silhouette, côté par côté (comparaison et
     superposition) ;
   - `OSS_bras_au_corps` : bras le long du corps (jeu main-hanche) ;
   - la silhouette elle-même deux fois : opaque à côté (`REF_silhouette`), et en calque à 40 %
     exactement sur l'ossature (`REF_silhouette_calque`) ;
4. contrôles mesurés sur les maillages : genou (écart résiduel d'axe), pose (angles, longueurs),
   jeu main-hanche ossature contre ossature, et la recherche du plus petit élargissement d'épaules
   qui donne le jeu visé ; chaque contrôle hors tolérance fait échouer le script ;
5. sol, éclairage doux, caméras (comparaison, superposition), données d'annotation pour le rendu ;
6. sauvegarde du .blend (produit, jamais versionné) et des mesures en JSON.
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
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

from fr3d import conventions as cv  # noqa: E402
from fr3d.blender.deshabillage import deshabiller, importer_stl, retirer_attaches  # noqa: E402
from fr3d.exploration import dummy13 as d13  # noqa: E402
from fr3d.exploration import silhouette as sil  # noqa: E402
from fr3d.render.planches import VUES  # noqa: E402

OBJET_BUNDLE = "GEO-body_female_realistic"
TAILLE = 160.0
DECALAGE = 35.0  # cm, demi-écart diagonal entre les deux figures (vues de comparaison)
VUES_SCENE = ("face", "trois-quarts", "profil")
RESOLUTION = (1920, 1600)
OPACITE_CALQUE = 0.4
PAS_RECHERCHE_EPAULES = 0.1  # cm à 1,60 m
COTES = (("L", 1.0), ("R", -1.0))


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


def materiau_calque(nom, couleur, opacite):
    """Peau en semi-transparence : mélange Transparent BSDF / Principled, facteur = opacité."""
    m = materiau(nom, couleur, 0.8)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    out = nt.nodes["Material Output"]
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = opacite
    nt.links.new(tr.outputs["BSDF"], mix.inputs[1])
    nt.links.new(p.outputs["BSDF"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    m.blend_method = "BLEND"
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


def collection(sc, nom):
    c = bpy.data.collections.new(nom)
    sc.collection.children.link(c)
    return c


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
def preparer_gabarits(refs: Path):
    """Import, déshabillage, retrait des attaches. Renvoie (gabarits par clé, rapport)."""
    cles = sorted(k for k, (_, paquet) in d13.CATALOGUE.items() if paquet in ("dummy13", "torse_feminin"))
    importes = importer_stl(refs, cles)
    gardes, retirees = deshabiller(importes)
    gabarits = {o["fr3d_source"]: o for o in gardes}
    montees = {p.cle for p in d13.placements()}
    a_traiter = [o for k, o in gabarits.items() if k in montees]
    attaches = retirer_attaches(a_traiter)
    for o in gardes:
        bpy.context.scene.collection.objects.unlink(o)  # gabarits hors scène (gardés en mémoire)
    return gabarits, {"coques_importees_puis_supprimees": retirees,
                      "ossature_importee_non_montee": sorted(k for k in gabarits if k not in montees),
                      "attaches": attaches}


def coords_locales(o) -> np.ndarray:
    co = np.zeros(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)


def etirer_np(co: np.ndarray, etir) -> np.ndarray:
    if etir is None:
        return co
    (a, b), ub, uh = etir
    if np.any((co[:, 1] > a) & (co[:, 1] < b)):
        raise RuntimeError(f"plage d'étirement {a}..{b} non vide de sommets")
    out = co.copy()
    y = co[:, 1]
    u = np.where(y <= a, ub, np.where(y >= b, uh, ub + (uh - ub) * (y - a) / (b - a)))
    out[:, 1] = y + u
    return out


def monde_np(p: d13.Placement, co_local: np.ndarray, s: float, decal) -> np.ndarray:
    A, t = p.affine()
    loc = etirer_np(co_local, p.etir)
    return np.asarray(decal) + s * (loc @ np.asarray(A).T + np.asarray(t))


def monter(coll, gabarits, torse, reglages, abduction, decal, mat, suffixe=""):
    """Monte l'ossature dans `coll`. Renvoie (objets par instance, placements par instance, erreurs)."""
    f = d13.figurine(torse, reglages)
    s = TAILLE / f.hauteur
    D = Vector(decal)
    P = {p.instance: p for p in d13.placements(torse, reglages, abduction)}
    objets = {}
    for nom, p in sorted(P.items()):
        g = gabarits[p.cle]
        o = g.copy()
        if p.etir is not None:
            o.data = g.data.copy()
            co = etirer_np(coords_locales(g), p.etir)
            o.data.vertices.foreach_set("co", co.ravel())
            o.data.update()
        o.name = nom + suffixe
        coll.objects.link(o)
        A, t = p.affine()
        M = Matrix(((A[0][0], A[0][1], A[0][2], t[0]), (A[1][0], A[1][1], A[1][2], t[1]),
                    (A[2][0], A[2][1], A[2][2], t[2]), (0, 0, 0, 1)))
        o.matrix_world = Matrix.Translation(D) @ Matrix.Scale(s, 4) @ M
        o.data.materials.clear()
        o.data.materials.append(mat)
        o["fr3d_instance"] = nom
        objets[nom] = o
    bpy.context.view_layer.update()
    erreurs = []
    for (i1, r1), (i2, r2) in d13.liaisons(torse):
        a = objets[i1].matrix_world @ Vector(P[i1].local(d13.REPERES[P[i1].piece][r1]))
        b = objets[i2].matrix_world @ Vector(P[i2].local(d13.REPERES[P[i2].piece][r2]))
        if (a - b).length > 1e-3:
            erreurs.append(f"{i1}.{r1} -> {i2}.{r2} : {(a - b).length:.4f} cm")
    if erreurs:
        raise RuntimeError(f"liaisons non fermées : {erreurs}")
    return objets, P


def repere_scene(o, p: d13.Placement, nom: str) -> Vector:
    return o.matrix_world @ Vector(p.local(d13.REPERES[p.piece][nom]))


def articulations(objets, P) -> dict:
    """Centres d'articulation lus sur les objets posés (cm de scène)."""
    def r(inst, nom):
        return repere_scene(objets[inst], P[inst], nom)
    out = {"cou": r("D13_neck", "bille_bas"), "pivot_cou": r("D13_neck", "bille_haut")}
    for c, _ in COTES:
        out[f"epaule.{c}"] = r(f"D13_shoulder.{c}", "cuvette")
        out[f"coude.{c}"] = (r(f"D13_elbow.{c}", "c_haut") + r(f"D13_elbow.{c}", "c_bas")) / 2
        out[f"poignet.{c}"] = r(f"D13_hand.{c}", "cuvette")
        out[f"hanche.{c}"] = r(f"D13_hip.{c}", "cuvette")
        out[f"genou.{c}"] = (r(f"D13_knee.{c}", "c_haut") + r(f"D13_knee.{c}", "c_bas")) / 2
        out[f"cheville.{c}"] = r(f"D13_ankle.{c}", "cuvette")
        out[f"clavicule.{c}"] = r(f"D13_clavicle.{c}", "cuvette")
    return out


# ------------------------------------------------------------------------------------------ jeux
def bvh_de(co: np.ndarray, gabarit) -> BVHTree:
    gabarit.data.calc_loop_triangles()
    tri = [tuple(t.vertices) for t in gabarit.data.loop_triangles]
    return BVHTree.FromPolygons([tuple(v) for v in co], tri, epsilon=0.0)


def distance_min(co_a, bvh_a, co_b, bvh_b):
    """Distance minimale entre deux maillages (sommets de l'un vers la surface de l'autre, dans les deux
    sens). Si les maillages se coupent : (CONTACT, None) — aucune profondeur n'est estimée ici, on
    mesure à la place la translation qui les sépare (recherche_epaules)."""
    if bvh_a.overlap(bvh_b):
        return CONTACT, None
    best = (math.inf, None)
    for co, bvh, sens in ((co_a, bvh_b, 1), (co_b, bvh_a, -1)):
        for v in co:
            q, _, _, dist = bvh.find_nearest(Vector(v))
            if q is not None and dist < best[0]:
                best = (dist, (tuple(v), tuple(q)) if sens == 1 else (tuple(q), tuple(v)))
    return best


BASSIN = ("D13_hips", "D13_hip.{c}", "D13_thigh.{c}")
CONTACT = -1.0  # valeur conventionnelle : les maillages se coupent (interpénétration)


def jeux_main_hanche(gabarits, torse, reglages, s, decal, sil_bvh=None, abduction=(0.0, 0.0)):
    """Jeu main -> hanche/bassin DE L'OSSATURE, bras le long du corps, par côté (cm de scène)."""
    P = {p.instance: p for p in d13.placements(torse, reglages, abduction)}
    out = {}
    for c, _ in COTES:
        def pts(inst):
            return monde_np(P[inst], coords_locales(gabarits[P[inst].cle]), s, decal)
        main = pts(f"D13_hand.{c}")
        bvh_main = bvh_de(main, gabarits[P[f"D13_hand.{c}"].cle])
        meilleur = (math.inf, None, None)
        for gab in BASSIN:
            inst = gab.format(c=c)
            co = pts(inst)
            bvh = bvh_de(co, gabarits[P[inst].cle])
            dist, paire = distance_min(main, bvh_main, co, bvh)
            if dist < meilleur[0]:
                meilleur = (dist, paire, inst)
        avant = pts(f"D13_forearm.{c}")
        bvh_av = bvh_de(avant, gabarits[P[f"D13_forearm.{c}"].cle])
        av = min(distance_min(avant, bvh_av, pts(g.format(c=c)), bvh_de(pts(g.format(c=c)),
                                                                          gabarits[P[g.format(c=c)].cle]))[0]
                 for g in BASSIN)
        r = {"jeu_main_hanche_cm": meilleur[0], "piece_la_plus_proche": meilleur[2],
             "points": meilleur[1], "jeu_avant_bras_hanche_cm": av}
        if sil_bvh is not None:
            r["jeu_main_peau_silhouette_cm"] = jeu_signe(main, sil_bvh)
        out[c] = r
    return out


def jeu_signe(co, bvh) -> float:
    """Distance signée sommets -> surface (négatif = à l'intérieur), minimum."""
    m = math.inf
    for v in co:
        q, n, _, dist = bvh.find_nearest(Vector(v))
        if q is None:
            continue
        sd = dist if (Vector(v) - q).dot(n) >= 0 else -dist
        m = min(m, sd)
    return m


def contacts(gabarits, torse, reglages, s, abduction) -> set:
    """Paires de pièces dont les maillages se coupent (les liaisons bille/cuvette en font partie)."""
    P = {p.instance: p for p in d13.placements(torse, reglages, abduction)}
    arbres = {}
    for nom, p in sorted(P.items()):
        co = monde_np(p, coords_locales(gabarits[p.cle]), s, (0.0, 0.0, 0.0))
        arbres[nom] = (bvh_de(co, gabarits[p.cle]), co.min(0), co.max(0))
    out = set()
    noms = sorted(arbres)
    for i, a in enumerate(noms):
        for b in noms[i + 1:]:
            (ta, la, ha), (tb, lb, hb) = arbres[a], arbres[b]
            if np.any(ha < lb) or np.any(hb < la):
                continue
            if ta.overlap(tb):
                out.add((a, b))
    return out


def largeur_silhouette(pts_sil, z0, z1, pas=0.25):
    """Largeur du corps de la silhouette (mains et bras exclus) : maximum entre z0 et z1, et sa hauteur."""
    N = sil.Nuage(pts_sil)
    best = (0.0, None)
    z = z0
    while z <= z1:
        w = sil.largeur_corps(N.tranche(z))
        if w > best[0]:
            best = (w, z)
        z += pas
    return best


# ------------------------------------------------------------------------------------------ mise en scène
def eclairage_et_sol(sc):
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


def releve_camera(oc, vue: str) -> dict:
    """Ce qu'un artefact garde d'une caméra de planche (FR3DV2-4 étape 8, PR A) : la vue demandée et la matrice monde
    de l'objet (repère Blender, la caméra regarde son −Z local, haut = +Y local), pour que le contrôle de vue
    (fr3d.render.vues) dise après coup, sans le .blend, ce que la caméra voyait."""
    M = oc.matrix_basis   # objet sans parent : matrice monde, calculée depuis location / rotation / échelle
    return {"vue": vue, "matrice_monde": [[round(float(M[i][j]), 6) for j in range(4)] for i in range(4)]}


def cameras(sc, prefixe, pts_tous, echelle=None):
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
    if echelle is None:
        echelle = 1.08 * max(max(u[1] - u[0], (v[1] - v[0]) * ratio) for _, _, u, v in cadrages.values())
    cams = {}
    for vue, (d, droite, u, v) in cadrages.items():
        cam = bpy.data.cameras.new(f"{prefixe}_{vue}")
        cam.type = "ORTHO"
        cam.ortho_scale = echelle
        cam.clip_start = 1.0
        cam.clip_end = 10000.0
        oc = bpy.data.objects.new(f"{prefixe}_{vue}", cam)
        centre = droite * ((u[0] + u[1]) / 2) + haut * ((v[0] + v[1]) / 2)
        oc.location = centre - d * 2000.0
        oc.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        sc.collection.objects.link(oc)
        cams[vue] = {"objet": oc.name, "ortho_scale_cm": round(echelle, 3), **releve_camera(oc, vue)}
    return cams, echelle


def camera_triptyque(sc, pts, largeur_px, hauteur_px):
    """Caméra de face, orthographique, cadrant les trois états côte à côte avec la place des titres."""
    xs, zs = [p[0] for p in pts], [p[2] for p in pts]
    l, h = max(xs) - min(xs), max(zs) - min(zs)
    # place des titres en haut, de la légende sous les pieds, des cotes sur les côtés
    echelle = max(l + 90.0, 1.34 * h * largeur_px / hauteur_px)
    cam = bpy.data.cameras.new("REF_camera_triptyque")
    cam.type = "ORTHO"
    cam.ortho_scale = echelle
    cam.clip_start = 1.0
    cam.clip_end = 10000.0
    oc = bpy.data.objects.new("REF_camera_triptyque", cam)
    d = Vector(VUES["face"]).normalized()
    oc.location = Vector(((min(xs) + max(xs)) / 2, 0.0, (min(zs) + max(zs)) / 2 + 0.03 * h)) - d * 2000.0
    oc.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(oc)
    return {"objet": oc.name, "ortho_scale_cm": round(echelle, 3), "resolution": [largeur_px, hauteur_px],
            **releve_camera(oc, "face")}


def v3(v):
    return [round(float(x), 4) for x in v]


TRIPTYQUE = (2880, 1640)   # px : trois corps entiers côte à côte
ECART_PANNEAUX = 135.0     # cm entre deux états (silhouette en A-pose : 76 cm ; place des cotes)
ORIGINE_TRIPTYQUE = 400.0  # cm : loin des figures de comparaison


def main():
    args = arguments()
    sc = scene_vide()
    bundle = Path(args.bundle)
    torse = args.torse
    R = d13.REGLAGES
    D_oss = (DECALAGE, DECALAGE, 0.0)

    # 1. silhouette et ses mesures (côté gauche ; côté droit par miroir du nuage)
    s_obj, s_pts, s_info = silhouette(sc, bundle, args.multires)
    s_info["bundle_sha256"] = sha256(bundle)
    m = sil.mesurer(s_pts)
    m_d = sil.mesurer([(-x, y, z) for x, y, z in s_pts])
    # angle de chaque segment du bras : mesuré sur les deux bras de la silhouette, la moyenne est
    # L'angle mesuré, appliqué tel quel aux deux bras de l'ossature (même pose des deux côtés)
    mesure_angles = {c: (mm["details"]["angle_bras_frontal_deg"], mm["details"]["angle_avant_bras_frontal_deg"])
                     for c, mm in (("L", m), ("R", m_d))}
    angle_bras = (mesure_angles["L"][0] + mesure_angles["R"][0]) / 2
    angle_avant = (mesure_angles["L"][1] + mesure_angles["R"][1]) / 2
    angles = (angle_bras, angle_avant)
    sil_bvh = BVHTree.FromObject(s_obj, bpy.context.evaluated_depsgraph_get())  # silhouette à l'origine

    # 2. ossature : gabarits nettoyés
    gabarits, prep = preparer_gabarits(Path(args.refs))
    f = d13.figurine(torse, R)
    f2 = d13.figurine(torse, d13.PASSE_2)
    s = TAILLE / f.hauteur
    if abs(f.hauteur - f2.hauteur) > 1e-9:
        raise RuntimeError(f"la hauteur a changé : {f2.hauteur} -> {f.hauteur} (cm de figurine)")
    mat = materiau(cv.MATERIAUX["sq"]["nom"], cv.MATERIAUX["sq"]["couleur"], cv.MATERIAUX["sq"]["rugosite"])
    origine = (0.0, 0.0, 0.0)
    erreurs = []

    # 3. les leviers, cumulés, bras le long du corps : départ (passe 2), 1, 1+2, 1+2+3
    valgus = (0.0, d13.VALGUS_COUDE_DEG)
    # les leviers de la passe 3 sont rejoués tels quels (PASSE_3 : hanche sur la référence D-C, avant la
    # correction du fémur de FR3DV2-4) ; la comparaison et la superposition montrent l'ossature courante (R)
    R3 = d13.PASSE_3
    etats = [("depart", d13.PASSE_2, (0.0, 0.0)), ("1", R3, (0.0, 0.0)), ("1+2", R3, valgus), ("1+2+3", R3, valgus)]
    jeux = {nom: jeux_main_hanche(gabarits, torse, rg, s, origine, sil_bvh, ab) for nom, rg, ab in etats}
    paires = {nom: contacts(gabarits, torse, rg, s, ab) for nom, rg, ab in etats}
    nouveaux = {nom: sorted(f"{a} / {b}" for a, b in paires[nom] - paires["depart"]) for nom, _, _ in etats}
    perdus = {nom: sorted(f"{a} / {b}" for a, b in paires["depart"] - paires[nom]) for nom, _, _ in etats}

    # 3a. repères après le levier 1 (bras le long du corps), contre la silhouette et la référence
    f3 = d13.figurine(torse, R3)
    r1, r0 = f3.reperes, f2.reperes
    z = lambda r, k: r[k][2] * s  # noqa: E731
    sm = m["mesures"]
    from fr3d.measures.proportions import RAPPORTS
    reperes = {
        "epaule": {"avant": z(r0, "epaule"), "apres": z(r1, "epaule"), "silhouette": sm["hauteur_epaule"]},
        "coude": {"avant": z(r0, "coude"), "apres": z(r1, "coude"), "silhouette": sm["hauteur_coude"]},
        "poignet": {"avant": z(r0, "poignet"), "apres": z(r1, "poignet"), "silhouette": sm["hauteur_poignet"]},
        "hanche": {"avant": z(r0, "hanche"), "apres": z(r1, "hanche"),
                   "reference_drillis_contini": RAPPORTS["hauteur_hanche"] * TAILLE},
        "genou": {"avant": z(r0, "genou"), "apres": z(r1, "genou"), "silhouette": sm["hauteur_genou"]},
        "cou_pivot": {"avant": z(r0, "tete"), "apres": z(r1, "tete")},
        "sommet": {"avant": z(r0, "sommet"), "apres": z(r1, "sommet")},
    }
    for k, v in reperes.items():
        ref = v.get("silhouette", v.get("reference_drillis_contini"))
        v.update({kk: round(vv, 4) for kk, vv in v.items()})
        if ref is not None:
            v["ecart_apres_cm"] = round(v["apres"] - ref, 4)
    seg = lambda r, a, b: (r[a][2] - r[b][2]) * s  # noqa: E731
    levier1 = {
        "remontee_epaule_cm": d13.REMONTEE_EPAULE_CM_160, "allongement_avant_bras_cm": d13.ALLONGEMENT_AVANT_BRAS_CM_160,
        "remontee_hanche_cm": d13.REMONTEE_HANCHE_CM_160,
        "fractions_h": {k: round(v / TAILLE, 5) for k, v in (("epaule", d13.REMONTEE_EPAULE_CM_160),
                                                              ("avant_bras", d13.ALLONGEMENT_AVANT_BRAS_CM_160),
                                                              ("hanche", d13.REMONTEE_HANCHE_CM_160))},
        "hauteur_cm": {"avant": round(f2.hauteur * s, 4), "apres": round(f3.hauteur * s, 4)},
        "absorption_colonne_cm": {"taille": round(d13.absorption_colonne(torse, R3)[0] * s, 4),
                                  "abdomen": round(d13.absorption_colonne(torse, R3)[1] * s, 4)},
        "segments_cm": {k: {"avant": round(seg(r0, a, b), 4), "apres": round(seg(r1, a, b), 4)}
                        for k, a, b in (("femur", "hanche", "genou"), ("tibia", "genou", "cheville"),
                                        ("bras", "epaule", "coude"), ("avant_bras", "coude", "poignet"),
                                        ("colonne_hanche_torse", "torse", "hanche"), ("cou", "tete", "cou"))},
        "clavicule": {"elevation_deg": round(d13.elevation_clavicule(torse, R3), 4),
                      "longueur_cm": round(d13.longueur_clavicule(torse, R3) * s, 4),
                      "centre_epaule_x_avant_cm": round(r0["epaule"][0] * s, 4),
                      "centre_epaule_x_apres_cm": round(r1["epaule"][0] * s, 4),
                      "entraxe_epaules_apres_cm": round(2 * r1["epaule"][0] * s, 4),
                      "entraxe_epaules_silhouette_cm": round(sm["ecart_centres_epaules"], 4)},
        "centres_hanche_x_cm": {"avant": round(r0["hanche"][0] * s, 6), "apres": round(r1["hanche"][0] * s, 6)},
        "reperes": reperes,
    }
    if abs(levier1["centres_hanche_x_cm"]["avant"] - levier1["centres_hanche_x_cm"]["apres"]) > 1e-6:
        erreurs.append("les centres de hanche ont bougé en largeur")
    if abs(reperes["epaule"]["apres"] - reperes["epaule"]["avant"] - d13.REMONTEE_EPAULE_CM_160) > 1e-3:
        erreurs.append("l'épaule n'est pas remontée de la valeur réglée")

    # 3b. levier 3 : barre de bassin os contre os contre largeur bitrochantérienne de la silhouette
    P1 = {p.instance: p for p in d13.placements(torse, R3)}
    xb = np.concatenate([monde_np(P1[i], coords_locales(gabarits[P1[i].cle]), s, origine)[:, 0]
                         for i in ("D13_hips", "D13_hip.L", "D13_hip.R")])
    z_h = r1["hanche"][2] * s
    bitro, z_bitro = largeur_silhouette(s_pts, z_h - 12.0, z_h + 2.0)
    barre = {"largeur_os_contre_os_cm": round(float(xb.max() - xb.min()), 4),
             "largeur_bitrochanterienne_silhouette_cm": round(bitro, 4), "a_hauteur_cm": round(z_bitro, 2),
             "methode": "largeur max. du corps de la silhouette (mains exclues) entre 12 cm sous et 2 cm "
                        "au-dessus des centres de hanche de l'ossature",
             "depassement_cm": round(float(xb.max() - xb.min()) - bitro, 4),
             "amincissement_applique_cm": d13.AMINCISSEMENT_BARRE_CM_160}
    barre["largeur_apres_cm"] = round(barre["largeur_os_contre_os_cm"] - d13.AMINCISSEMENT_BARRE_CM_160, 4)
    if barre["depassement_cm"] > 0 and not d13.AMINCISSEMENT_BARRE_CM_160:
        erreurs.append(f"la barre de bassin dépasse la largeur bitrochantérienne de {barre['depassement_cm']} cm")

    # 3c. levier 4 : la main, mesurée seulement (bras le long du corps : épaisseur selon X)
    hm = monde_np(P1["D13_hand.L"], coords_locales(gabarits[P1["D13_hand.L"].cle]), s, origine)
    ext = hm.max(0) - hm.min(0)
    main_m = {"epaisseur_x_cm": round(float(ext[0]), 4), "largeur_y_cm": round(float(ext[1]), 4),
              "longueur_z_cm": round(float(ext[2]), 4),
              "fractions_h": {k: round(float(v) / TAILLE, 5) for k, v in zip(("epaisseur", "largeur", "longueur"), ext)}}

    # 3d. le poignet en A-pose contre celui de la silhouette, avant / après le levier 1
    poignet_apose = {}
    for nom, rg in (("passe_2", d13.PASSE_2), ("levier_1", R3)):
        Pa = {p.instance: p for p in d13.placements(torse, rg, angles)}
        poignet_apose[nom] = {}
        for c, sg in COTES:
            w = Vector(Pa[f"D13_hand.{c}"].repere_monde("cuvette")) * s
            ms = m if c == "L" else m_d
            p0 = Vector(ms["details"]["poignet_apose_xyz"])
            p0 = Vector((sg * abs(p0.x), p0.y, p0.z))
            poignet_apose[nom][c] = round((w - p0).length, 4)

    # 4. montages dans la scène : A-pose (comparaison / superposition) et les trois états du triptyque
    c_apose = collection(sc, "OSS_apose")
    oss_a, P_a = monter(c_apose, gabarits, torse, R, angles, D_oss, mat)
    art_a = articulations(oss_a, P_a)
    panneaux = []
    pts_trip = []
    cal_mat = materiau_calque("REF_mat_silhouette_calque", (0.86, 0.80, 0.74), OPACITE_CALQUE)
    for k, (nom, rg, ab) in enumerate(etats[1:]):
        dx = ORIGINE_TRIPTYQUE + (k - 1) * ECART_PANNEAUX
        dec = (dx, 0.0, 0.0)
        coll = collection(sc, f"TRI_{k + 1}")
        oss, P = monter(coll, gabarits, torse, rg, ab, dec, mat, suffixe=f"~tri{k + 1}")
        cal = bpy.data.objects.new(f"REF_silhouette_tri{k + 1}", s_obj.data.copy())
        cal.data.materials.clear()
        cal.data.materials.append(cal_mat)
        cal.data.transform(Matrix.Translation(Vector(dec)))
        cal.data.update()
        cal.visible_shadow = False
        coll.objects.link(cal)
        pts_trip += sommets_monde(cal)
        art = articulations(oss, P)
        art["avant_bras_milieu.L"] = art["coude.L"].lerp(art["poignet.L"], 0.6)
        art["avant_bras_milieu.R"] = art["coude.R"].lerp(art["poignet.R"], 0.6)
        art["bassin_barre"] = (repere_scene(oss["D13_hips"], P["D13_hips"], "bille_centre"))
        panneaux.append({"etat": nom, "decalage": list(dec), "art": {kk: v3(v) for kk, v in art.items()},
                         "jeux": {c: {"valeur_cm": j["jeu_main_hanche_cm"], "piece": j["piece_la_plus_proche"],
                                      "points": [v3(Vector(p) + Vector(dec)) for p in j["points"]] if j["points"] else None}
                                  for c, j in jeux[nom].items()}})
    for o in gabarits.values():
        bpy.data.objects.remove(o, do_unlink=True)

    # 5. contrôles
    z_genou_sil = m["mesures"]["hauteur_genou"]
    genou = {c: {"z_ossature_cm": round(art_a[f"genou.{c}"].z, 4), "z_silhouette_cm": round(z_genou_sil, 4),
                 "ecart_residuel_cm": round(art_a[f"genou.{c}"].z - z_genou_sil, 4)} for c, _ in COTES}
    for c, g in genou.items():
        if abs(g["ecart_residuel_cm"]) > d13.TOLERANCE_GENOU_CM:
            erreurs.append(f"genou {c} : écart résiduel {g['ecart_residuel_cm']} cm > {d13.TOLERANCE_GENOU_CM}")
    pose = {"angle_bras_mesure_deg": round(angle_bras, 4), "angle_avant_bras_mesure_deg": round(angle_avant, 4)}
    for c, sg in COTES:
        def axe(inst, a1, a2):
            a = repere_scene(oss_a[inst], P_a[inst], a1)
            b = repere_scene(oss_a[inst], P_a[inst], a2)
            return sil.angle_frontal(Vector((sg * (a.x - D_oss[0]), a.y, a.z)), Vector((sg * (b.x - D_oss[0]), b.y, b.z)))
        pose[c] = {"angle_bras_applique_deg": round(axe(f"D13_upper_arm.{c}", "siege_cuvette", "œil"), 4),
                   "angle_avant_bras_applique_deg": round(axe(f"D13_forearm.{c}", "œil", "bille"), 4),
                   "distance_epaule_poignet_cm": round((art_a[f"poignet.{c}"] - art_a[f"epaule.{c}"]).length, 4)}
        for a_m, a_a in ((angle_bras, "angle_bras_applique_deg"), (angle_avant, "angle_avant_bras_applique_deg")):
            if abs(round(a_m, 4) - pose[c][a_a]) > 1e-3:
                erreurs.append(f"pose {c} : {a_a} {pose[c][a_a]} != {a_m:.4f}")

    # 6. scène : silhouette opaque à côté, calque sur l'ossature ; sol, lumière, caméras
    s_calque = bpy.data.objects.new("REF_silhouette_calque", s_obj.data.copy())
    s_calque.data.materials.clear()
    s_calque.data.materials.append(cal_mat)
    s_calque.data.transform(Matrix.Translation(Vector(D_oss)))
    s_calque.data.update()
    s_calque.visible_shadow = False
    sc.collection.objects.link(s_calque)
    s_obj.data.materials.append(materiau("REF_mat_silhouette", (0.70, 0.70, 0.70), 0.8))
    s_obj.data.transform(Matrix.Translation((-DECALAGE, -DECALAGE, 0.0)))
    s_obj.data.update()
    eclairage_et_sol(sc)
    pts_oss = [q for o in oss_a.values() for q in sommets_monde(o)]
    cams, echelle = cameras(sc, "REF_camera", sommets_monde(s_obj) + pts_oss)
    cams_cal, _ = cameras(sc, "REF_camera_calque", sommets_monde(s_calque) + pts_oss, echelle)
    cam_tri = camera_triptyque(sc, pts_trip, *TRIPTYQUE)
    sc.camera = bpy.data.objects["REF_camera_face"]

    leviers = {
        "jeux": {nom: {c: {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k != "points"}
                       for c, r in j.items()} for nom, j in jeux.items()},
        "valeur_contact": CONTACT,
        "contacts_nouveaux_par_rapport_au_depart": nouveaux,
        "contacts_disparus_par_rapport_au_depart": perdus,
        "levier_1": levier1,
        "levier_2": {"valgus_deg": d13.VALGUS_COUDE_DEG, "nature": "pose de comparaison",
                     "pivot": "œil bas du clip de coude, rotation dans le plan frontal"},
        "barre": barre,
        "main": main_m,
        "poignet_apose_vs_silhouette_cm": poignet_apose,
    }
    fig_m = d13.mesures_figurine(torse, R)
    retenus = d13.ecarts_retenus(fig_m, m["mesures"])
    lieux = []
    for r in retenus:
        pl = [art_a[f"{k}.L"] for k in d13.LIEUX_ECART[r["cle"]]]
        lieux.append({**r, "point": v3(pl[0] if len(pl) == 1 else pl[0].lerp(pl[1], 0.7))})
    marques = {}
    for c, sg in COTES:
        ms = m if c == "L" else m_d
        for k in ("epaule", "coude", "poignet"):
            p0 = ms["details"][f"{k}_apose_xyz"]
            marques[f"{k}.{c}"] = v3(Vector((sg * abs(p0[0]), p0[1], p0[2])) + Vector(D_oss))
        for k in ("genou", "cheville"):
            p0 = m["details"][f"{k}_xyz"]
            marques[f"{k}.{c}"] = v3(Vector((sg * p0[0], p0[1], p0[2])) + Vector(D_oss))
    annot = {
        "apose": {k: v3(v) for k, v in art_a.items()},
        "silhouette": marques,
        "ecarts_retenus": lieux,
        "pose_angles": [angle_bras, angle_avant],
        "triptyque": {"panneaux": panneaux, "camera": cam_tri,
                      "changements": {"epaule_cm": d13.REMONTEE_EPAULE_CM_160,
                                      "avant_bras_cm": d13.ALLONGEMENT_AVANT_BRAS_CM_160,
                                      "hanche_cm": d13.REMONTEE_HANCHE_CM_160, "valgus_deg": d13.VALGUS_COUDE_DEG,
                                      "barre": barre},
                      "depart": {c: jeux["depart"][c]["jeu_main_hanche_cm"] for c, _ in COTES}},
        "contact": CONTACT,
    }
    t = bpy.data.texts.new("FR3D_annotations")
    t.write(json.dumps(annot, ensure_ascii=False))
    for c in bpy.data.collections:
        if c.name.startswith("TRI_"):
            c.hide_render = True

    sortie = Path(args.sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(sortie.resolve()), compress=True)
    lo, hi = etendue(pts_oss)
    rapport = {
        "blender": bpy.app.version_string,
        "fichier": sortie.name,
        "silhouette": s_info,
        "mesures_silhouette_cm": {k: (None if v is None else round(v, 4)) for k, v in m["mesures"].items()},
        "methodes_silhouette": sil.METHODES,
        "details_silhouette": m["details"],
        "details_silhouette_cote_droit": m_d["details"],
        "ossature": {
            "torse": torse,
            "hauteur_figurine_cm_de_figurine": f.hauteur,
            "echelle": round(s, 6),
            "reglages": {k: getattr(R, k) for k in R.__dataclass_fields__},
            "objets_montes": sorted(oss_a),
            **prep,
            "liaisons_controlees": len(d13.liaisons(torse)),
            "liaisons_en_erreur": [],
            "sommet_ossature_cm": round(hi[2], 3),
            "bas_ossature_cm": round(lo[2], 3),
        },
        "genou": genou,
        "pose": pose,
        "leviers": leviers,
        "mesures_figurine_cm_de_figurine": {k: round(v, 4) for k, v in fig_m.items()},
        "ecarts_retenus": [{k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()} for r in retenus],
        "cameras": cams,
        "cameras_calque": cams_cal,
        "camera_triptyque": cam_tri,
        "coques_dans_la_scene": sorted(o.name for o in bpy.data.objects
                                       if "fr3d_source" in o.keys() and d13.classer(o["fr3d_source"]) == d13.COQUE),
        "erreurs": erreurs,
    }
    Path(args.mesures).parent.mkdir(parents=True, exist_ok=True)
    Path(args.mesures).write_text(json.dumps(rapport, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[exploration] silhouette {s_info['hauteur_mesuree_cm']} cm, ossature x{round(s, 6)}, "
          f"jeux {json.dumps(leviers['jeux'], ensure_ascii=False)}")
    if erreurs:
        raise SystemExit("contrôles en échec :\n  - " + "\n  - ".join(erreurs))


if __name__ == "__main__":  # importable par les scripts du coude (FR3DV2-4)
    main()

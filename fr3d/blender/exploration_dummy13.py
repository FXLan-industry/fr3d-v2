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


def jeux_main_hanche(gabarits, torse, reglages, s, decal, sil_bvh=None):
    """Jeu main -> hanche/bassin DE L'OSSATURE, bras le long du corps, par côté (cm de scène)."""
    P = {p.instance: p for p in d13.placements(torse, reglages)}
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


def recherche_epaules(gabarits, torse, s, decal, cible, pas, maxi=40.0):
    """Plus petit élargissement total δ (cm à 1,60 m, au pas `pas`) qui donne (a) plus aucun contact,
    (b) au moins `cible` de jeu, des deux côtés. Balayage au cm puis affinage au pas : le jeu ne fait
    que croître avec δ (la main s'écarte, le bassin ne bouge pas)."""
    essais = {}

    def jeu(dlt):
        dlt = round(dlt, 6)
        if dlt not in essais:
            j = jeux_main_hanche(gabarits, torse, d13.Reglages(d13.DECALAGE_GENOU_CM_160, dlt), s, decal)
            essais[dlt] = min(j[c]["jeu_main_hanche_cm"] for c, _ in COTES)
        return essais[dlt]

    def premier(test):
        k = 0
        while k <= maxi and not test(jeu(k)):
            k += 1
        if k > maxi:
            return None
        lo = k - 1 if k > 0 else 0
        n = 0
        while n * pas < (k - lo) - 1e-9 and not test(jeu(lo + n * pas)):
            n += 1
        return round(lo + n * pas, 6)
    sans_contact = premier(lambda v: v >= 0.0)
    vise = premier(lambda v: v >= cible)
    return {"delta_sans_contact_cm": sans_contact, "delta_jeu_vise_cm": vise,
            "essais": [{"delta_cm": k, "jeu_min_cm": round(v, 4)} for k, v in sorted(essais.items())]}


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
        cams[vue] = {"objet": oc.name, "ortho_scale_cm": round(echelle, 3)}
    return cams, echelle


def v3(v):
    return [round(float(x), 4) for x in v]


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
    s = TAILLE / f.hauteur
    mat = materiau(cv.MATERIAUX["sq"]["nom"], cv.MATERIAUX["sq"]["couleur"], cv.MATERIAUX["sq"]["rugosite"])

    # 3. jeu main-hanche (ossature contre ossature), avant / après élargissement des épaules, et
    #    recherche du plus petit élargissement qui donne le jeu visé — calculé à l'origine du repère
    origine = (0.0, 0.0, 0.0)
    R0 = d13.Reglages(d13.DECALAGE_GENOU_CM_160, 0.0)
    jeu_avant = jeux_main_hanche(gabarits, torse, R0, s, origine, sil_bvh)
    jeu_apres = jeux_main_hanche(gabarits, torse, R, s, origine, sil_bvh)
    recherche = recherche_epaules(gabarits, torse, s, origine, d13.JEU_MAIN_HANCHE_MIN_CM, PAS_RECHERCHE_EPAULES)
    delta_min = recherche["delta_jeu_vise_cm"]
    R_prop = d13.Reglages(d13.DECALAGE_GENOU_CM_160, delta_min) if delta_min is not None else None
    jeu_prop = jeux_main_hanche(gabarits, torse, R_prop, s, origine, sil_bvh) if R_prop else None

    # 4. montages dans la scène
    c_apose = collection(sc, "OSS_apose")
    oss_a, P_a = monter(c_apose, gabarits, torse, R, angles, D_oss, mat)
    c_corps = collection(sc, "OSS_bras_au_corps")
    oss_c, P_c = monter(c_corps, gabarits, torse, R, (0.0, 0.0), D_oss, mat, suffixe="~corps")
    c_avant = collection(sc, "OSS_bras_au_corps_sans_elargissement")  # pour situer l'épaule d'origine
    oss_0, P_0 = monter(c_avant, gabarits, torse, R0, (0.0, 0.0), D_oss, mat, suffixe="~origine")
    c_avant.hide_render = True
    art_a, art_c, art_0 = articulations(oss_a, P_a), articulations(oss_c, P_c), articulations(oss_0, P_0)
    art_p = None
    if R_prop is not None and R_prop != R:
        c_prop = collection(sc, "OSS_bras_au_corps_propose")  # proposition : δ qui donne le jeu visé
        oss_p, P_p = monter(c_prop, gabarits, torse, R_prop, (0.0, 0.0), D_oss, mat, suffixe="~propose")
        art_p = articulations(oss_p, P_p)
    for o in gabarits.values():
        bpy.data.objects.remove(o, do_unlink=True)

    # 5. contrôles
    erreurs = []
    # 5a. genou : axe du clip de genou (milieu des deux axes) contre axe de la silhouette
    z_genou_sil = m["mesures"]["hauteur_genou"]
    genou = {c: {"z_ossature_cm": round(art_a[f"genou.{c}"].z, 4), "z_silhouette_cm": round(z_genou_sil, 4),
                 "ecart_residuel_cm": round(art_a[f"genou.{c}"].z - z_genou_sil, 4)} for c, _ in COTES}
    for c, g in genou.items():
        if abs(g["ecart_residuel_cm"]) > d13.TOLERANCE_GENOU_CM:
            erreurs.append(f"genou {c} : écart résiduel {g['ecart_residuel_cm']} cm > {d13.TOLERANCE_GENOU_CM}")
    # 5b. pose : angle appliqué = angle mesuré, longueurs épaule->poignet égales, colinéarité
    pose = {"angle_bras_mesure_deg": round(angle_bras, 4), "angle_avant_bras_mesure_deg": round(angle_avant, 4)}
    for c, sg in COTES:
        ms = m if c == "L" else m_d
        e, co, p = art_a[f"epaule.{c}"], art_a[f"coude.{c}"], art_a[f"poignet.{c}"]
        e0, co0, p0 = (Vector(ms["details"][k]) for k in ("epaule_apose_xyz", "coude_apose_xyz", "poignet_apose_xyz"))
        if c == "R":
            e0, co0, p0 = (Vector((-v.x, v.y, v.z)) for v in (e0, co0, p0))

        def axe(inst, r1, r2):
            a = repere_scene(oss_a[inst], P_a[inst], r1)
            b = repere_scene(oss_a[inst], P_a[inst], r2)
            return sil.angle_frontal(Vector((sg * (a.x - D_oss[0]), a.y, a.z)), Vector((sg * (b.x - D_oss[0]), b.y, b.z)))
        loc = [Vector((sg * (v.x - D_oss[0]), v.y, v.z)) for v in (e, co, p)]
        pose[c] = {
            "angle_bras_mesure_silhouette_deg": round(mesure_angles[c][0], 4),
            "angle_avant_bras_mesure_silhouette_deg": round(mesure_angles[c][1], 4),
            "angle_bras_mesure_deg": round(angle_bras, 4),
            "angle_avant_bras_mesure_deg": round(angle_avant, 4),
            # angle de l'axe des pièces posées : siège d'épaule -> œil du coude, œil -> bille du poignet
            "angle_bras_applique_deg": round(axe(f"D13_upper_arm.{c}", "siege_cuvette", "œil"), 4),
            "angle_avant_bras_applique_deg": round(axe(f"D13_forearm.{c}", "œil", "bille"), 4),
            "angle_epaule_poignet_silhouette_deg": round(ms["details"]["angle_epaule_poignet_frontal_deg"], 4),
            "angle_epaule_poignet_ossature_deg": round(sil.angle_frontal(loc[0], loc[2]), 4),
            "distance_epaule_poignet_ossature_cm": round((p - e).length, 4),
            "poignet_ossature_vs_silhouette_cm": round((p - (p0 + Vector(D_oss))).length, 4),
            "poignet_silhouette_xyz": v3(p0 + Vector(D_oss)),
            "coude_silhouette_xyz": v3(co0 + Vector(D_oss)),
            "epaule_silhouette_xyz": v3(e0 + Vector(D_oss)),
        }
        q = pose[c]
        for a_m, a_a in (("angle_bras_mesure_deg", "angle_bras_applique_deg"),
                         ("angle_avant_bras_mesure_deg", "angle_avant_bras_applique_deg")):
            if abs(q[a_m] - q[a_a]) > 1e-3:
                erreurs.append(f"pose {c} : {a_a} {q[a_a]} != {a_m} {q[a_m]}")
        q["ecart_axe_bras_deg"] = round(abs(q["angle_epaule_poignet_ossature_deg"] - q["angle_epaule_poignet_silhouette_deg"]), 4)
        if q["ecart_axe_bras_deg"] > 1.0:
            erreurs.append(f"pose {c} : axe du bras à {q['ecart_axe_bras_deg']}° de la silhouette (> 1°)")
    if abs(pose["L"]["distance_epaule_poignet_ossature_cm"] - pose["R"]["distance_epaule_poignet_ossature_cm"]) > 1e-3:
        erreurs.append("pose : distance épaule -> poignet différente à gauche et à droite")
    # 5c. poignet A-pose sans élargissement (le décollement dû aux épaules)
    P_a0 = {p.instance: p for p in d13.placements(torse, R0, angles)}
    for c, _ in COTES:
        A, t = P_a0[f"D13_hand.{c}"].affine()
        w = Vector(D_oss) + s * (Vector(_mat(A) @ Vector(d13.REPERES[P_a0[f"D13_hand.{c}"].piece]["cuvette"])) + Vector(t))
        pose[c]["poignet_ossature_vs_silhouette_sans_elargissement_cm"] = round(
            (w - Vector(pose[c]["poignet_silhouette_xyz"])).length, 4)
    # 5d. épaules : jeu visé, largeur comparée à la silhouette
    epaules = {
        "constante": "fr3d.exploration.dummy13.ELARGISSEMENT_EPAULES_CM_160",
        "delta_cm_160": R.epaules_cm_160,
        "delta_fraction_h": round(R.epaules_cm_160 / TAILLE, 5),
        "reference": "ossature contre ossature : main <-> frame-hips + pivot de hanche + cuisse, bras le long du corps",
        "delta_sans_contact_cm_160": recherche["delta_sans_contact_cm"],
        "delta_minimal_mesure_cm_160": delta_min,
        "delta_minimal_fraction_h": round(delta_min / TAILLE, 5) if delta_min is not None else None,
        "essais": recherche["essais"],
        "jeu_vise_cm": d13.JEU_MAIN_HANCHE_MIN_CM,
        "valeur_contact": CONTACT,
        "jeu_avant": _arrondir(jeu_avant),
        "jeu_apres": _arrondir(jeu_apres),
        "jeu_avec_delta_minimal": _arrondir(jeu_prop) if jeu_prop else None,
        "clavicule_avec_delta_minimal_cm_160": round(d13.longueur_clavicule(torse, R_prop) * s, 4) if R_prop else None,
        "entraxe_epaules_avec_delta_minimal_cm": round((art_p["epaule.L"] - art_p["epaule.R"]).length, 4) if art_p else None,
        "largeur_hors_tout_avec_delta_minimal_cm": round(_largeur_x(oss_p), 4) if art_p else None,
        "clavicule_avant_cm_160": round(d13.longueur_clavicule(torse, R0) * s, 4),
        "clavicule_apres_cm_160": round(d13.longueur_clavicule(torse, R) * s, 4),
        "entraxe_epaules_avant_cm": round((art_0["epaule.L"] - art_0["epaule.R"]).length, 4),
        "entraxe_epaules_apres_cm": round((art_c["epaule.L"] - art_c["epaule.R"]).length, 4),
        "entraxe_epaules_silhouette_cm": round(m["mesures"]["ecart_centres_epaules"], 4),
        "largeur_epaules_silhouette_cm": round(m["mesures"]["largeur_epaules"], 4),
        "largeur_hors_tout_bras_au_corps_ossature_cm": round(_largeur_x(oss_c), 4),
        "axe_bras_vertical_ecart_deg": round(max(
            abs(math.degrees(math.atan2(abs(art_c[f"poignet.{c}"].x - art_c[f"epaule.{c}"].x),
                                        art_c[f"epaule.{c}"].z - art_c[f"poignet.{c}"].z))) for c, _ in COTES), 6),
    }
    # le poignet en A-pose avec l'élargissement minimal : de combien il s'écarte de celui de la silhouette
    if R_prop is not None:
        P_ap = {p.instance: p for p in d13.placements(torse, R_prop, angles)}
        epaules["poignet_apose_vs_silhouette_avec_delta_minimal_cm"] = {}
        for c, _ in COTES:
            A, t = P_ap[f"D13_hand.{c}"].affine()
            w = Vector(D_oss) + s * (_mat(A) @ Vector(d13.REPERES[P_ap[f"D13_hand.{c}"].piece]["cuvette"]) + Vector(t))
            epaules["poignet_apose_vs_silhouette_avec_delta_minimal_cm"][c] = round(
                (w - Vector(pose[c]["poignet_silhouette_xyz"])).length, 4)
    for c, _ in COTES:
        if R.epaules_cm_160 and jeu_apres[c]["jeu_main_hanche_cm"] < d13.JEU_MAIN_HANCHE_MIN_CM:
            erreurs.append(f"jeu main-hanche {c} : {jeu_apres[c]['jeu_main_hanche_cm']:.3f} cm < "
                           f"{d13.JEU_MAIN_HANCHE_MIN_CM} avec δ = {R.epaules_cm_160}")

    # 6. scène : silhouette opaque à côté, calque sur l'ossature ; sol, lumière, caméras
    s_calque = bpy.data.objects.new("REF_silhouette_calque", s_obj.data.copy())
    s_calque.data.materials.clear()
    s_calque.data.materials.append(materiau_calque("REF_mat_silhouette_calque", (0.86, 0.80, 0.74), OPACITE_CALQUE))
    s_calque.data.transform(Matrix.Translation(Vector(D_oss)))
    s_calque.data.update()
    s_calque.visible_shadow = False
    sc.collection.objects.link(s_calque)
    s_obj.data.materials.append(materiau("REF_mat_silhouette", (0.70, 0.70, 0.70), 0.8))
    s_obj.data.transform(Matrix.Translation((-DECALAGE, -DECALAGE, 0.0)))
    s_obj.data.update()
    eclairage_et_sol(sc)
    pts_oss = [q for o in oss_a.values() for q in sommets_monde(o)]
    pts_sil = sommets_monde(s_obj)
    cams, echelle = cameras(sc, "REF_camera", pts_sil + pts_oss)
    cams_cal, _ = cameras(sc, "REF_camera_calque", sommets_monde(s_calque) + pts_oss, echelle)
    sc.camera = bpy.data.objects["REF_camera_face"]

    # 7. données d'annotation (lues par le script de rendu)
    fig_m = d13.mesures_figurine(torse, R)
    sil_m = m["mesures"]
    retenus = d13.ecarts_retenus(fig_m, sil_m)
    lieux = []
    for r in retenus:
        pts = [art_a[f"{k}.L"] for k in d13.LIEUX_ECART[r["cle"]]]
        # un segment se cercle aux 7/10 vers son bout : le cercle ne recouvre pas celui de son articulation
        p = pts[0] if len(pts) == 1 else pts[0].lerp(pts[1], 0.7)
        lieux.append({**r, "point": v3(p)})
    annot = {
        "apose": {k: v3(v) for k, v in art_a.items()},
        "bras_au_corps": {k: v3(v) for k, v in art_c.items()},
        "bras_au_corps_origine": {k: v3(v) for k, v in art_0.items()},
        "silhouette": {
            **{f"{k}.{c}": pose[c][f"{k}_silhouette_xyz"] for k in ("epaule", "coude", "poignet") for c, _ in COTES},
            **{f"genou.{c}": v3(Vector((sg * m["details"]["genou_xyz"][0], *m["details"]["genou_xyz"][1:])) + Vector(D_oss))
               for c, sg in COTES},
            **{f"cheville.{c}": v3(Vector((sg * m["details"]["cheville_xyz"][0], *m["details"]["cheville_xyz"][1:]))
                                   + Vector(D_oss)) for c, sg in COTES},
        },
        "ecarts_retenus": lieux,
        "pose_angles": [angle_bras, angle_avant],
        "jeux": _jeux_annot(jeu_apres, D_oss),
        "bras_au_corps_propose": {k: v3(v) for k, v in art_p.items()} if art_p else None,
        "jeux_propose": _jeux_annot(jeu_prop, D_oss) if jeu_prop else None,
        "epaules": {"delta_cm": R.epaules_cm_160, "delta_propose_cm": delta_min,
                    "delta_sans_contact_cm": recherche["delta_sans_contact_cm"],
                    "contact": CONTACT},
        "cameras": {"comparaison": cams, "calque": cams_cal},
    }
    t = bpy.data.texts.new("FR3D_annotations")
    t.write(json.dumps(annot, ensure_ascii=False))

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
            "reglages": {"genou_cm_160": R.genou_cm_160, "epaules_cm_160": R.epaules_cm_160},
            "objets_montes": sorted(oss_a),
            **prep,
            "liaisons_controlees": len(d13.liaisons(torse)),
            "liaisons_en_erreur": [],
            "sommet_ossature_cm": round(hi[2], 3),
            "bas_ossature_cm": round(lo[2], 3),
        },
        "genou": genou,
        "pose": pose,
        "epaules": epaules,
        "mesures_figurine_cm_de_figurine": {k: round(v, 4) for k, v in d13.mesures_figurine(torse, R).items()},
        "ecarts_retenus": [{k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()} for r in retenus],
        "cameras": cams,
        "cameras_calque": cams_cal,
        "coques_dans_la_scene": sorted(o.name for o in bpy.data.objects
                                       if "fr3d_source" in o.keys() and d13.classer(o["fr3d_source"]) == d13.COQUE),
        "erreurs": erreurs,
    }
    Path(args.mesures).parent.mkdir(parents=True, exist_ok=True)
    Path(args.mesures).write_text(json.dumps(rapport, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[exploration] silhouette {s_info['hauteur_mesuree_cm']} cm, ossature x{round(s, 6)}, "
          f"genou {genou}, jeu avant {epaules['jeu_avant']}, apres {epaules['jeu_apres']}, delta min {delta_min}")
    if erreurs:
        raise SystemExit("contrôles en échec :\n  - " + "\n  - ".join(erreurs))


def _jeux_annot(j, decal):
    return {c: {"valeur_cm": r["jeu_main_hanche_cm"], "piece": r["piece_la_plus_proche"],
                "points": [v3(Vector(p) + Vector(decal)) for p in r["points"]] if r["points"] else None}
            for c, r in j.items()}


def _mat(A):
    return Matrix((A[0], A[1], A[2]))


def _largeur_x(objets) -> float:
    xs = [q[0] for o in objets.values() for q in sommets_monde(o)]
    return max(xs) - min(xs)


def _arrondir(j):
    return {c: {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k != "points"}
            for c, r in j.items()}


main()

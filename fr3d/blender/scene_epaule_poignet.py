"""Scène FR3DV2-4, étape 3 — épaule B2 et poignet B4 montés sur l'ossature nue de Dummy 13 avec le coude B3,
mesurés os contre os à chaque butée.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/scene_epaule_poignet.py -- \
        --refs C:/Sessions/_refs/fr3dv2-dummy13 --bundle <dossier>/human_base_meshes_bundle.blend \
        --sortie out/epaule_poignet/scene.blend --mesures fr3d/articulations/mesures_b2_b4.json

Ce que fait le script, dans l'ordre :
1. ossature de Dummy 13 nettoyée (fr3d/blender/exploration_dummy13.py, réglages courants) ; la pièce d'épaule
   de Dummy 13 (cuvette + pivot) et le clip de coude ne sont PAS montés ; quatre membrures sont coupées dans
   des plages vides de sommets (plan refusé s'il porte un sommet, coupe refermée, maillage fermé contrôlé) :
   clavicule (la bille part), bras (la fenêtre du pivot part, et l'œil de coude comme pour B3), avant-bras
   (l'œil part comme pour B3 ; sous COUPE_AVANT_BRAS_S, la membrure basse et la bille partent), main (la
   cuvette part) ; les pièces des modules B2, B3, B4 (Python) sont posées à leur place ;
2. butées des modules MESURÉES sur leurs maillages (fr3d.checks.amplitudes, comme le build) ;
3. à chaque butée, sur les maillages posés (arbres BVH) : distance minimale membre / torse, membre / tête,
   membre / clavicule, et pour le poignet main / avant-bras et poignet / corps (main et avant-bras contre torse,
   bassin, cuisse, clavicule exclue, paire nommée — FR3DV2-4 étape 5, PR A) ; première collision du membre
   avec le corps quand on continue le mouvement au-delà de la butée (balayage 1°, dichotomie 0,05°) ;
4. angle de port du coude B3 mesuré sur ses fûts, en extension, prono-supination à fond (pronation, supination) ;
5. corps des planches (trois par planche, une planche par vue), caméras, .blend (produit) et artefact JSON.
Poses : épaule — flexion, extension et abduction coude tendu ; rotations coude fléchi à 90° (avant-bras en
avant, position de mesure clinique « bras au corps ») ; poignet — épaule au repos, coude à 90°.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import bmesh  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

from fr3d import conventions as cv  # noqa: E402
from fr3d.articulations import a1_lombaire as A1  # noqa: E402
from fr3d.articulations import a4_cou as A4  # noqa: E402
from fr3d.articulations import b2_epaule as B2  # noqa: E402
from fr3d.articulations import b3_coude as B3  # noqa: E402
from fr3d.articulations import b4_poignet as B4  # noqa: E402
from fr3d.blender import exploration_dummy13 as ex  # noqa: E402
from fr3d.checks import amplitudes as am  # noqa: E402
from fr3d.checks import coude as cc  # noqa: E402
from fr3d.checks import epaule as ce  # noqa: E402
from fr3d.checks import poignet as cp  # noqa: E402
from fr3d.checks.ossature import declaration as declaration_ossature  # noqa: E402
from fr3d.exploration import dummy13 as d13  # noqa: E402
from fr3d.render.planches import VUES  # noqa: E402

COTES = ("L", "R")
# FR3DV2-4 étape 5, PR B (commit 1) : la scène monte la chaîne ACTUELLE du tronc, celle de l'étape 4 — la taille,
# l'abdomen et le cou de Dummy 13 ne sont plus montés (A1 et A4 les remplacent), la tête est avancée sur l'axe du
# cou. Avant ce commit, la rotation interne d'épaule se mesurait contre un abdomen de Dummy 13 qui n'existe plus.
RETIRES = ("D13_waist", "D13_abdomen", "D13_neck")
TORSE = ("D13_chest", "D13_hips")
TETE = ("D13_head",)
PAS_BALAYAGE = 2.0
PRECISION = 0.05
AU_DELA_DEG = 60.0          # balayage du membre au-delà de la butée, pour trouver la collision avec le corps
NIVEAUX = ("humerus", "avant_bras", "radius", "carpe", "main")
ECART = 135.0               # cm entre deux corps d'une planche (place des titres et des cercles)
RESOLUTION = (2880, 1640)   # trois corps entiers côte à côte
PART_CORPS = 0.70

# Planches : trois corps par planche, chaque corps porte une pose par côté (G = gauche du personnage)
PLANCHES = {
    "epaule": (
        {"L": ("epaule", "flexion"), "R": ("epaule", "extension")},
        {"L": ("epaule", "abduction"), "R": ("epaule", "rotation_externe")},
        {"L": ("epaule", "rotation_interne"), "R": None},
    ),
    "poignet": (
        {"L": ("poignet", "flexion"), "R": ("poignet", "extension")},
        {"L": ("poignet", "inclinaison_radiale"), "R": ("poignet", "inclinaison_cubitale")},
        {"L": ("poignet", "pronation"), "R": ("poignet", "supination")},
    ),
}


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--refs", required=True)
    p.add_argument("--bundle", required=True)
    p.add_argument("--sortie", required=True)
    p.add_argument("--mesures", required=True)
    return p.parse_args(argv)


# ------------------------------------------------------------------------------------ coupes
def couper(gabarit, y0: float, garder: float, tol: float, co=None, axe: int = 1) -> dict:
    """Coupe au plan local y = y0 (ou x / z = y0 selon `axe`), garde le côté `garder` (+1 : au-delà de y0),
    referme. `co` : coordonnées locales à utiliser (déjà étirées). Échoue si un sommet est à moins de `tol` du plan
    ou si le résultat n'est pas fermé."""
    o = gabarit.copy()
    o.data = gabarit.data.copy()
    if co is not None:
        o.data.vertices.foreach_set("co", co.ravel())
        o.data.update()
    c0 = ex.coords_locales(o)
    if np.any(np.abs(c0[:, axe] - y0) < tol):
        raise RuntimeError(f"{gabarit.name} : un sommet à moins de {tol} cm du plan {'xyz'[axe]} = {y0}")
    n = [0.0, 0.0, 0.0]
    n[axe] = 1.0
    bm = bmesh.new()
    bm.from_mesh(o.data)
    r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-7,
                               plane_co=tuple(y0 * v for v in n), plane_no=tuple(n),
                               clear_inner=garder > 0, clear_outer=garder < 0)
    bord = [e for e in bm.edges if e.is_boundary]
    from fr3d.blender.scene_coude import _boucles
    boucles = _boucles(bord)
    bmesh.ops.holes_fill(bm, edges=bord, sides=0)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    ferme = all(e.is_manifold for e in bm.edges)
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    if not ferme or not r["geom_cut"]:
        raise RuntimeError(f"{gabarit.name} : coupe y = {y0} non refermée")
    reste = ex.coords_locales(o)
    if np.any(garder * (reste[:, axe] - y0) < -1e-5):
        raise RuntimeError(f"{gabarit.name} : matière au-delà du plan {'xyz'[axe]} = {y0}")
    return {"objet": o, "plan_y_local_cm_figurine": round(y0, 5), "boucles_de_coupe": boucles, "ferme": ferme,
            "sommets_apres": len(o.data.vertices)}


def preparer_coupes(gabarits) -> tuple[dict, dict]:
    s = B3.echelle()
    P = {p.instance: p for p in d13.placements()}
    cl = couper(gabarits["dummy13/frame-clavicle-2x"], B2.COUPE_CLAVICULE_Y, -1.0, 0.005)
    b1 = couper(gabarits["dummy13/frame-upper-arm-2x"], B3.COUPE_OEIL["bras"], +1.0, 0.02)
    b2 = couper(b1["objet"], B2.COUPE_BRAS_Y, -1.0, 0.02)
    bpy.data.objects.remove(b1["objet"], do_unlink=True)
    a1 = couper(gabarits["dummy13/frame-forearm-2x"], -B3.COUPE_OEIL["avant_bras"], -1.0, 0.02)
    co = ex.etirer_np(ex.coords_locales(a1["objet"]), P["D13_forearm.L"].etir)   # étirement de l'ossature réglée
    y_av = -(B4.COUPE_AVANT_BRAS_S / s - d13.ENTRAXE_CHARNIERE / 2)
    a2 = couper(a1["objet"], y_av, +1.0, 0.02, co)
    bpy.data.objects.remove(a1["objet"], do_unlink=True)
    mains = {k: couper(gabarits[f"dummy13/hand-open-{k}"], B4.COUPE_MAIN_Y, +1.0, 0.0008) for k in ("left", "right")}
    objets = {"dummy13/frame-clavicle-2x": cl["objet"], "dummy13/frame-upper-arm-2x": b2["objet"],
              "dummy13/frame-forearm-2x": a2["objet"], "dummy13/hand-open-left": mains["left"]["objet"],
              "dummy13/hand-open-right": mains["right"]["objet"]}
    info = {"clavicule": {k: v for k, v in cl.items() if k != "objet"},
            "bras_coude": {k: v for k, v in b1.items() if k != "objet"},
            "bras_epaule": {k: v for k, v in b2.items() if k != "objet"},
            "avant_bras_coude": {k: v for k, v in a1.items() if k != "objet"},
            "avant_bras_bas": {**{k: v for k, v in a2.items() if k != "objet"}, "note": "plan en coordonnées étirées"},
            "main": {k: {kk: vv for kk, vv in v.items() if kk != "objet"} for k, v in mains.items()}}
    return objets, info


# ------------------------------------------------------------------------------------ chaîne
def rot4(centre, axe, angle_deg) -> np.ndarray:
    O = Vector(centre)
    M = Matrix.Translation(O) @ Matrix.Rotation(math.radians(angle_deg), 4, Vector(axe)) @ Matrix.Translation(-O)
    return np.array(M)


def axes_cote(c):
    mv2 = {m.nom: m for m in B2.MOUVEMENTS}
    mv4 = {m.nom: m for m in B4.MOUVEMENTS}
    return {"epaule": {k: m.axe(c) for k, m in mv2.items()}, "coude": [m for m in B3.MOUVEMENTS if m.nom == "flexion"][0].axe(c),
            "pronation": mv4["pronation"].axe(c), "flexion_poignet": mv4["flexion"].axe(c),
            "radiale": mv4["inclinaison_radiale"].axe(c)}


def matrices(c, pose: dict) -> dict:
    """pose : {"epaule": (mouvement, angle) | None, "coude": °, "prono": ° (+ pronation), "flexion": ° (+ flexion),
    "inclinaison": ° (+ radiale)} -> matrice monde par niveau de la chaîne."""
    ax = axes_cote(c)
    I = np.eye(4)
    T_ep = rot4(B2.centre(c), ax["epaule"][pose["epaule"][0]], pose["epaule"][1]) if pose.get("epaule") else I
    T_co = rot4(B3.centre(c), ax["coude"], pose.get("coude", 0.0))
    W = B4.centre(c)
    T_pr = rot4(W, ax["pronation"], pose.get("prono", 0.0))
    T_fl = rot4(W, ax["flexion_poignet"], pose.get("flexion", 0.0))
    T_dv = rot4(W, ax["radiale"], pose.get("inclinaison", 0.0))
    M = {"fixe": I, "humerus": T_ep}
    M["avant_bras"] = M["humerus"] @ T_co
    M["radius"] = M["avant_bras"] @ T_pr
    M["carpe"] = M["radius"] @ T_fl
    M["main"] = M["carpe"] @ T_dv
    return M


class Element:
    """Un maillage de la scène : coordonnées locales, matrice de base (repos), niveau de chaîne, côté, groupe."""

    def __init__(self, nom, me, base: np.ndarray, niveau: str, cote, groupe: str, mat, source=None):
        self.nom, self.me, self.base, self.niveau, self.cote, self.groupe, self.source = nom, me, base, niveau, cote, groupe, source
        me.materials.clear()
        me.materials.append(mat)
        co = np.zeros(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        self.local = co.reshape(-1, 3)
        me.calc_loop_triangles()
        self.tri = [tuple(t.vertices) for t in me.loop_triangles]

    def monde(self, M: np.ndarray) -> np.ndarray:
        T = M @ self.base
        return self.local @ T[:3, :3].T + T[:3, 3]


def maillage_blender(nom, m):
    me = bpy.data.meshes.new(nom)
    me.from_pydata([tuple(v) for v in m.sommets], [], [tuple(f) for f in m.faces])
    me.validate()
    me.update()
    return me


def elements(coupes, gabarits, mat) -> list[Element]:
    """Toute l'ossature et les trois modules, au repos."""
    s = B3.echelle()
    P = {p.instance: p for p in d13.placements()}
    out = []
    from fr3d.blender import jambes as jb
    for nom, p in sorted(P.items()):
        if nom.startswith(("D13_elbow.", "D13_shoulder.")) or nom in RETIRES or jb.retire(nom):
            continue   # clip de coude (B3), pièce d'épaule (B2), taille / abdomen / cou (A1, A4), hanche / genou /
            #            cheville (C1, C2, C3) : remplacés
        g = coupes.get(p.cle, gabarits[p.cle])
        me = g.data.copy()
        if p.etir is not None and p.cle != "dummy13/frame-forearm-2x" and p.cle not in jb.DEJA_ETIRES:
            co = ex.etirer_np(ex.coords_locales(g), p.etir)
            me.vertices.foreach_set("co", co.ravel())
            me.update()
        A, t = p.affine()
        M = np.array(((A[0][0], A[0][1], A[0][2], t[0]), (A[1][0], A[1][1], A[1][2], t[1]),
                      (A[2][0], A[2][1], A[2][2], t[2]), (0, 0, 0, 1)))
        base = np.array(Matrix.Scale(s, 4)) @ M
        c = nom[-1] if nom[-2:] in (".L", ".R") else None
        niveau, groupe = "fixe", "corps"
        if nom in TORSE:
            groupe = "torse"
        elif nom in TETE:
            groupe = "tete"
            base = np.array(Matrix.Translation(Vector(A4.deplacement_tete()))) @ base   # chaîne cou-tête avancée
        elif nom.startswith("D13_clavicle."):
            groupe = "clavicule"
        elif nom.startswith("D13_upper_arm."):
            niveau, groupe = "humerus", "membre"
        elif nom.startswith(("D13_forearm.", "D13_hand.")):
            niveau = "avant_bras" if nom.startswith("D13_forearm.") else "main"
            groupe = "membre"
            base = rot4(B3.centre(c), cc.axe_port(c), B3.PARAMS.angle_port_deg) @ base   # angle de port (pose B3)
        out.append(Element(nom, me, base, niveau, c, groupe, mat, p.cle))
    for mod in (B2, B3, B4):
        for c in COTES:
            for piece in mod.pieces(c):
                os_ = piece.os.split("_os_")[1].split(".")[0]
                niveau = os_ if os_ in NIVEAUX else "fixe"
                groupe = "membre" if niveau != "fixe" else ("articulation" if mod is B2 else "corps")
                out.append(Element(piece.nom, maillage_blender(piece.nom, piece.maillage), np.eye(4), niveau, c, groupe, mat))
    # la colonne A1 et le cou A4 (étape 4), fixes dans cette scène : le tronc (thorax, lombaires, bassin) est du torse,
    # les cervicales et la tête sont de la tête (comme l'étaient le cou et la tête de Dummy 13)
    for mod in (A1, A4):
        for piece in mod.pieces():
            os_ = piece.os.split("_os_")[1]
            groupe = "tete" if os_ in ("cervicales", "tete") else "torse"
            out.append(Element(piece.nom, maillage_blender(piece.nom, piece.maillage), np.eye(4), "fixe", None, groupe, mat))
    # les jambes C1 / C2 / C3 (étape 5, PR B), fixes dans cette scène : les pièces de C1 fixées au bassin sont du torse
    # (comme la barre de bassin), le reste est du corps
    for piece, niveau, c, groupe, _ in jb.pieces_modules():
        out.append(Element(piece.nom, maillage_blender(piece.nom, piece.maillage), np.eye(4), "fixe", c,
                           "torse" if groupe == "bassin" else "corps", mat))
    return out


# ------------------------------------------------------------------------------------ mesures
# Compteurs du coût BVH (FR3DV2-4 étape 8, PR A, point 4) : lus et remis à zéro par les scènes qui mesurent leur coût.
COMPTEURS = {"bvh_construits": 0, "sommets_bvh": 0, "touche": 0, "touche_bvh": 0, "distance": 0,
             "paires_candidates": 0, "paires_bvh": 0, "find_nearest": 0}


class Solide:
    def __init__(self, el: Element, co: np.ndarray):
        self.el = el
        self.maj(co)

    def maj(self, co):
        self.co = co
        self.lo, self.hi = co.min(0), co.max(0)
        self.bvh = BVHTree.FromPolygons([tuple(v) for v in co], self.el.tri, epsilon=0.0)
        COMPTEURS["bvh_construits"] += 1
        COMPTEURS["sommets_bvh"] += len(co)

    def touche(self, autre) -> bool:
        COMPTEURS["touche"] += 1
        if np.any(self.hi < autre.lo) or np.any(autre.hi < self.lo):
            return False
        COMPTEURS["touche_bvh"] += 1
        return bool(self.bvh.overlap(autre.bvh))


def poser(els, c, pose) -> dict:
    """Solides du côté c posés (l'autre côté au repos)."""
    Mc, M0 = matrices(c, pose), matrices("L", {})
    return {e.nom: Solide(e, e.monde((Mc if e.cote == c else M0)[e.niveau])) for e in els}


def distance(A: list[Solide], B: list[Solide]) -> tuple[float, str | None]:
    """Distance minimale entre deux groupes de solides ; CONTACT (−1) s'ils se coupent."""
    best = (math.inf, None)
    paires = sorted(((float(np.linalg.norm(np.maximum(0, np.maximum(a.lo - b.hi, b.lo - a.hi)))), a, b) for a in A for b in B),
                    key=lambda x: (x[0], x[1].el.nom, x[2].el.nom))
    COMPTEURS["distance"] += 1
    COMPTEURS["paires_candidates"] += len(paires)
    for borne, a, b in paires:
        if borne >= best[0]:
            break
        COMPTEURS["paires_bvh"] += 1
        COMPTEURS["find_nearest"] += len(a.co) + len(b.co)
        d, _ = ex.distance_min(a.co, a.bvh, b.co, b.bvh)
        if d < best[0]:
            best = (d, f"{a.el.nom} / {b.el.nom}")
        if d <= ex.CONTACT:
            break
    return (round(best[0], 4) if best[0] != math.inf else None), best[1]


def membre(sol, c):
    return [s for s in sol.values() if s.el.cote == c and s.el.groupe == "membre"]


def groupe(sol, *noms, cote=None):
    return [s for s in sol.values() if s.el.groupe in noms and (cote is None or s.el.cote in (None, cote))]


def premiere_collision(els, c, pose_base, mouvement, depart, fin) -> float | None:
    """Premier angle (au-delà de `depart`) où le membre du côté c touche le corps (torse, tête, clavicule, bassin,
    jambes, autre bras), les pièces internes de l'articulation exclues. None : aucune jusqu'à `fin`."""
    sol = poser(els, c, pose_base)
    lim = membre(sol, c)
    co0 = [s.co.copy() for s in lim]
    corps = [s for s in sol.values() if s.el.groupe in ("torse", "tete", "clavicule", "corps")
             or (s.el.groupe == "membre" and s.el.cote != c)]
    axe = axes_cote(c)["epaule"][mouvement]

    def contact(t):
        R = rot4(B2.centre(c), axe, t)
        for s, co in zip(lim, co0):
            s.maj(co @ R[:3, :3].T + R[:3, 3])
        return any(a.touche(b) for a in lim for b in corps)
    libre, t = depart, depart + PAS_BALAYAGE
    while t <= fin + 1e-9:
        if contact(t):
            while t - libre > PRECISION:
                mi = (libre + t) / 2
                if contact(mi):
                    t = mi
                else:
                    libre = mi
            return round(libre, 2)
        libre = t
        t += PAS_BALAYAGE
    return None


def angle_port_scene(sol, c) -> float:
    def ax(nom):
        co = sol[cv.nom_piece("sq", "coude", nom, c)].co
        x = co - co.mean(0)
        w, v = np.linalg.eigh(x.T @ x)
        a = v[:, -1]
        return tuple(a if a[2] >= 0 else -a)
    return round(cc.angle_frontal_deg(ax("fut_bras"), ax("fut_avant_bras")), 4)


POSE_COUDE = {"flexion": 0.0, "extension": 0.0, "abduction": 0.0, "rotation_interne": 90.0, "rotation_externe": 90.0}
POIGNET = {"flexion": ("flexion", 1.0), "extension": ("flexion", -1.0), "inclinaison_radiale": ("inclinaison", 1.0),
           "inclinaison_cubitale": ("inclinaison", -1.0), "pronation": ("prono", 1.0), "supination": ("prono", -1.0)}


def pose_de(sujet, mouvement, butees, c) -> dict:
    if sujet == "epaule":
        return {"epaule": (mouvement, butees["B2"][c][mouvement]), "coude": POSE_COUDE[mouvement]}
    cle, sg = POIGNET[mouvement]
    return {"coude": 90.0, cle: sg * butees["B4"][c][mouvement]}


# ------------------------------------------------------------------------------------ planches
def instancier(coll, els, poses: dict, decal, mat, suffixe):
    T = np.array(Matrix.Translation(Vector(decal)))
    M = {c: matrices(c, poses.get(c) or {}) for c in COTES}
    objs = {}
    for e in els:
        o = bpy.data.objects.new(e.nom + suffixe, e.me)
        coll.objects.link(o)
        Mi = M[e.cote or "L"][e.niveau] if e.cote else np.eye(4)
        o.matrix_world = Matrix((T @ Mi @ e.base).tolist())
        o["fr3d_instance"] = e.nom
        if e.source:
            o["fr3d_source_ossature"] = e.source
        objs[e.nom] = o
    return objs


def camera(sc, nom, vue, pts) -> dict:
    d = Vector(VUES[vue]).normalized()
    haut = Vector((0, 0, 1))
    droite = d.cross(haut).normalized()
    us = [Vector(p).dot(droite) for p in pts]
    zs = [p[2] for p in pts]
    w, h = max(us) - min(us), max(zs) - min(zs)
    ratio = RESOLUTION[0] / RESOLUTION[1]
    echelle = max(1.10 * w, h / PART_CORPS * ratio)
    cam = bpy.data.cameras.new(nom)
    cam.type = "ORTHO"
    cam.ortho_scale = echelle
    cam.clip_start = 1.0
    cam.clip_end = 10000.0
    oc = bpy.data.objects.new(nom, cam)
    centre = droite * ((min(us) + max(us)) / 2) + haut * ((min(zs) + max(zs)) / 2 + 0.01 * h)
    oc.location = centre - d * 2000.0
    oc.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(oc)
    return {"objet": nom, "ortho_scale_cm": round(echelle, 3), "resolution": list(RESOLUTION),
            **ex.releve_camera(oc, vue)}


def v3(v):
    return [round(float(x), 4) for x in v]


# ------------------------------------------------------------------------------------ scène
def main():
    a = arguments()
    sc = ex.scene_vide()
    erreurs = []
    s_obj, _, s_info = ex.silhouette(sc, Path(a.bundle), 2)
    bpy.data.objects.remove(s_obj, do_unlink=True)   # la silhouette n'est pas montrée (bras en A-pose : elle gênerait)
    gabarits, prep = ex.preparer_gabarits(Path(a.refs))
    coupes, info_coupes = preparer_coupes(gabarits)
    from fr3d.blender import jambes as jb
    coupes_j, info_j = jb.preparer_coupes(gabarits)   # jambes C1 / C2 / C3 (étape 5, PR B)
    coupes.update(coupes_j)
    info_coupes["jambes"] = info_j
    mat = ex.materiau(cv.MATERIAUX["sq"]["nom"], cv.MATERIAUX["sq"]["couleur"], cv.MATERIAUX["sq"]["rugosite"])
    els = elements(coupes, gabarits, mat)

    # --- 1. butées mesurées sur les modules (comme le build)
    butees = {"B2": {}, "B4": {}}
    premiers = {"B2": {}, "B4": {}}
    for cle, mod in (("B2", B2), ("B4", B4)):
        for c in COTES:
            ms = am.mesurer(mod, c, precision_deg=mod.PRECISION_AMPLITUDE_DEG)
            butees[cle][c] = {m.mouvement: m.butee_deg for m in ms}
            premiers[cle][c] = {}
            for mv in mod.MOUVEMENTS:
                fixes, mobiles = am.separer(mod, c, mv)
                b = butees[cle][c][mv.nom]
                premiers[cle][c][mv.nom] = am.premier_contact(fixes, mobiles, mv.axe(c), b + 0.2, mod.centre(c)) if b else []
    print(f"[epaule_poignet] butées {json.dumps(butees)}")

    # --- 2. repos : aucun contact entre pièces qui ne se touchent pas par conception
    sol0 = poser(els, "L", {})
    d_repos = {c: {"membre_torse": distance(membre(sol0, c), groupe(sol0, "torse"))[0],
                   "membre_tete": distance(membre(sol0, c), groupe(sol0, "tete"))[0],
                   "membre_clavicule": distance(membre(sol0, c), groupe(sol0, "clavicule", cote=c))[0]} for c in COTES}

    # --- 3. épaule : distances à chaque butée, première collision au-delà
    epaule = {}
    for c in COTES:
        epaule[c] = {}
        for mv in B2.MOUVEMENTS:
            pose = pose_de("epaule", mv.nom, butees, c)
            sol = poser(els, c, pose)
            m = membre(sol, c)
            dt, pt = distance(m, groupe(sol, "torse"))
            dh, ph = distance(m, groupe(sol, "tete"))
            dc, pc = distance(m, groupe(sol, "clavicule", cote=c))
            col = premiere_collision(els, c, {"coude": POSE_COUDE[mv.nom]}, mv.nom, 0.0,
                                     butees["B2"][c][mv.nom] + AU_DELA_DEG)
            epaule[c][mv.nom] = {"butee_deg": butees["B2"][c][mv.nom], "coude_deg": POSE_COUDE[mv.nom],
                                 "butee_contact": premiers["B2"][c][mv.nom],
                                 "distances_cm": {"torse": dt, "tete": dh, "clavicule": dc},
                                 "paires_les_plus_proches": {"torse": pt, "tete": ph, "clavicule": pc},
                                 "premiere_collision_corps_deg": col}
            for k, v in (("torse", dt), ("tete", dh)):
                if v is None or v <= 0:
                    erreurs.append(f"épaule {c} {mv.nom} : contact membre / {k} à la butée")
            print(f"[epaule] {c} {mv.nom} : {json.dumps(epaule[c][mv.nom], ensure_ascii=False)}")

    # --- 4. poignet : distances à chaque butée (épaule au repos, coude à 90°)
    poignet = {}
    for c in COTES:
        poignet[c] = {}
        for mv in B4.MOUVEMENTS:
            pose = pose_de("poignet", mv.nom, butees, c)
            sol = poser(els, c, pose)
            # la main (Dummy 13 + fût de la main) contre l'avant-bras : ce qui ne tourne pas dans ce mouvement,
            # pièces internes de l'articulation exclues (leur contact EST la butée, nommé à part)
            main_ = [s for s in sol.values() if s.el.cote == c and (s.el.nom.startswith("D13_hand.")
                                                                    or "_poignet_fut_main" in s.el.nom
                                                                    or "_poignet_col_main" in s.el.nom)]
            fixes = ("avant_bras",) if mv.nom in ("pronation", "supination") else ("avant_bras", "radius")
            avb = [s for s in sol.values() if s.el.cote == c and s.el.niveau in fixes]
            dm, pm = distance(main_, avb)
            # poignet / corps (FR3DV2-4 étape 5, PR A) : la main et l'avant-bras du côté c contre le torse, le bassin
            # et la cuisse — la clavicule n'y est pas (elle touche le bras par conception et masquait la mesure)
            poing = [s for s in sol.values() if s.el.cote == c and s.el.groupe == "membre"
                     and s.el.niveau in cp.NIVEAUX_POIGNET]
            par_cible = {}
            for k, noms in cp.cibles_poignet(c).items():
                dk, pk = distance(poing, [sol[n] for n in noms if n in sol])   # pièces montées (D13_hip : plus depuis C1)
                par_cible[k] = {"cm": dk, "paire": pk}
            kmin = min(par_cible, key=lambda k: (math.inf if par_cible[k]["cm"] is None else par_cible[k]["cm"], k))
            dcps, pcps = par_cible[kmin]["cm"], par_cible[kmin]["paire"]
            # la main seule (ce que le poignet déplace) contre les mêmes cibles : la valeur qui suit la pose
            mains = [s for s in poing if s.el.niveau in cp.NIVEAUX_MAIN]
            dmc, pmc = distance(mains, [sol[n] for v in cp.cibles_poignet(c).values() for n in v if n in sol])
            poignet[c][mv.nom] = {"butee_deg": butees["B4"][c][mv.nom], "butee_contact": premiers["B4"][c][mv.nom],
                                  "distances_cm": {"main_avant_bras": dm, "poignet_corps": dcps, "main_corps": dmc},
                                  "paires_les_plus_proches": {"main_avant_bras": pm, "poignet_corps": pcps,
                                                              "main_corps": pmc},
                                  "poignet_corps_par_cible": par_cible}
            for k, v in (("main / avant-bras", dm), ("poignet / corps", dcps), ("main / corps", dmc)):
                if v is None or v <= 0:
                    erreurs.append(f"poignet {c} {mv.nom} : contact {k} à la butée")
            erreurs += [f"poignet {c} {mv.nom} : {e}" for e in cp.controle_poignet_corps(poignet[c][mv.nom], c)]
            print(f"[poignet] {c} {mv.nom} : {json.dumps(poignet[c][mv.nom], ensure_ascii=False)}")

    # --- 5. coude B3 dans la scène, prono-supination à fond
    b3 = {}
    for c in COTES:
        b3[c] = {"extension_deg": angle_port_scene(poser(els, c, {}), c),
                 "pronation_deg": angle_port_scene(poser(els, c, {"prono": butees["B4"][c]["pronation"]}), c),
                 "supination_deg": angle_port_scene(poser(els, c, {"prono": -butees["B4"][c]["supination"]}), c)}
        for k, v in b3[c].items():
            if abs(v - cc.CIBLE_ANGLE_PORT_DEG) > cc.TOLERANCE_ANGLE_PORT_DEG:
                erreurs.append(f"B3 {c} : angle de port {k} {v}°")

    # --- 6. planches : trois corps par planche et par vue
    ex.eclairage_et_sol(sc)
    cams, annot = {}, {"planches": {}}
    for sujet, corps in PLANCHES.items():
        annot["planches"][sujet] = {}
        for vue in ("face", "trois-quarts", "profil"):
            d = Vector(VUES[vue]).normalized()
            droite = d.cross(Vector((0, 0, 1))).normalized()
            pts, corps_annot = [], []
            for i, spec in enumerate(corps):
                dec = tuple(droite * ((i - 1) * ECART))
                coll = ex.collection(sc, f"PL_{sujet}_{vue}_{i}")
                poses = {c: pose_de(*spec[c], butees, c) if spec[c] else {} for c in COTES}
                objs = instancier(coll, els, poses, dec, mat, f"~{sujet}_{vue}_{i}")
                pts += [q for o in objs.values() if o.get("fr3d_source_ossature") for q in ex.sommets_monde(o)]
                D = Vector(dec)
                M = {c: matrices(c, poses[c]) for c in COTES}

                def art(c, p, niveau):
                    q = M[c][niveau] @ np.array([*p, 1.0])
                    return v3(Vector(q[:3]) + D)
                ann = {"decalage": list(dec), "poses": {}, "art": {}}
                for c in COTES:
                    ann["art"][f"epaule.{c}"] = art(c, B2.centre(c), "fixe")
                    ann["art"][f"coude.{c}"] = art(c, B3.centre(c), "humerus")
                    ann["art"][f"poignet.{c}"] = art(c, B4.centre(c), "radius")
                    r = B4.repere_gauche()
                    sg = 1.0 if c == "L" else -1.0
                    man = tuple(r["O"][k] + r["u"][k] * sum(B4.PARAMS.s_secteur) / 2 for k in range(3))
                    ann["art"][f"manchon.{c}"] = art(c, (sg * man[0], man[1], man[2]), "avant_bras")
                    tete = tuple(r["W"][k] + r["u"][k] * 6.0 for k in range(3))
                    ann["art"][f"main.{c}"] = art(c, (sg * tete[0], tete[1], tete[2]), "main")
                    if spec[c]:
                        ann["poses"][c] = {"sujet": spec[c][0], "mouvement": spec[c][1],
                                           "butee_deg": butees["B2" if spec[c][0] == "epaule" else "B4"][c][spec[c][1]]}
                corps_annot.append(ann)
            cam = camera(sc, f"REF_camera_{sujet}_{vue}", vue, pts)
            cams[f"{sujet}_{vue}"] = cam
            annot["planches"][sujet][vue] = corps_annot
    for o in list(gabarits.values()) + list(coupes.values()):
        bpy.data.objects.remove(o, do_unlink=True)
    sc.render.resolution_x, sc.render.resolution_y = RESOLUTION
    annot.update({"cameras": cams, "epaule": epaule, "poignet": poignet, "b3": b3, "butees": butees})
    t = bpy.data.texts.new("FR3D_epaule_poignet")
    t.write(json.dumps(annot, ensure_ascii=False))
    sortie = Path(a.sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(sortie.resolve()), compress=True)

    rapport = {
        "ticket": "FR3DV2-4",
        "etape": "3 — épaule B2 et poignet B4 (prono-supination dans l'avant-bras)",
        "blender": bpy.app.version_string,
        "script": "fr3d/blender/scene_epaule_poignet.py",
        "silhouette": {"hauteur_mesuree_cm": s_info["hauteur_mesuree_cm"], "bundle_sha256": ex.sha256(Path(a.bundle))},
        "parametres": ce.parametres_scene(),
        "ossature": {**declaration_ossature([e.nom for e in els]),
                     "reglages": d13.reglages_dict(), "coupes": info_coupes, "retires": list(RETIRES),
                     "tronc": "colonne A1 + cou A4 (étape 4), tête avancée sur l'axe du cou",
                     "piece_epaule_dummy13_montee": False, "clip_de_coude_monte": False,
                     "coques_dans_la_scene": sorted(o.name for o in bpy.data.objects if "fr3d_source" in o.keys()
                                                    and d13.classer(o["fr3d_source"]) == d13.COQUE),
                     **{k: v for k, v in prep.items() if k != "attaches"}},
        "valeur_contact": ex.CONTACT,
        "hauteur_reference_cm": d13.TAILLE_REFERENCE_CM,
        "butees_modules_deg": butees,
        "repos": d_repos,
        "epaule": epaule,
        "poignet": poignet,
        "b3_dans_la_scene": b3,
        "cameras": cams,
        "erreurs": erreurs,
    }
    Path(a.mesures).parent.mkdir(parents=True, exist_ok=True)
    Path(a.mesures).write_text(json.dumps(rapport, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[epaule_poignet] erreurs : {erreurs}")
    if erreurs:
        raise SystemExit("contrôles en échec :\n  - " + "\n  - ".join(erreurs))


if __name__ == "__main__":
    main()

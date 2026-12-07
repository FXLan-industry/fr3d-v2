"""Scène FR3DV2-4 — le coude à axe incliné monté sur l'ossature nue de Dummy 13, mesuré os contre os.

SCÈNE HISTORIQUE, GELÉE (FR3DV2-4 étape 8, PR A ; docs/FR3DV2-4-etape8-pr-a.md § 5) : elle monte l'avant-bras et la main
de Dummy 13 en un bloc rigide, sans B4, et prend le poignet sur le repère `cuvette` de la main de Dummy 13. Son
artefact est contrôlé par son empreinte (fr3d.checks.ossature) ; l'angle de port et le jeu main–hanche sont mesurés
dans la scène pivot (fr3d/blender/scene_mains.py). Elle refuse de tourner sans `--rejouer-historique`.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/scene_coude.py -- \
        --refs C:/Sessions/_refs/fr3dv2-dummy13 \
        --bundle <dossier>/human_base_meshes_bundle.blend \
        --sortie out/coude/scene-coude.blend --mesures fr3d/articulations/mesures_b3_coude.json

Ce que fait le script, dans l'ordre :
1. silhouette 1,60 m (calque) et ossature de Dummy 13 nettoyée, comme FR3DV2-15
   (fr3d/blender/exploration_dummy13.py, réglages de la passe 3, épaules et bassin inchangés) ;
2. le coude de Dummy 13 (clip en C double) n'est PAS monté ; l'œil de charnière au bout du bras et
   de l'avant-bras est coupé (plans locaux B3.COUPE_OEIL, dans des plages vides de sommets, coupe
   refermée par une face, maillage fermé contrôlé) ; les pièces du module B3 (Python,
   fr3d/articulations/b3_coude.py) sont posées à leur place ;
3. poses : extension (angle de port), 90°, flexion maximale — l'avant-bras de Dummy 13, la main et
   les pièces mobiles du module tournent ensemble autour de l'axe de la charnière ;
4. mesures sur les maillages posés : angle de port (axes principaux des fûts), jeu main–hanche os
   contre os (arbres BVH), flexion maximale = premier contact de la chaîne de l'avant-bras avec le
   reste de l'ossature (balayage 1°, puis dichotomie à 0,05°), centroïde de la main à cette butée ;
5. caméras, annotations, .blend (produit, non versionné) et artefact JSON (versionné).
La main, l'épaule et le bassin ne sont pas modifiés (FR3DV2-4 : chantiers séparés).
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
from fr3d.articulations import b3_coude as B3  # noqa: E402
from fr3d.blender import exploration_dummy13 as ex  # noqa: E402
from fr3d.checks import coude as cc  # noqa: E402
from fr3d.checks.ossature import HISTORIQUE  # noqa: E402
from fr3d.checks.ossature import declaration as declaration_ossature  # noqa: E402
from fr3d.exploration import dummy13 as d13  # noqa: E402

COTES = ("L", "R")
BASSIN = ("D13_hips", "D13_hip.{c}", "D13_thigh.{c}")
AVANT_BRAS = ("D13_forearm.{c}", "D13_hand.{c}")
PAS_BALAYAGE = 1.0
PRECISION_BUTEE = 0.05
COUPES = {"frame-upper-arm-2x": ("bras", +1.0), "frame-forearm-2x": ("avant_bras", -1.0)}  # signe : côté gardé


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--refs", required=True)
    p.add_argument("--bundle", required=True)
    p.add_argument("--sortie", required=True)
    p.add_argument("--mesures", required=True)
    p.add_argument("--rejouer-historique", action="store_true",
                   help="scène historique, gelée (FR3DV2-4 étape 8) : refuse de tourner sans ce drapeau")
    a = p.parse_args(argv)
    if not a.rejouer_historique:
        raise SystemExit(f"scène historique, gelée : {HISTORIQUE} (--rejouer-historique pour passer outre)")
    return a


# ------------------------------------------------------------------------------------ coupe des œils
def couper_oeil(gabarit, segment: str, signe: float) -> dict:
    """Coupe la membrure au plan y = signe × COUPE_OEIL[segment] (repère local, cm de figurine), garde le
    côté `signe`, referme la coupe. Échoue si le plan porte un sommet ou si le maillage n'est pas fermé."""
    y0 = signe * B3.COUPE_OEIL[segment]
    co = ex.coords_locales(gabarit)
    if np.any(np.abs(co[:, 1] - y0) < 0.02):
        raise RuntimeError(f"{gabarit.name} : des sommets à moins de 0,2 mm du plan de coupe y = {y0}")
    o = gabarit.copy()
    o.data = gabarit.data.copy()
    bm = bmesh.new()
    bm.from_mesh(o.data)
    n_avant = len(bm.verts)
    r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6,
                               plane_co=(0.0, y0, 0.0), plane_no=(0.0, 1.0, 0.0),
                               clear_inner=signe > 0, clear_outer=signe < 0)
    bord = [e for e in bm.edges if e.is_boundary]
    boucles = _boucles(bord)
    bmesh.ops.holes_fill(bm, edges=bord, sides=0)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    ferme = all(e.is_manifold for e in bm.edges)
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    if not ferme or not r["geom_cut"]:
        raise RuntimeError(f"{gabarit.name} : coupe non refermée (variété ouverte)")
    reste = ex.coords_locales(o)
    if np.any(signe * (reste[:, 1] - y0) < -1e-5):
        raise RuntimeError(f"{gabarit.name} : il reste de la matière au-delà du plan de coupe")
    return {"objet": o, "plan_y_local_cm_figurine": y0, "sommets_avant": n_avant, "sommets_apres": len(o.data.vertices),
            "boucles_de_coupe": boucles, "ferme": ferme}


def _boucles(aretes) -> int:
    voisins = {}
    for e in aretes:
        a, b = (v.index for v in e.verts)  # ordre-sommets: ok composantes connexes, résultat = un compte
        voisins.setdefault(a, set()).add(b)
        voisins.setdefault(b, set()).add(a)
    vus, n = set(), 0
    for v in sorted(voisins):
        if v in vus:
            continue
        n += 1
        pile = [v]
        while pile:
            x = pile.pop()
            if x not in vus:
                vus.add(x)
                pile.extend(voisins[x] - vus)
    return n


# ------------------------------------------------------------------------------------ montage
def pose(o_pt, axe, angle_deg) -> Matrix:
    O = Vector(o_pt)
    return Matrix.Translation(O) @ Matrix.Rotation(math.radians(angle_deg), 4, Vector(axe)) @ Matrix.Translation(-O)


def objet_maillage(nom, m, mat, coll):
    me = bpy.data.meshes.new(nom)
    me.from_pydata([tuple(v) for v in m.sommets], [], [tuple(f) for f in m.faces])
    me.validate()
    me.update()
    me.materials.append(mat)
    o = bpy.data.objects.new(nom, me)
    coll.objects.link(o)
    return o


def coupes_jambes(gabarits) -> dict:
    """Les coupes de fr3d.blender.jambes (bassin, cuisse, tibia), au format de `couper_oeil` (clé = pièce)."""
    from fr3d.blender import jambes as jb
    objets, _ = jb.preparer_coupes(gabarits)
    return {cle.split("/")[1]: {"objet": o, "jambes": True} for cle, o in objets.items()}


def monter(coll, gabarits, coupes, mat, module, angle_port: float, flexion: float, suffixe: str,
           reglages: d13.Reglages = d13.REGLAGES, decal=(0.0, 0.0, 0.0), jambes: bool = True) -> dict:
    """L'ossature bras le long du corps, sans clip de coude, œils coupés, module posé.

    `reglages` : l'état de l'ossature (FR3DV2-4 longueurs : avant / après la correction du fémur) ; le bras
    n'en dépend pas (le torse ne bouge pas), le module reste au même centre. `decal` : translation de tout
    le montage (planches côte à côte), appliquée après la pose.
    `jambes` (FR3DV2-4 étape 5, PR B) : hanche, genou, cheville C1 / C2 / C3 à la place de ceux de Dummy 13
    (`coupes` contient alors les coupes de `coupes_jambes`) ; False : les jambes de Dummy 13 de l'époque.
    Renvoie {instance: (objet, mobile_du_cote | None)} ; instances du module : nom de pièce."""
    from fr3d.blender import jambes as jb
    f = d13.figurine(reglages=reglages)
    s = d13.TAILLE_REFERENCE_CM / f.hauteur
    P = {p.instance: p for p in d13.placements(reglages=reglages)}
    if any(abs(a - b) > 1e-9 for a, b in zip(f.reperes["coude"], d13.figurine().reperes["coude"])):
        raise RuntimeError("le coude de ces réglages n'est pas au centre du module B3")
    T = Matrix.Translation(Vector(decal))
    objets = {}
    poses = {}
    for c in COTES:
        O = module.centre(c)
        flex = [m for m in module.MOUVEMENTS if m.nom == "flexion"][0].axe(c)
        poses[c] = (pose(O, flex, flexion), pose(O, cc.axe_port(c), angle_port))
    from fr3d.articulations import a4_cou as A4
    tronc_actuel = ("D13_waist", "D13_abdomen", "D13_neck")   # A1 et A4 les remplacent (étape 4)
    for nom, p in sorted(P.items()):
        if nom.startswith("D13_elbow.") or (jambes and (jb.retire(nom) or nom in tronc_actuel)):
            continue  # l'ancien coude (clip en C double), la hanche, le genou, la cheville de Dummy 13 : remplacés ;
            #           avec les jambes C1 / C2 / C3 (PR B), toute la chaîne actuelle : colonne A1, cou A4
        de_jambe = coupes.get(p.piece, {}).get("jambes", False)
        g = coupes[p.piece]["objet"] if p.piece in coupes and (jambes or not de_jambe) else gabarits[p.cle]
        o = g.copy()
        o.data = g.data.copy()
        if p.etir is not None and not (jambes and de_jambe and p.cle in jb.DEJA_ETIRES):
            co = ex.etirer_np(ex.coords_locales(o), p.etir)
            o.data.vertices.foreach_set("co", co.ravel())
            o.data.update()
        o.name = nom + suffixe
        coll.objects.link(o)
        A, t = p.affine()
        M = Matrix(((A[0][0], A[0][1], A[0][2], t[0]), (A[1][0], A[1][1], A[1][2], t[1]),
                    (A[2][0], A[2][1], A[2][2], t[2]), (0, 0, 0, 1)))
        base = Matrix.Scale(s, 4) @ M
        cote = nom[-1] if nom[-2:] in (".L", ".R") else None
        mobile = cote if any(nom == a.format(c=cote) for a in AVANT_BRAS) else None
        if mobile:
            pf, pp = poses[mobile]
            base = pf @ pp @ base
        if jambes and nom == "D13_head":
            base = Matrix.Translation(Vector(A4.deplacement_tete())) @ base   # tête avancée sur l'axe du cou (étape 4)
        o.matrix_world = T @ base
        o.data.materials.clear()
        o.data.materials.append(mat)
        o["fr3d_instance"] = nom
        objets[nom] = (o, mobile)
    for c in COTES:
        pf, _ = poses[c]
        for piece in module.pieces(c):
            o = objet_maillage(piece.nom + suffixe, piece.maillage, mat, coll)
            mobile = c if piece.os.startswith("FR2_os_avant_bras") else None
            o.matrix_world = T @ pf if mobile else T
            objets[piece.nom] = (o, mobile)
    if jambes:   # C1, C2, C3, et la colonne A1 et le cou A4, fixes dans cette scène
        from fr3d.articulations import a1_lombaire as A1
        for piece in A1.pieces() + A4.pieces():
            o = objet_maillage(piece.nom + suffixe, piece.maillage, mat, coll)
            o.matrix_world = T
            objets[piece.nom] = (o, None)
        for piece, *_ in jb.pieces_modules():
            o = objet_maillage(piece.nom + suffixe, piece.maillage, mat, coll)
            o.matrix_world = T
            objets[piece.nom] = (o, None)
    bpy.context.view_layer.update()
    return objets


def bassin(objets, c) -> list[str]:
    """Le bassin et la cuisse du côté c, tels qu'ils sont montés : barre de bassin et cuisse de Dummy 13, pièce de
    hanche de Dummy 13 (jambes d'avant la PR B) ou pièces de C1 et chape du genou C2 portées par le fémur."""
    from fr3d.articulations import c1_hanche as C1
    from fr3d.articulations import c2_genou as C2
    noms = [b.format(c=c) for b in BASSIN] + [p.nom for p in C1.pieces(c)] + \
        [p.nom for p in C2.pieces(c) if p.os.startswith("FR2_os_femur")]
    return [n for n in noms if n in objets]


def coords_monde(o) -> np.ndarray:
    co = ex.coords_locales(o)
    M = np.array(o.matrix_world)
    return co @ M[:3, :3].T + M[:3, 3]


def triangles(o):
    o.data.calc_loop_triangles()
    return [tuple(t.vertices) for t in o.data.loop_triangles]


class Solide:
    def __init__(self, o, co=None):
        self.o = o
        self.tri = triangles(o)
        self.maj(coords_monde(o) if co is None else co)

    def maj(self, co):
        self.co = co
        self.lo, self.hi = co.min(0), co.max(0)
        self.bvh = BVHTree.FromPolygons([tuple(v) for v in co], self.tri, epsilon=0.0)

    def touche(self, autre) -> bool:
        if np.any(self.hi < autre.lo) or np.any(autre.hi < self.lo):
            return False
        return bool(self.bvh.overlap(autre.bvh))


def centroide(co, tri) -> np.ndarray:
    t = co[np.array(tri)]
    v = np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])) / 6.0
    return (v[:, None] * t.sum(1) / 4.0).sum(0) / v.sum()


def axe_principal(co) -> np.ndarray:
    c = co - co.mean(0)
    w, v = np.linalg.eigh(c.T @ c)
    a = v[:, -1]
    return a if a[2] >= 0 else -a


def repere(objets, P, inst, nom) -> Vector:
    o, _ = objets[inst]
    return o.matrix_world @ Vector(P[inst].local(d13.REPERES[P[inst].piece][nom]))


# ------------------------------------------------------------------------------------ mesures
def jeu_main_hanche(objets, c) -> dict:
    noms = bassin(objets, c)
    sol = {k: Solide(objets[k][0]) for k in noms + [a.format(c=c) for a in AVANT_BRAS]}
    main = sol[f"D13_hand.{c}"]
    best = (math.inf, None, None)
    for k in noms:
        d, paire = ex.distance_min(main.co, main.bvh, sol[k].co, sol[k].bvh)
        if d < best[0]:
            best = (d, paire, k)
    av = [Solide(objets[k][0]) for k, (o, m) in objets.items() if m == c and k != f"D13_hand.{c}"]
    jav = min(ex.distance_min(a.co, a.bvh, sol[k].co, sol[k].bvh)[0] for a in av for k in noms)
    return {"jeu_main_hanche_cm": round(best[0], 4), "piece_la_plus_proche": best[2],
            "points": [list(map(float, best[1][0])), list(map(float, best[1][1]))] if best[1] else None,
            "jeu_avant_bras_hanche_cm": round(jav, 4)}


def flexion_max(objets, module, c) -> dict:
    """Premier contact de la chaîne de l'avant-bras (côté c) avec le reste de l'ossature."""
    O = Vector(module.centre(c))
    axe = Vector([m for m in module.MOUVEMENTS if m.nom == "flexion"][0].axe(c))
    mob = {k: Solide(o) for k, (o, m) in objets.items() if m == c}
    fix = {k: Solide(o) for k, (o, m) in objets.items() if m != c}
    co0 = {k: s.co.copy() for k, s in mob.items()}

    def contacts(t):
        R = np.array(Matrix.Rotation(math.radians(t), 3, axe))
        out = []
        for k, s in mob.items():
            s.maj((co0[k] - np.array(O)) @ R.T + np.array(O))
            out += [f"{k} / {j}" for j, f in fix.items() if s.touche(f)]
        return sorted(out)
    if contacts(0.0):
        raise RuntimeError(f"{c} : contact au repos {contacts(0.0)}")
    libre, butee, t = 0.0, None, PAS_BALAYAGE
    while t <= 180.0 + 1e-9:
        if contacts(t):
            butee = t
            break
        libre = t
        t += PAS_BALAYAGE
    if butee is None:
        raise RuntimeError(f"{c} : aucune butée de flexion jusqu'à 180°")
    while butee - libre > PRECISION_BUTEE:
        mi = (libre + butee) / 2
        if contacts(mi):
            butee = mi
        else:
            libre = mi
    premier = contacts(butee)
    contacts(libre)
    main = mob[f"D13_hand.{c}"]
    h = centroide(main.co, main.tri)
    return {"flexion_deg": round(libre, 2), "premier_contact": premier, "centroide_main": [round(float(x), 4) for x in h]}


# ------------------------------------------------------------------------------------ scène
def main():
    a = arguments()
    sc = ex.scene_vide()
    s_obj, s_pts, s_info = ex.silhouette(sc, Path(a.bundle), 2)
    gabarits, prep = ex.preparer_gabarits(Path(a.refs))
    coupes = {}
    for piece, (segment, signe) in COUPES.items():
        coupes[piece] = couper_oeil(gabarits[f"dummy13/{piece}"], segment, signe)
    coupes.update(coupes_jambes(gabarits))   # hanche, genou, cheville C1 / C2 / C3 (étape 5, PR B)
    mat = ex.materiau(cv.MATERIAUX["sq"]["nom"], cv.MATERIAUX["sq"]["couleur"], cv.MATERIAUX["sq"]["rugosite"])
    P = {p.instance: p for p in d13.placements()}
    alpha = B3.PARAMS.angle_port_deg
    erreurs = []

    # --- 1. extension, angle de port 0 (charnière plane) puis 15° : jeu main–hanche
    plan = cc.variante(B3, angle_port_deg=0.0)
    jeux = {}
    for etat, mod, ap in (("plan", plan, 0.0), ("coude", B3, alpha)):
        coll = ex.collection(sc, f"COUDE_{etat}")
        objs = monter(coll, gabarits, coupes, mat, mod, ap, 0.0, f"~{etat}")
        jeux[etat] = {c: jeu_main_hanche(objs, c) for c in COTES}
        if etat == "coude":
            ext = objs
        else:
            coll.hide_render = True

    # --- 2. angle de port mesuré sur les maillages posés (fûts du module ; et repères de Dummy 13)
    angle = {}
    for c in COTES:
        fb = axe_principal(coords_monde(ext[cv.nom_piece("sq", "coude", "fut_bras", c)][0]))
        fa = axe_principal(coords_monde(ext[cv.nom_piece("sq", "coude", "fut_avant_bras", c)][0]))
        ep, po = repere(ext, P, f"D13_shoulder.{c}", "cuvette"), repere(ext, P, f"D13_hand.{c}", "cuvette")
        O = Vector(B3.centre(c))
        angle[c] = {"futs_deg": round(cc.angle_frontal_deg(tuple(fb), tuple(fa)), 4),
                    "epaule_coude_poignet_deg": round(cc.angle_frontal_deg(tuple(ep - O), tuple(O - po)), 4)}
        if abs(angle[c]["futs_deg"] - cc.CIBLE_ANGLE_PORT_DEG) > cc.TOLERANCE_ANGLE_PORT_DEG:
            erreurs.append(f"{c} : angle de port mesuré dans la scène {angle[c]}")

    # --- 3. flexion maximale de la chaîne entière, puis les poses 90° et max
    fmax = {}
    for c in COTES:
        r = flexion_max(ext, B3, c)
        ep = repere(ext, P, f"D13_shoulder.{c}", "cuvette")
        h = r["centroide_main"]
        r.update({"centre_epaule": [round(x, 4) for x in ep], "en_avant_cm": round(ep.y - h[1], 4),
                  "en_dedans_cm": round(abs(ep.x) - abs(h[0]), 4)})
        erreurs += cc.controle_main_devant_epaule(r, c)
        fmax[c] = r
    poses = {"90": 90.0, "max": min(fmax[c]["flexion_deg"] for c in COTES)}
    for nom, t in poses.items():
        coll = ex.collection(sc, f"COUDE_{nom}")
        objs = monter(coll, gabarits, coupes, mat, B3, alpha, t, f"~{nom}")
        if nom == "90":
            o90 = objs
        else:
            omax = objs
        coll.hide_render = True

    # --- 4. silhouette en calque, caméras, annotations
    cal_mat = ex.materiau_calque("REF_mat_silhouette_calque", (0.86, 0.80, 0.74), ex.OPACITE_CALQUE)
    s_obj.data.materials.append(cal_mat)
    s_obj.visible_shadow = False
    s_obj.name = "REF_silhouette_calque"
    ex.eclairage_et_sol(sc)
    pts = ex.sommets_monde(s_obj) + [q for o, _ in ext.values() for q in ex.sommets_monde(o)]
    # corps entier avec la place du titre en haut et des légendes en bas : le corps occupe 78 % de la hauteur
    hauteur = max(p[2] for p in pts) - min(p[2] for p in pts)
    cams, echelle = ex.cameras(sc, "REF_camera_coude", pts,
                               hauteur / 0.78 * ex.RESOLUTION[0] / ex.RESOLUTION[1])
    sc.camera = bpy.data.objects["REF_camera_coude_face"]

    def art(objs):
        out = {}
        for c in COTES:
            out[f"epaule.{c}"] = list(repere(objs, P, f"D13_shoulder.{c}", "cuvette"))
            out[f"coude.{c}"] = list(B3.centre(c))
            out[f"poignet.{c}"] = list(repere(objs, P, f"D13_hand.{c}", "cuvette"))
            from fr3d.articulations import c1_hanche as C1
            out[f"hanche.{c}"] = (list(repere(objs, P, f"D13_hip.{c}", "cuvette")) if f"D13_hip.{c}" in objs
                                  else list(C1.centre(c)))
            m = Solide(objs[f"D13_hand.{c}"][0])
            out[f"main.{c}"] = [float(x) for x in centroide(m.co, m.tri)]
        return out
    annot = {"extension": art(ext), "90": art(o90), "max": art(omax), "jeux": jeux["coude"], "angle": angle,
             "flexion_max": fmax, "poses": poses, "parametres": cc.parametres_de(B3)}
    t = bpy.data.texts.new("FR3D_coude")
    t.write(json.dumps(annot, ensure_ascii=False))
    for o in gabarits.values():
        bpy.data.objects.remove(o, do_unlink=True)
    for k in list(coupes):
        coupes[k] = {kk: v for kk, v in coupes[k].items() if kk != "objet"}
    sortie = Path(a.sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(sortie.resolve()), compress=True)

    rapport = {
        "ticket": "FR3DV2-4",
        "module": "B3 coude",
        "blender": bpy.app.version_string,
        "script": "fr3d/blender/scene_coude.py",
        "silhouette": {"hauteur_mesuree_cm": s_info["hauteur_mesuree_cm"], "bundle_sha256": ex.sha256(Path(a.bundle))},
        "parametres": cc.parametres_de(B3),
        "ossature": {**declaration_ossature(list(ext), statut="historique"), "historique": HISTORIQUE,
                     "reglages": {k: getattr(d13.REGLAGES, k) for k in d13.REGLAGES.__dataclass_fields__},
                     "elargissement_epaules_cm": d13.ELARGISSEMENT_EPAULES_CM_160,
                     "amincissement_barre_cm": d13.AMINCISSEMENT_BARRE_CM_160,
                     "clip_de_coude_monte": False, "coupes": coupes, "jambes": "C1 / C2 / C3 (étape 5, PR B)",
                     "coques_dans_la_scene": sorted(o.name for o in bpy.data.objects if "fr3d_source" in o.keys()
                                                    and d13.classer(o["fr3d_source"]) == d13.COQUE),
                     **{k: v for k, v in prep.items() if k != "attaches"}},
        "angle_de_port_deg": angle,
        "jeu_main_hanche": {e: {c: {k: v for k, v in j.items() if k != "points"} for c, j in jj.items()}
                            for e, jj in jeux.items()},
        "valeur_contact": ex.CONTACT,
        "flexion_max": fmax,
        "poses_rendues_deg": poses,
        "cameras": cams,
        "erreurs": erreurs,
    }
    Path(a.mesures).parent.mkdir(parents=True, exist_ok=True)
    Path(a.mesures).write_text(json.dumps(rapport, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[coude] angle {angle} ; jeux {json.dumps(rapport['jeu_main_hanche'], ensure_ascii=False)} ; "
          f"flexion max {json.dumps(fmax, ensure_ascii=False)}")
    if erreurs:
        raise SystemExit("contrôles en échec :\n  - " + "\n  - ".join(erreurs))


if __name__ == "__main__":
    main()

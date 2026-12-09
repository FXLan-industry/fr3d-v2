"""Scène FR3DV2-4, étape 4 — colonne A1 et cou A4 montés sur l'ossature nue de Dummy 13 (avec B2, B3, B4),
mesurés os contre os à chaque fond de course, et les deux mesures de la silhouette qui décident du segment
hanche -> thorax.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/scene_colonne_cou.py -- \
        --refs C:/Sessions/_refs/fr3dv2-dummy13 --bundle <dossier>/human_base_meshes_bundle.blend \
        --sortie out/colonne_cou/scene.blend --mesures fr3d/articulations/mesures_a1_a4.json

Ce que fait le script, dans l'ordre :
1. silhouette 1,60 m (Human Base Meshes, comme FR3DV2-15) : profondeur (y) du centre de hanche et hauteur de la
   base du thorax, MESURÉES sur ses sommets (fr3d.exploration.silhouette.profondeur_hanche / base_thorax), côté
   gauche et côté droit (miroir du nuage), avec les contrôles indépendants ;
2. ossature de Dummy 13 réglée (réglages courants, inchangés) : la taille, l'abdomen et le cou de Dummy 13 ne
   sont PAS montés (A1 et A4 les remplacent) ; bras coupés et posés comme à l'étape 3 (B2, B3, B4) ;
3. butées des rotules MESURÉES sur les maillages des modules (fr3d.checks.colonne, comme le build) ;
4. à chaque fond de course du tronc (toutes les rotules de A1 à leur butée) : distance thorax / bassin, haut du
   corps / bas du corps (information) ; à chaque fond de course du cou : tête / thorax, tête / épaules ; dans
   toutes les poses : aucun contact entre deux pièces d'os différents (arbres BVH) ;
5. non-régression de l'étape 3 : rotations interne et externe d'épaule à leur butée (coude 90°), membre / tronc
   (marge FR3DV2-6 : 0,42 cm en rotation interne) ; membre / tête à chaque butée d'épaule ;
6. pièces des modules sous la peau de la silhouette, au repos (distance signée, information) ;
7. planches (cinq corps par planche : repos + silhouette à 40 %, puis flexion, extension, inclinaison gauche,
   rotation gauche), caméras, .blend (produit) et artefact JSON.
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
from mathutils import Matrix, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

from fr3d import conventions as cv  # noqa: E402
from fr3d.articulations import a1_lombaire as A1  # noqa: E402
from fr3d.articulations import a4_cou as A4  # noqa: E402
from fr3d.articulations import b2_epaule as B2  # noqa: E402
from fr3d.articulations import b3_coude as B3  # noqa: E402
from fr3d.articulations import b4_poignet as B4  # noqa: E402
from fr3d.articulations import b5_main as B5  # noqa: E402
from fr3d.blender import cadre_scene as cs  # noqa: E402
from fr3d.blender import exploration_dummy13 as ex  # noqa: E402
from fr3d.blender import jambes as jb  # noqa: E402
from fr3d.blender import scene_epaule_poignet as sep  # noqa: E402
from fr3d.checks import amplitudes as am  # noqa: E402
from fr3d.checks import colonne as cc  # noqa: E402
from fr3d.checks import coude as ccoude  # noqa: E402
from fr3d.checks import ossature as co_ossature  # noqa: E402
from fr3d.checks.ossature import DROITE  # noqa: E402
from fr3d.exploration import dummy13 as d13  # noqa: E402
from fr3d.exploration import silhouette as sil  # noqa: E402
from fr3d.render.planches import VUES  # noqa: E402

COTES = ("L", "R")
RETIRES = ("D13_waist", "D13_abdomen", "D13_neck")     # remplacés par A1 et A4
NIVEAUX_TRONC = ("bassin", "lombaire_1", "lombaire_2", "lombaire_3", "thorax", "cervicales", "tete")
ECART = 105.0
RESOLUTION = (2880, 1640)
PART_CORPS = 0.70
POSES_PLANCHE = ("repos", "flexion", "extension", "inclinaison_gauche", "rotation_gauche")
ARTEFACT = "fr3d/articulations/mesures_a1_a4.json"
DROITE_SCENE = co_ossature.SCENES[ARTEFACT]["droite"]   # « miroir » depuis la PR B de l'étape 8


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--refs", required=True)
    p.add_argument("--bundle", required=True)
    p.add_argument("--sortie", required=True)
    p.add_argument("--mesures", required=True)
    return p.parse_args(argv)


# ------------------------------------------------------------------------------------ silhouette
def mesures_silhouette(pts) -> dict:
    """(a) profondeur du centre de hanche, (b) base du thorax : côté gauche (retenu) et droit (miroir du nuage)."""
    art = json.loads((RACINE / "fr3d/exploration/mesures_silhouette.json").read_text(encoding="utf-8"))
    H = art["mesures_silhouette_cm"]["hauteur"]
    out = {}
    for cote, cle, sg in (("L", "details_silhouette", 1.0), ("R", "details_silhouette_cote_droit", -1.0)):
        d = art[cle]
        N = sil.Nuage([(sg * p[0], p[1], p[2]) for p in pts])
        hx, _, hz = d["hanche_xyz"]
        g, c = d["genou_xyz"], d["cheville_xyz"]
        ph = sil.profondeur_hanche(N, hz, hx, (g[1], g[2]), (c[1], c[2]))
        cu = sil.axe_cuisse_profil(N, hz, g[2], d["entrejambe"], H, 0.25)
        bt = sil.base_thorax(N, d["aisselle"], H, 0.25)
        sens = {}
        for pas, demi in ((0.1, 0.4), (0.25, 0.6), (0.5, 0.4), (0.2, 0.5), (0.25, 0.3)):
            sens[f"pas {pas} / tranche ±{demi}"] = sil.base_thorax(N, d["aisselle"], H, pas, demi)["z"]
        out[cote] = {
            "hanche_z": hz, "hanche_x": hx,
            "profondeur_hanche": ph, "controle_axe_cuisse": cu,
            "base_thorax": bt, "base_thorax_sensibilite": sens,
            "controle_contour_lateral_cassure": {
                "gauche": sil.contour_lateral_cassure(N, bt["z_taille"], bt["z_debut_sein"], 0.25, 1.0),
                "droit": sil.contour_lateral_cassure(N, bt["z_taille"], bt["z_debut_sein"], 0.25, -1.0)},
        }
    L = out["L"]
    # axe du cou (plan médian : un seul côté), entre l'acromion et le menton ; sensibilité au pas et à la tranche
    Nm = sil.Nuage(pts)
    acr, men = art["details_silhouette"]["acromion"], art["mesures_silhouette_cm"]["hauteur_menton"]
    cou = sil.axe_cou(Nm, acr, men, 0.25)
    cou["sensibilite_y_axe"] = {f"pas {pas} / tranche ±{demi}": sil.axe_cou(Nm, acr, men, pas, demi)["y_axe"]
                                for pas, demi in ((0.1, 0.4), (0.25, 0.6), (0.5, 0.4), (0.25, 0.3))}
    return {"cotes": out, "cou": cou, "retenu": {
        "axe_cou_y_cm": round(cou["y_axe"], 4),
        "profondeur_hanche_y_cm": round(L["profondeur_hanche"]["y"], 4),
        "base_thorax_z_cm": round(L["base_thorax"]["z"], 4),
        "hanche_z_cm": round(L["hanche_z"], 4),
        "segment_hanche_thorax_cm": round(L["base_thorax"]["z"] - L["hanche_z"], 4)}}


# ------------------------------------------------------------------------------------ éléments
class El:
    """Un maillage : coordonnées locales, matrice de base, niveau du tronc, niveau du bras, côté, groupe, niveau de
    la jambe (FR3DV2-4 étape 5, PR B : `fixe`, `femur`, `tibia`, `talus`, `pied`)."""

    def __init__(self, nom, me, base, tronc, bras, cote, groupe, mat, source=None, jambe="fixe"):
        self.nom, self.me, self.base, self.tronc, self.bras, self.cote, self.groupe = nom, me, base, tronc, bras, cote, groupe
        self.source, self.jambe = source, jambe
        me.materials.clear()
        me.materials.append(mat)
        co = np.zeros(len(me.vertices) * 3)
        me.vertices.foreach_get("co", co)
        self.local = co.reshape(-1, 3)
        me.calc_loop_triangles()
        self.tri = [tuple(t.vertices) for t in me.loop_triangles]

    def monde(self, M):
        T = M @ self.base
        return self.local @ T[:3, :3].T + T[:3, 3]


def elements_b5(mat, groupe: str = "membre", au_repos: bool = True) -> list[El]:
    """Les pièces de B5 (Python), des deux côtés, posées sur l'os `main` de B4 (niveau de bras « main », comme la main de
    Dummy 13 qu'elles remplacent) ; chacune garde son os de doigt (`os_b5`) pour les poses de main (scene_mains).
    FR3DV2-26 : la main est montée AU REPOS — la base de chaque pièce est la transformation de repos de son os
    (`sep.pieces_b5` -> `B5.transformations_repos`, source unique) : identité pour les doigts longs, passage
    construction -> neutre mesuré pour le pouce (avant ce correctif, le pouce était monté en pose de construction :
    colonne-cou, jambes, orteils, enveloppes et planches l'ont mesuré ainsi). `au_repos=False` : bases identité, pour
    scene_mains qui applique toute la pose de main (y compris le repos) par-dessus."""
    out = []
    for c in COTES:
        for piece, os_b5, base in sep.pieces_b5(c, au_repos):
            e = El(piece.nom, sep.maillage_blender(piece.nom, piece.maillage), base, "thorax", "main", c, groupe, mat)
            e.os_b5 = os_b5
            out.append(e)
    return out


def elements(coupes, gabarits, mat, *, main: str, reglages: d13.Reglages = d13.REGLAGES, jambes: bool = True,
             droite: str = "copie") -> list[El]:
    """`main` (FR3DV2-4 étape 8, PR B ; sans défaut, chaque appelant dit ce qu'il monte) : « b5 » = la main B5 sur l'os
    `main` de B4, la main de Dummy 13 n'est PAS montée ; « dummy13 » = la main de Dummy 13 (coupée comme à l'étape 3),
    l'état d'avant la PR B — gardé pour les mesures « avant » et les scènes et planches historiques.
    `reglages` : l'ossature de Dummy 13 (étape 5, planche avant / après de la hanche ; défaut : courante).
    `jambes` : monte les jambes C1 / C2 / C3 (étape 5, PR B ; `coupes` doit alors contenir les coupes de
    fr3d.blender.jambes) ; False : les jambes de Dummy 13 telles quelles (état d'avant la PR B).
    `droite` (FR3DV2-4 étape 8, PR A) : « copie » = la pièce droite de Dummy 13 est la MÊME pièce que la gauche, posée
    par une rotation propre (la figurine imprime deux fois la même pièce ; d13.placements) ; « miroir » = la pièce droite
    est le miroir par X = 0 de la gauche (docs/CONVENTIONS.md § 2), pour toute pièce dont les deux côtés viennent du même
    fichier (les mains de Dummy 13, deux fichiers, ne changent pas). La cuisse et le bras de Dummy 13 ne sont pas
    symétriques dans leur épaisseur (0,3545 cm d'écart de Hausdorff au miroir) : en « copie », une mesure qui tombe sur
    cette zone diffère à gauche et à droite (docs/FR3DV2-4-etape8-pr-a.md § 3)."""
    if droite not in DROITE:
        raise ValueError(f"droite = {droite!r}, attendu {DROITE}")
    if main not in ("b5", "dummy13"):
        raise ValueError(f"main = {main!r}, attendu « b5 » ou « dummy13 »")
    s = B3.echelle()
    P = {p.instance: p for p in d13.placements(reglages=reglages)}
    out = []
    for nom, p in sorted(P.items()):
        if nom.startswith(("D13_elbow.", "D13_shoulder.")) or nom in RETIRES or (jambes and jb.retire(nom)):
            continue
        if main == "b5" and nom.startswith("D13_hand."):
            continue   # remplacée par B5 (ajoutée en fin de liste)
        g = coupes.get(p.cle, gabarits[p.cle]) if (jambes or p.cle not in jb.COUPEES) else gabarits[p.cle]
        me = g.data.copy()
        deja = p.cle == "dummy13/frame-forearm-2x" or (jambes and p.cle in jb.DEJA_ETIRES)
        if p.etir is not None and not deja:
            co = ex.etirer_np(ex.coords_locales(g), p.etir)
            me.vertices.foreach_set("co", co.ravel())
            me.update()
        gauche = P.get(nom[:-2] + ".L") if nom.endswith(".R") else None
        if droite == "miroir" and gauche is not None and gauche.cle == p.cle:
            A, t = gauche.affine()
            S = np.diag((-1.0, 1.0, 1.0, 1.0))   # symétrie par X = 0 : la pièce droite est le miroir de la gauche
        else:
            A, t = p.affine()
            S = np.eye(4)
        M = np.array(((A[0][0], A[0][1], A[0][2], t[0]), (A[1][0], A[1][1], A[1][2], t[1]),
                      (A[2][0], A[2][1], A[2][2], t[2]), (0, 0, 0, 1)))
        base = S @ np.array(Matrix.Scale(s, 4)) @ M
        c = nom[-1] if nom[-2:] in (".L", ".R") else None
        tronc, bras, groupe = "bassin", "fixe", "jambes"
        if nom == "D13_hips" or nom.startswith("D13_hip."):
            groupe = "bassin"
        elif nom == "D13_chest":
            tronc, groupe = "thorax", "thorax"
        elif nom == "D13_head":
            tronc, groupe = "tete", "tete"
            base = np.array(Matrix.Translation(Vector(A4.deplacement_tete()))) @ base   # chaîne cou-tête avancée
        elif nom.startswith("D13_clavicle."):
            tronc, groupe = "thorax", "clavicule"
        elif nom.startswith("D13_upper_arm."):
            tronc, bras, groupe = "thorax", "humerus", "bras"
        elif nom.startswith(("D13_forearm.", "D13_hand.")):
            tronc, groupe = "thorax", "membre"
            bras = "avant_bras" if nom.startswith("D13_forearm.") else "main"
            base = sep.rot4(B3.centre(c), ccoude.axe_port(c), B3.PARAMS.angle_port_deg) @ base
        out.append(El(nom, me, base, tronc, bras, c, groupe, mat, p.cle, jb.niveau_d13(nom) if jambes else "fixe"))
    if jambes:   # C1, C2, C3 (étape 5, PR B)
        for piece, niveau, c, groupe, _ in jb.pieces_modules():
            out.append(El(piece.nom, sep.maillage_blender(piece.nom, piece.maillage), np.eye(4), "bassin", "fixe", c,
                          groupe, mat, None, niveau))
    for mod in (B2, B3, B4):
        for c in COTES:
            for piece in mod.pieces(c):
                os_ = piece.os.split("_os_")[1].split(".")[0]
                bras = os_ if os_ in sep.NIVEAUX else "fixe"
                groupe = "epaule" if mod is B2 else "membre"
                if mod is B2 and bras == "humerus":
                    groupe = "bras"
                out.append(El(piece.nom, sep.maillage_blender(piece.nom, piece.maillage), np.eye(4), "thorax", bras, c,
                              groupe, mat))
    for mod, g in ((A1, "colonne"), (A4, "cou")):
        for piece in (mod.pieces() if mod is A4 or reglages == d13.REGLAGES else A1.pieces_pour(reglages)):
            os_ = piece.os.split("_os_")[1]
            out.append(El(piece.nom, sep.maillage_blender(piece.nom, piece.maillage), np.eye(4), os_, "fixe", None,
                          g, mat))
    if main == "b5":
        out += elements_b5(mat)
    return out


# ------------------------------------------------------------------------------------ poses
def matrices_tronc(sujet: str | None, mouvement: str | None, butees: dict, facteur: float = 1.0) -> dict:
    """Matrice monde par niveau du tronc ; chaque rotule à sa butée mesurée (× facteur)."""
    I = np.eye(4)
    M = {n: I for n in NIVEAUX_TRONC}
    if sujet is None:
        return M
    mod = A1 if sujet == "colonne" else A4
    axe = {m.nom: m.axe_gauche for m in mod.MOUVEMENTS}[mouvement]
    prec = I
    for k, li in enumerate(mod.liaisons()):
        prec = prec @ sep.rot4(li["centre"], axe, facteur * butees[sujet][mouvement][k])
        M[li["os_haut"]] = prec
        if sujet == "colonne" and li["os_haut"] == "thorax":
            M["cervicales"] = M["tete"] = prec
    return M


def matrice_element(e, Mt, Mb, Mj=None) -> np.ndarray:
    """Tronc, puis bras ou jambe du côté de l'élément (Mj : {côté: matrices de fr3d.blender.jambes.matrices_jambe})."""
    M = Mt[e.tronc] @ (Mb[e.cote][e.bras] if e.cote else np.eye(4))
    if Mj is not None and e.cote and e.jambe != "fixe":
        M = M @ Mj[e.cote][e.jambe]
    return M


def matrices_jambes(jambes) -> dict:
    return {c: jb.matrices_jambe(c, (jambes or {}).get(c)) for c in COTES}


class Pose:
    def __init__(self, els, Mt, bras=None, filtre=None, jambes=None):
        """bras : {côté: dict de pose de bras (scene_epaule_poignet.matrices)} ; jambes : {côté: pose de jambe
        (fr3d.blender.jambes.matrices_jambe)} ; filtre : éléments à poser."""
        self.sol = {}
        Mb = {c: sep.matrices(c, (bras or {}).get(c, {})) for c in COTES}
        Mj = matrices_jambes(jambes)
        for e in els:
            if filtre is None or filtre(e):
                self.sol[e.nom] = sep.Solide(e, e.monde(matrice_element(e, Mt, Mb, Mj)))

    def ou(self, pred):
        return [s for s in self.sol.values() if pred(s.el)]

    def contacts_inattendus(self) -> list[str]:
        """Paires d'éléments de niveaux différents (tronc ou bras) qui se coupent."""
        sols = sorted(self.sol.values(), key=lambda s: s.el.nom)
        out = []
        cle = lambda e: (e.tronc, e.bras, e.jambe, e.cote if (e.bras, e.jambe) != ("fixe", "fixe") else None)  # noqa: E731
        for i, a in enumerate(sols):
            for b in sols[i + 1:]:
                if cle(a.el) == cle(b.el):
                    continue   # même os : les pièces d'un os peuvent se recouvrir (raccords)
                if a.touche(b):
                    out.append(f"{a.el.nom} / {b.el.nom}")
        return out


THORAX = lambda e: e.tronc == "thorax" and e.groupe in ("thorax", "colonne", "cou")   # noqa: E731
BASSIN = lambda e: e.tronc == "bassin" and e.groupe in ("bassin", "colonne")          # noqa: E731
TETE = lambda e: e.tronc == "tete"                                                    # noqa: E731
EPAULES = lambda e: e.groupe in ("epaule", "clavicule", "bras")                       # noqa: E731
HAUT = lambda e: NIVEAUX_TRONC.index(e.tronc) >= NIVEAUX_TRONC.index("thorax")         # noqa: E731
BAS = lambda e: e.tronc == "bassin"                                                   # noqa: E731


def cote_incline(mouvement: str) -> str:
    return "L" if mouvement.endswith("gauche") else "R"


def bras_touche_le_bas(els, Mt, c, abduction=0.0) -> bool:
    bras_c = (lambda e: e.cote == c and e.bras != "fixe")
    pose = Pose(els, Mt, {c: {"epaule": ("abduction", abduction)}} if abduction else None,
                filtre=lambda e: bras_c(e) or BAS(e))
    A, B = pose.ou(bras_c), pose.ou(BAS)
    return any(a.touche(b) for a in A for b in B)


def recherche(predicat_contact, debut: float, fin: float, pas: float, precision: float) -> float | None:
    """Premier x de [debut, fin] (balayage puis dichotomie) où predicat_contact(x) change d'état ; renvoie le
    dernier x « sans changement ». None si l'état ne change pas."""
    etat0 = predicat_contact(debut)
    libre, x = debut, debut + pas
    while x <= fin + 1e-9:
        if predicat_contact(x) != etat0:
            while x - libre > precision:
                mi = (libre + x) / 2
                if predicat_contact(mi) != etat0:
                    x = mi
                else:
                    libre = mi
            return x if etat0 else libre
        libre = x
        x += pas
    return None


def bras_en_inclinaison(els, butees, mouvement) -> dict:
    """Inclinaison du tronc : (1) l'amplitude réellement disponible bras pendant (le bras du côté incliné touche la
    hanche ou la cuisse) ; (2) l'abduction d'épaule qui libère le bras à fond de course."""
    c = cote_incline(mouvement)
    total = math.fsum(butees["colonne"][mouvement])
    f = recherche(lambda s: bras_touche_le_bas(els, matrices_tronc("colonne", mouvement, butees, s), c), 0.0, 1.0, 0.05, 0.002)
    Mt = matrices_tronc("colonne", mouvement, butees)
    ab = recherche(lambda a: bras_touche_le_bas(els, Mt, c, a), 0.0, 90.0, 2.0, 0.1) if bras_touche_le_bas(els, Mt, c) else 0.0
    ab_pose = 0.0 if not ab else math.ceil((ab + 0.5) * 2) / 2   # posé 0,5° au-delà, arrondi au demi-degré
    return {"cote": c, "inclinaison_disponible_bras_pendant_deg": None if f is None else round(f * total, 2),
            "abduction_necessaire_deg": None if ab is None else round(ab, 2), "abduction_posee_deg": ab_pose}


def distances_tronc(pose: Pose) -> dict:
    d, p = {}, {}
    d["thorax_bassin"], p["thorax_bassin"] = sep.distance(pose.ou(THORAX), pose.ou(BASSIN))
    d["haut_du_corps_bas_du_corps"], p["haut_du_corps_bas_du_corps"] = sep.distance(pose.ou(HAUT), pose.ou(BAS))
    return {"distances_cm": d, "paires_les_plus_proches": p}


def distances_cou(pose: Pose) -> dict:
    d, p = {}, {}
    d["tete_thorax"], p["tete_thorax"] = sep.distance(pose.ou(TETE), pose.ou(THORAX))
    d["tete_epaules"], p["tete_epaules"] = sep.distance(pose.ou(TETE), pose.ou(EPAULES))
    return {"distances_cm": d, "paires_les_plus_proches": p}


def sous_la_peau(els, bvh_sil, groupe) -> dict:
    """Distance signée des sommets d'un groupe à la peau (négatif = dedans) : le sommet le plus près de sortir."""
    pire = (-math.inf, None)
    for e in els:
        if e.groupe != groupe:
            continue
        co = e.monde(np.eye(4))
        for v in co[:: max(1, len(co) // 4000)]:
            q, n, _, dist = bvh_sil.find_nearest(Vector(v))
            if q is None:
                continue
            sd = dist if (Vector(v) - q).dot(n) >= 0 else -dist
            if sd > pire[0]:
                pire = (sd, e.nom)
    return {"distance_signee_max_cm": round(pire[0], 4), "piece": pire[1]}


def d13_sous_la_peau(gabarits, bvh_sil, nom) -> dict:
    """Information : les pièces de Dummy 13 retirées, posées à leur place, par rapport à la peau."""
    P = {p.instance: p for p in d13.placements()}
    p = P[nom]
    co = ex.monde_np(p, ex.coords_locales(gabarits[p.cle]), B3.echelle(), (0.0, 0.0, 0.0))
    pire = -math.inf
    for v in co[:: max(1, len(co) // 4000)]:
        q, n, _, dist = bvh_sil.find_nearest(Vector(v))
        if q is not None:
            pire = max(pire, dist if (Vector(v) - q).dot(n) >= 0 else -dist)
    return {"distance_signee_max_cm": round(pire, 4)}


# ------------------------------------------------------------------------------------ planches
def instancier(coll, els, Mt, decal, suffixe, bras=None, jambes=None):
    T = np.array(Matrix.Translation(Vector(decal)))
    Mb = {c: sep.matrices(c, (bras or {}).get(c, {})) for c in COTES}
    Mj = matrices_jambes(jambes)
    objs = {}
    for e in els:
        o = bpy.data.objects.new(e.nom + suffixe, e.me)
        coll.objects.link(o)
        o.matrix_world = Matrix((T @ matrice_element(e, Mt, Mb, Mj) @ e.base).tolist())
        o["fr3d_instance"] = e.nom
        if e.source:
            o["fr3d_source_ossature"] = e.source
        objs[e.nom] = o
    return objs


def camera(sc, nom, vue, points: dict, objets) -> dict:
    """Caméra de planche cadrée sur l'ossature (passe du pied : fr3d.blender.cadre_scene) ; composition inchangée
    (PART_CORPS, marge de largeur 1,06)."""
    return cs.camera(sc, nom, vue, points, objets, RESOLUTION, PART_CORPS, 1.06)


def camera_historique(sc, nom, vue, pts) -> dict:
    """HISTORIQUE — la caméra des passes publiées et gelées (planche_hanche, passe 5 ; planche_repos_bras, passe 9) :
    elle cadre les points que lui passe l'appelant (pièces de Dummy 13 comprises). Aucune scène vivante ne l'appelle
    (contrôle « passe du pied — 3. ») ; ces planches ne sont jamais re-rendues (étape 8 — 13.)."""
    d = Vector(VUES[vue]).normalized()
    haut = Vector((0, 0, 1))
    droite = d.cross(haut).normalized()
    us = [Vector(p).dot(droite) for p in pts]
    zs = [p[2] for p in pts]
    w, h = max(us) - min(us), max(zs) - min(zs)
    ratio = RESOLUTION[0] / RESOLUTION[1]
    echelle = max(1.06 * w, h / PART_CORPS * ratio)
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


def point(M, p):
    q = M @ np.array([*p, 1.0])
    return q[:3]


# ------------------------------------------------------------------------------------ mesures d'une ossature
def mesurer_ossature(els, butees) -> tuple[dict, dict, dict, list]:
    """Repos, fonds de course du tronc et du cou, non-régression de l'épaule (étape 3) sur UNE ossature (FR3DV2-4
    étape 8, PR B : appelée pour chaque configuration de co_ossature.CONFIGURATIONS). Renvoie (sections, résultats,
    poses de bras, erreurs)."""
    erreurs = []
    # --- 2. repos
    p0 = Pose(els, matrices_tronc(None, None, butees))
    repos = {"contacts_inattendus": p0.contacts_inattendus(), **distances_tronc(p0), "cou": distances_cou(p0)}
    erreurs += [f"repos : contact {x}" for x in repos["contacts_inattendus"]]

    # --- 3. fonds de course du tronc et du cou
    resultats = {"colonne": {}, "cou": {}}
    bras_poses = {}
    for sujet, mod in (("colonne", A1), ("cou", A4)):
        for mv in mod.MOUVEMENTS:
            bras = None
            info_bras = None
            if sujet == "colonne" and mv.nom.startswith("inclinaison"):
                info_bras = bras_en_inclinaison(els, butees, mv.nom)
                if info_bras["abduction_posee_deg"]:
                    bras = {info_bras["cote"]: {"epaule": ("abduction", info_bras["abduction_posee_deg"])}}
                print(f"[colonne] {mv.nom} : bras {json.dumps(info_bras)}")
            bras_poses[(sujet, mv.nom)] = bras
            pose = Pose(els, matrices_tronc(sujet, mv.nom, butees), bras)
            r = distances_tronc(pose) if sujet == "colonne" else distances_cou(pose)
            if info_bras is not None:
                r["bras"] = info_bras
            r["butees_deg"] = butees[sujet][mv.nom]
            r["total_deg"] = round(math.fsum(butees[sujet][mv.nom]), 3)
            r["contacts_inattendus"] = pose.contacts_inattendus()
            if sujet == "cou":
                # continuité de la chaîne : bille dans sa coque à chaque rotule (jeu radial), membrure dans la tête
                r["chaine"] = {}
                for li in A4.liaisons():
                    co = pose.sol[cv.nom_piece("sq", "cou", f"{li['nom']}_coque")]
                    bi = pose.sol[cv.nom_piece("sq", "cou", f"{li['nom']}_bille")]
                    r["chaine"][f"{li['nom']}_bille_coque_cm"] = sep.distance([co], [bi])[0]
                mt, tt = pose.sol[cv.nom_piece("sq", "cou", "membrure_tete")], pose.sol["D13_head"]
                r["chaine"]["membrure_tete_dans_la_tete"] = bool(mt.touche(tt))
                if not r["chaine"]["membrure_tete_dans_la_tete"] or any(
                        v is None or v <= 0 or v > A4.ROTULE.jeu_radial + 0.01
                        for k, v in r["chaine"].items() if k.endswith("_cm")):
                    erreurs.append(f"cou {mv.nom} : chaîne ouverte {r['chaine']}")
            resultats[sujet][mv.nom] = r
            erreurs += [f"{sujet} {mv.nom} : contact {x}" for x in r["contacts_inattendus"]]
            for g, v in r["distances_cm"].items():
                if g != "haut_du_corps_bas_du_corps" and (v is None or v <= 0):
                    erreurs.append(f"{sujet} {mv.nom} : contact {g} à fond de course")
            print(f"[{sujet}] {mv.nom} : {json.dumps(r, ensure_ascii=False)}")

    # --- 4. non-régression de l'étape 3 : rotation interne d'épaule à sa butée, coude 90°
    #     (et rotation externe : elle ne doit pas se dégrader) ; membre / tête à chaque butée d'épaule (la tête a bougé)
    bt2 = {c: {m.mouvement: m.butee_deg for m in am.mesurer(B2, c, precision_deg=B2.PRECISION_AMPLITUDE_DEG)}
           for c in COTES}
    ri, re_, tete_bras = {}, {}, {}
    for c in COTES:
        tete_bras[c] = {}
        for mv in B2.MOUVEMENTS:
            pose = Pose(els, matrices_tronc(None, None, butees),
                        {c: {"epaule": (mv.nom, bt2[c][mv.nom]), "coude": sep.POSE_COUDE[mv.nom]}})
            membre = pose.ou(lambda e, c=c: e.cote == c and e.bras != "fixe")
            tronc = pose.ou(lambda e: e.groupe in ("thorax", "colonne", "cou", "bassin"))
            dt, pt = sep.distance(membre, tronc)
            dh, ph = sep.distance(membre, pose.ou(TETE))
            tete_bras[c][mv.nom] = {"butee_deg": bt2[c][mv.nom], "membre_tete_cm": dh, "paire": ph}
            if dh is None or dh <= 0:
                erreurs.append(f"épaule {c} {mv.nom} : contact membre / tête")
            if mv.nom in ("rotation_interne", "rotation_externe"):
                (ri if mv.nom == "rotation_interne" else re_)[c] = {"butee_deg": bt2[c][mv.nom], "membre_tronc_cm": dt,
                                                                   "paire": pt}
        if ri[c]["membre_tronc_cm"] is None or ri[c]["membre_tronc_cm"] < cc.MARGE_EPAULE_TRONC_CM:
            erreurs.append(f"épaule {c} rotation interne : membre / tronc {ri[c]['membre_tronc_cm']} cm < "
                           f"{cc.MARGE_EPAULE_TRONC_CM} cm (FR3DV2-6)")
        if re_[c]["membre_tronc_cm"] is None or re_[c]["membre_tronc_cm"] <= 0:
            erreurs.append(f"épaule {c} rotation externe : contact membre / tronc")
    print(f"[colonne_cou] épaule : RI {json.dumps(ri)} RE {json.dumps(re_)} tête {json.dumps(tete_bras)}")
    sections = {"repos": repos, "colonne": resultats["colonne"], "cou": resultats["cou"],
                "epaule_rotation_interne": ri, "epaule_rotation_externe": re_, "epaule_membre_tete": tete_bras}
    return co_ossature.normaliser(sections), resultats, bras_poses, erreurs


# ------------------------------------------------------------------------------------ dégagement étendu (PR B)
def matrices_tronc_combinees(sujet: str, mouvements: list, butees: dict) -> dict:
    """Comme matrices_tronc, plusieurs mouvements à la fois : [(mouvement, facteur)] ; à chaque rotule, le DERNIER
    mouvement de la liste s'applique d'abord (dans le repère de l'os au repos), puis les précédents."""
    I = np.eye(4)
    M = {n: I for n in NIVEAUX_TRONC}
    mod = A1 if sujet == "colonne" else A4
    axes = {m.nom: m.axe_gauche for m in mod.MOUVEMENTS}
    prec = I
    for k, li in enumerate(mod.liaisons()):
        R = I
        for mv, f in mouvements:
            R = R @ sep.rot4(li["centre"], axes[mv], f * butees[sujet][mv][k])
        prec = prec @ R
        M[li["os_haut"]] = prec
        if sujet == "colonne" and li["os_haut"] == "thorax":
            M["cervicales"] = M["tete"] = prec
    return M


def poseur(els, Mt, bras=None, filtre=None) -> dict:
    """{nom: (Solide, X)} : X = matrice de pose de l'os de l'élément (sans sa base) — le repère de l'os au repos."""
    Mb = {c: sep.matrices(c, (bras or {}).get(c, {})) for c in COTES}
    Mj = matrices_jambes(None)
    out = {}
    for e in els:
        if filtre is None or filtre(e):
            X = matrice_element(e, Mt, Mb, Mj)
            out[e.nom] = (sep.Solide(e, e.monde(X)), X)
    return out


TRONC_MOBILE = lambda e: NIVEAUX_TRONC.index(e.tronc) >= 1 and e.bras == "fixe"            # noqa: E731
BASSIN_FIXE = lambda e: e.tronc == "bassin" and e.jambe == "fixe" and e.bras == "fixe"      # noqa: E731
JAMBES = lambda e: e.jambe != "fixe"                                                         # noqa: E731
BRAS = lambda e: e.bras != "fixe"                                                            # noqa: E731
COU_MOBILE = lambda e: e.tronc in ("cervicales", "tete")                                     # noqa: E731
THORAX_FIXE = lambda e: e.tronc == "thorax" and e.bras == "fixe" and e.groupe in ("thorax", "colonne")  # noqa: E731
EPAULES_BRAS = lambda e: e.groupe in ("epaule", "clavicule", "bras") or e.bras != "fixe"     # noqa: E731


def degagement_tronc(els, butees, bras_poses) -> dict:
    """Section `degagement` de A1 et A4 : pour chaque mouvement (et deux poses combinées), la course entière, cible par
    cible, avec témoins (fr3d.blender.degagement). Les pièces du module mesuré sont exclues des deux côtés : leur
    contact est la butée, mesurée par le build ; ce qui reste est ce que les coques des deux segments se partagent."""
    from fr3d.blender import degagement as dg
    out = {}
    plans = {
        "A1_lombaire": ("colonne", A1, "colonne", {
            "tronc_bassin": (TRONC_MOBILE, BASSIN_FIXE), "tronc_jambes": (TRONC_MOBILE, JAMBES),
            "bras_bassin": (BRAS, BASSIN_FIXE), "bras_jambes": (BRAS, JAMBES)},
            (("flexion", "rotation_gauche"), ("extension", "rotation_gauche"))),
        "A4_cou": ("cou", A4, "cou", {"tete_thorax": (COU_MOBILE, THORAX_FIXE),
                                      "tete_epaules_bras": (COU_MOBILE, EPAULES_BRAS)},
                   (("flexion", "rotation_gauche"), ("extension", "rotation_gauche"))),
    }
    for module, (sujet, mod, groupe_mod, cibles0, combinees) in plans.items():
        cibles = {k: (lambda e, pm=pm: pm(e) and e.groupe != groupe_mod, lambda e, pf=pf: pf(e) and e.groupe != groupe_mod)
                  for k, (pm, pf) in cibles0.items()}
        filtre = lambda e, cibles=cibles: any(pm(e) or pf(e) for pm, pf in cibles.values())  # noqa: E731
        centres = [np.array(li["centre"]) for li in mod.liaisons()]
        axes = {m.nom: m.axe_gauche for m in mod.MOUVEMENTS}
        out[module] = {"centre": {}}
        for mvts in [(m.nom,) for m in mod.MOUVEMENTS] + list(combinees):
            nom = "+".join(mvts)
            total = {m: round(math.fsum(butees[sujet][m]), 3) for m in mvts}
            bras = bras_poses.get((sujet, mvts[0])) if len(mvts) == 1 else None
            ech = dg.echantillons(total[mvts[0]])

            def pose_k(f, mvts=mvts, bras=bras):
                return poseur(els, matrices_tronc_combinees(sujet, [(m, f) for m in mvts], butees), bras, filtre)

            def axe_repos(p, mv=mvts[0]):
                O = min(centres, key=lambda c: float(np.linalg.norm(np.asarray(p) - c)))
                return O, axes[mv]
            r = dg.mesurer_course(pose_k, ech, cibles, axe_repos)
            autres = {}
            if bras:
                for c, pb in bras.items():
                    autres[f"B2.{c}"] = f"{pb['epaule'][0]} {pb['epaule'][1]}°"
            for e in r.values():
                e.update({"butee_deg": total[mvts[0]], "poses_autres": autres,
                          "pose": {"mouvements": {m: total[m] for m in mvts}, "bras": autres or "pendants (repos)"},
                          "combinee": None if len(mvts) == 1 else {"mouvements": list(mvts),
                                                                    "angles_butee_deg": [total[m] for m in mvts],
                                                                    "regle": "les deux mouvements ensemble, même fraction "
                                                                             "de leur butée (0 -> 1)"}})
            out[module]["centre"][nom] = r
            print(f"[degagement] {module} {nom} : " + ", ".join(f"{k} {e['cm']} ({e['paire']}) à {e['angle_du_min_deg']}°"
                                                              for k, e in r.items()))
    return co_ossature.normaliser(out)


# ------------------------------------------------------------------------------------ scène
def main():
    a = arguments()
    sc = ex.scene_vide()
    erreurs = []
    s_obj, pts_sil, s_info = ex.silhouette(sc, Path(a.bundle), 2)
    me_sil = s_obj.data
    me_sil.calc_loop_triangles()
    bvh_sil = BVHTree.FromPolygons([tuple(v.co) for v in me_sil.vertices], [tuple(t.vertices) for t in me_sil.loop_triangles])
    mesures = mesures_silhouette(pts_sil)
    print(f"[colonne_cou] silhouette : {json.dumps(mesures['retenu'])}")
    gabarits, prep = ex.preparer_gabarits(Path(a.refs))
    coupes, info_coupes = sep.preparer_coupes(gabarits)
    coupes_j, info_coupes_j = jb.preparer_coupes(gabarits)   # jambes C1 / C2 / C3 (étape 5, PR B)
    coupes.update(coupes_j)
    info_coupes = {**info_coupes, "jambes": info_coupes_j}
    mat = ex.materiau(cv.MATERIAUX["sq"]["nom"], cv.MATERIAUX["sq"]["couleur"], cv.MATERIAUX["sq"]["rugosite"])

    # --- 1. butées des rotules, mesurées sur les modules (comme le build)
    butees = {"colonne": cc.butees_par_rotule(A1), "cou": cc.butees_par_rotule(A4)}
    print(f"[colonne_cou] butées {json.dumps(butees)}")

    # --- 2 à 4, pour chaque ossature (FR3DV2-4 étape 8, PR B) : avant (main de Dummy 13, copie), main_b5, apres (B5,
    #     miroir) — dans le même passage ; les sections publiées sont celles de « apres »
    par_config, erreurs_config = {}, {}
    for nom_cfg, main_cfg, droite_cfg in co_ossature.CONFIGURATIONS:
        els_cfg = elements(coupes, gabarits, mat, main=main_cfg, droite=droite_cfg)
        print(f"[colonne_cou] === configuration {nom_cfg} : main {main_cfg}, droite {droite_cfg}, {len(els_cfg)} éléments")
        sections, res_cfg, bras_cfg, err_cfg = mesurer_ossature(els_cfg, butees)
        par_config[nom_cfg], erreurs_config[nom_cfg] = sections, err_cfg
        if nom_cfg == "apres":
            els, resultats, bras_poses = els_cfg, res_cfg, bras_cfg
            erreurs += err_cfg
    avant_apres = co_ossature.section_avant_apres(par_config, erreurs_config)
    S = par_config["apres"]
    repos, ri, re_, tete_bras = S["repos"], S["epaule_rotation_interne"], S["epaule_rotation_externe"], \
        S["epaule_membre_tete"]
    print(f"[colonne_cou] avant / après : {json.dumps(avant_apres['par_cause'])}")

    # --- 4bis. dégagement étendu de A1 et A4 (FR3DV2-24 ; docs/FR3DV2-4-etape8-pr-b.md § 3), ossature publiée
    degagement = degagement_tronc(els, butees, bras_poses)
    print(f"[colonne_cou] dégagement : {sum(len(x) for m in degagement.values() for c in m.values() for x in c.values())} "
          "entrées")

    # --- 5. sous la peau (information)
    peau = {"colonne_A1": sous_la_peau(els, bvh_sil, "colonne"), "cou_A4": sous_la_peau(els, bvh_sil, "cou"),
            "dummy13_taille_retiree": d13_sous_la_peau(gabarits, bvh_sil, "D13_waist"),
            "dummy13_abdomen_retire": d13_sous_la_peau(gabarits, bvh_sil, "D13_abdomen"),
            "dummy13_cou_retire": d13_sous_la_peau(gabarits, bvh_sil, "D13_neck")}
    print(f"[colonne_cou] peau : {json.dumps(peau)}")

    # --- 6. pivots, regard neutre
    tete = [e for e in els if e.nom == "D13_head"][0]
    apres = np.array(tete.base)
    avant = np.array(Matrix.Translation(-Vector(A4.deplacement_tete()))) @ apres   # la tête de Dummy 13 d'origine
    Ph = {p.instance: p for p in d13.placements()}["D13_head"]
    reps = {n: np.array([*Ph.local(d13.REPERES["frame-head"][n]), 1.0]) for n in ("cuvette", "patte_tete")}

    def pts_tete(M):
        return {n: v3((M @ q)[:3]) for n, q in reps.items()}
    pa, pp_ = pts_tete(avant), pts_tete(apres)
    # le regard : l'axe de la tête qui est -Y au repos, avant et après
    loc_regard = np.linalg.inv(avant[:3, :3]) @ np.array([0.0, -1.0, 0.0])
    regard = {"points_avant": pa, "points_apres": pp_,
              "regard_avant": v3(avant[:3, :3] @ loc_regard), "regard_apres": v3(apres[:3, :3] @ loc_regard),
              "ecart_orientation": float(np.max(np.abs(apres[:3, :3] - avant[:3, :3]))),
              "ecart_hauteur_cm": round(max(abs(pp_[n][2] - pa[n][2]) for n in pa), 6),
              "ecart_x_cm": round(max(abs(pp_[n][0] - pa[n][0]) for n in pa), 6),
              "avancee_cm": round(pp_["cuvette"][1] - pa["cuvette"][1], 4)}
    erreurs += [f"regard : {e}" for e in cc.controle_regard(regard)]
    pivots = {"pivot_bas_cou": v3(A4.centres()[0]), "pivot_tete": v3(A4.centres()[1]),
              "pivots_dummy13": [v3(p) for p in A4.pivots_dummy13()], "deplacement": v3(A4.deplacement_tete()),
              "tete_au_repos_matrice_identite": bool(np.allclose(
                  Pose(els, matrices_tronc(None, None, butees), filtre=lambda e: e.nom == "D13_head").sol["D13_head"].co,
                  tete.monde(np.eye(4)))),
              "regard": regard}
    print(f"[colonne_cou] pivots : {json.dumps(pivots)}")

    # --- 7. planches
    ex.eclairage_et_sol(sc)
    mat_sil = ex.materiau_calque("REF_mat_silhouette", (0.55, 0.62, 0.70), 0.40)
    cams, annot = {}, {"planches": {}}
    for sujet in ("colonne", "cou"):
        annot["planches"][sujet] = {}
        mod = A1 if sujet == "colonne" else A4
        for vue in ("face", "trois-quarts", "profil"):
            d = Vector(VUES[vue]).normalized()
            droite = d.cross(Vector((0, 0, 1))).normalized()
            pts, corps, objets = {}, [], []
            for i, mv in enumerate(POSES_PLANCHE):
                dec = tuple(droite * ((i - 2) * ECART))
                coll = ex.collection(sc, f"PL_{sujet}_{vue}_{i}")
                Mt = matrices_tronc(None if mv == "repos" else sujet, None if mv == "repos" else mv, butees)
                objs = instancier(coll, els, Mt, dec, f"~{sujet}_{vue}_{i}", bras_poses.get((sujet, mv)))
                pts.update(cs.points_ossature(objs.values()))      # ossature seule (passe du pied)
                pts[f"crane:corps_{i}"] = [cs.sommet_crane(Mt["tete"], dec)]
                objets += list(objs.values())
                if mv == "repos":
                    so = bpy.data.objects.new(f"REF_silhouette~{sujet}_{vue}", me_sil)
                    so.data.materials.clear()
                    so.data.materials.append(mat_sil)
                    so.matrix_world = Matrix.Translation(Vector(dec))
                    coll.objects.link(so)
                D = np.array(dec)
                zone = [point(Mt[li["os_bas"]], li["centre"]) for li in mod.liaisons()]
                ann = {"decalage": list(dec), "mouvement": mv,
                       "bras": None if mv == "repos" or sujet == "cou" else resultats[sujet][mv].get("bras"),
                       "total_deg": None if mv == "repos" else round(math.fsum(butees[sujet][mv]), 3),
                       "butees_deg": None if mv == "repos" else butees[sujet][mv],
                       "rotules": [v3(z + D) for z in zone],
                       "zone": v3(np.mean(zone, axis=0) + D),
                       "tete": v3(point(Mt["tete"], A4.centres()[1]) + D),
                       "base_thorax": v3(point(Mt["thorax"], A1.centre()) + D),
                       "hanche_silhouette": v3(np.array((mesures["cotes"]["L"]["hanche_x"],
                                                         mesures["retenu"]["profondeur_hanche_y_cm"],
                                                         mesures["retenu"]["hanche_z_cm"])) + D),
                       "hanche_ossature": v3(np.array(A1.repere_ossature("hanche")) + D)}
                corps.append(ann)
            cams[f"{sujet}_{vue}"] = camera(sc, f"REF_camera_{sujet}_{vue}", vue, pts, objets)
            annot["planches"][sujet][vue] = corps
    bpy.data.objects.remove(s_obj, do_unlink=True)
    for o in list(gabarits.values()) + list(coupes.values()):
        bpy.data.objects.remove(o, do_unlink=True)
    sc.render.resolution_x, sc.render.resolution_y = RESOLUTION
    annot.update({"cameras": cams, "resultats": resultats, "butees": butees, "silhouette": mesures["retenu"]})
    erreurs += cs.erreurs_debord(cams)
    t = bpy.data.texts.new("FR3D_colonne_cou")
    t.write(json.dumps(annot, ensure_ascii=False))
    sortie = Path(a.sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(sortie.resolve()), compress=True)

    rapport = {
        "ticket": "FR3DV2-4",
        "etape": "4 — colonne A1 et cou A4",
        "blender": bpy.app.version_string,
        "script": "fr3d/blender/scene_colonne_cou.py",
        "silhouette": {"hauteur_mesuree_cm": s_info["hauteur_mesuree_cm"], "bundle_sha256": ex.sha256(Path(a.bundle)),
                       **mesures},
        "parametres": cc.parametres_scene(),
        "ossature": {**co_ossature.declaration([e.nom for e in els], droite=DROITE_SCENE),
                     "reglages": d13.reglages_dict(), "retires": list(RETIRES), "coupes_bras": info_coupes,
                     "coques_dans_la_scene": sorted(o.name for o in bpy.data.objects if "fr3d_source" in o.keys()
                                                    and d13.classer(o["fr3d_source"]) == d13.COQUE),
                     **{k: v for k, v in prep.items() if k != "attaches"}},
        "valeur_contact": ex.CONTACT,
        "hauteur_reference_cm": d13.TAILLE_REFERENCE_CM,
        "butees_rotules_deg": butees,
        "repos": repos,
        "colonne": S["colonne"],
        "cou": S["cou"],
        "epaule_rotation_interne": ri,
        "epaule_rotation_externe": re_,
        "epaule_membre_tete": tete_bras,
        "sous_la_peau": peau,
        "pivots": pivots,
        "degagement": degagement,
        "avant_apres": avant_apres,
        "cameras": cams,
        "erreurs": erreurs,
    }
    Path(a.mesures).parent.mkdir(parents=True, exist_ok=True)
    Path(a.mesures).write_text(json.dumps(rapport, indent=2, ensure_ascii=False, default=float) + "\n", encoding="utf-8")
    print(f"[colonne_cou] erreurs : {erreurs}")
    if erreurs:
        raise SystemExit("contrôles en échec :\n  - " + "\n  - ".join(erreurs))


if __name__ == "__main__":
    main()

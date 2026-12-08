"""Scène FR3DV2-4, étape 5, PR B — hanche C1, genou C2, cheville C3 montés sur l'ossature (Dummy 13 + A1, A4, B2, B3,
B4), mesurés os contre os à chaque butée et dans les trois poses fonctionnelles.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/scene_jambes.py -- \
        --refs C:/Sessions/_refs/fr3dv2-dummy13 --bundle <dossier>/human_base_meshes_bundle.blend \
        --sortie out/jambes/scene.blend --mesures fr3d/articulations/mesures_c1_c3.json

Ce que fait le script, dans l'ordre :
1. silhouette 1,60 m : le pied (talon, bout des orteils) relevé sous la cheville, pour situer les barres du pied de C3 ;
2. ossature (fr3d/blender/scene_colonne_cou.py, `elements`, jambes comprises : fr3d/blender/jambes.py) ;
3. butées des modules MESURÉES sur leurs maillages (fr3d.checks.amplitudes, comme le build), des deux côtés ;
4. à chaque butée de C1, C2, C3 (pose : fr3d.blender.jambes.pose_butee ; autre jambe AU REPOS — c'est le protocole
   de l'adduction) : distance minimale entre ce que le mouvement fait tourner et tout le reste de l'ossature, paire
   nommée (les pièces du module qui portent la liaison côté fixe sont exclues : leur contact EST la butée, nommé à
   part dans `butee_contact`) ; distance par cible (tronc et bras, autre jambe, même jambe) ; contacts entre pièces
   d'os différents ; première collision avec le corps au-delà de la butée (balayage 1°, dichotomie 0,05°) ;
5. poses fonctionnelles : assise (hanche 90° + genou 90°), à genoux (genou 140° + flexion plantaire), fente ;
6. corps des planches, caméras, .blend (produit) et artefact JSON (versionné), avec la section `degagement` pour
   FR3DV2-24 (clé stable par articulation et par mouvement, valeur en cm et en fraction de H, paire du maillage, pose).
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

from fr3d import conventions as cv  # noqa: E402
from fr3d.articulations import c1_hanche as C1  # noqa: E402
from fr3d.articulations import c2_genou as C2  # noqa: E402
from fr3d.articulations import c3_cheville as C3  # noqa: E402
from fr3d.articulations import jambe as J  # noqa: E402
from fr3d.blender import exploration_dummy13 as ex  # noqa: E402
from fr3d.blender import jambes as jb  # noqa: E402
from fr3d.blender import scene_colonne_cou as scc  # noqa: E402
from fr3d.blender import scene_epaule_poignet as sep  # noqa: E402
from fr3d.checks import amplitudes as am  # noqa: E402
from fr3d.checks import jambe as cj  # noqa: E402
from fr3d.checks import ossature as co_ossature  # noqa: E402
from fr3d.checks.ossature import declaration as declaration_ossature  # noqa: E402
from fr3d.exploration import dummy13 as d13  # noqa: E402
from fr3d.render.planches import VUES  # noqa: E402

COTES = ("L", "R")
H = d13.TAILLE_REFERENCE_CM
MODULES = (("C1_hanche", C1), ("C2_genou", C2), ("C3_cheville", C3))
PAS_BALAYAGE = 1.0
PRECISION = 0.05
AU_DELA_DEG = 40.0
ECART = 95.0
RESOLUTION = (2880, 1640)
PART_CORPS = 0.70

# Planches : un corps = {côté: (module, mouvement) | None} ; le premier corps est au repos (silhouette en calque)
PLANCHES = {
    "hanche": ({}, {"L": ("C1_hanche", "flexion"), "R": ("C1_hanche", "extension")},
               {"L": ("C1_hanche", "abduction")}, {"R": ("C1_hanche", "adduction")},
               {"L": ("C1_hanche", "rotation_interne"), "R": ("C1_hanche", "rotation_externe")}),
    "jambe": ({}, {"L": ("C2_genou", "flexion"), "R": ("C2_genou", "extension")},
              {"L": ("C3_cheville", "flexion_dorsale"), "R": ("C3_cheville", "flexion_plantaire")},
              {"L": ("C3_cheville", "inversion"), "R": ("C3_cheville", "eversion")}),
    # poses fonctionnelles : une planche par pose et par vue, un corps entier
    "assise": ("assise",), "genoux": ("genoux",), "fente": ("fente",),
}
RESOLUTION_POSE = (1800, 1640)


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--refs", required=True)
    p.add_argument("--bundle", required=True)
    p.add_argument("--sortie", required=True)
    p.add_argument("--mesures", required=True)
    return p.parse_args(argv)


MOD = dict(MODULES)


def module_de(cle):
    return MOD[cle]


def noms_liaison(mod, c, mouvement) -> set:
    """Pièces du module, côté c, portées par le niveau fixe de la liaison (leur contact est la butée)."""
    niv = jb.niveau_fixe_liaison(mod, mouvement)
    out = set()
    for p in mod.pieces(c):
        os_ = p.os.split("_os_")[1].split(".")[0]
        if (os_ if os_ in jb.NIVEAUX else "fixe") == niv:
            out.add(p.nom)
    return out


def cibles(pose, c, niveaux, exclus) -> dict:
    """{cible: [solides]} : tronc et bras (tout ce qui n'est pas une jambe), autre jambe, même jambe (niveaux
    immobiles) ; les pièces de la liaison exclues."""
    def jambe_de(e):
        return e.cote is not None and e.jambe != "fixe"
    return {
        "tronc_bras": pose.ou(lambda e: not jambe_de(e) and e.nom not in exclus),
        "autre_jambe": pose.ou(lambda e: jambe_de(e) and e.cote != c),
        "meme_jambe": pose.ou(lambda e: jambe_de(e) and e.cote == c and e.jambe not in niveaux and e.nom not in exclus),
    }


def mesurer_pose(els, c, mod, mouvement, pose_j, bras=None) -> dict:
    """Distance minimale entre ce que le mouvement fait tourner et le reste (pièces de la liaison exclues), paire
    nommée ; et la même distance pour le SEGMENT seul (les pièces du module lui-même retirées du côté mobile : la coque
    de hanche autour de sa bille garde la même distance au bassin dans toutes les poses, le segment dit ce qui
    s'approche du corps)."""
    niveaux = jb.niveaux_mobiles(mod, mouvement)
    exclus = noms_liaison(mod, c, mouvement)
    propres = {p.nom for p in mod.pieces(c)}
    pose = scc.Pose(els, scc.matrices_tronc(None, None, {}), bras, None, {c: pose_j})
    mob = pose.ou(lambda e: e.cote == c and e.jambe in niveaux)
    # le pied n'a pas de membrure de Dummy 13 : son segment est ce qui bouge, module compris (étape 6 : sans cette
    # règle, les pièces de C4 seules restaient le « segment » de C3 — segment_cm aurait mesuré les orteils)
    seg = [s for s in mob if s.el.nom not in propres]
    if not any(s.el.nom.startswith("D13_") for s in seg):
        seg = mob
    par, par_seg = {}, {}
    for k, v in cibles(pose, c, niveaux, exclus).items():
        d, p = sep.distance(mob, v) if v else (None, None)
        par[k] = {"cm": d, "paire": p}
        d, p = sep.distance(seg, v) if v else (None, None)
        par_seg[k] = {"cm": d, "paire": p}
    kmin = min((k for k in par if par[k]["cm"] is not None), key=lambda k: (par[k]["cm"], k))
    smin = min((k for k in par_seg if par_seg[k]["cm"] is not None), key=lambda k: (par_seg[k]["cm"], k))
    return {"distance_cm": par[kmin]["cm"], "paire": par[kmin]["paire"], "cible": kmin, "par_cible": par,
            "segment_cm": par_seg[smin]["cm"], "segment_paire": par_seg[smin]["paire"], "segment_cible": smin,
            "contacts_inattendus": pose.contacts_inattendus()}


# FR3DV2-4 étape 8, PR B : la main B5 (FR2_sq_main_*) est du bras, comme la main de Dummy 13 qu'elle remplace
BRAS = ("D13_hand.", "D13_forearm.", "D13_upper_arm.", "FR2_sq_poignet_", "FR2_sq_coude_", "FR2_sq_epaule_",
        "FR2_sq_main_")


def touche_le_bras(paire: str | None) -> bool:
    return bool(paire) and any(n.startswith(BRAS) for n in paire.split(" / "))


def bras_et_jambe_se_touchent(els, c, pose_j, abduction_epaule: float) -> bool:
    bras_c = (lambda e: e.cote == c and e.bras != "fixe")
    jambe_c = (lambda e: e.cote == c and e.jambe != "fixe")
    pose = scc.Pose(els, scc.matrices_tronc(None, None, {}),
                    {c: {"epaule": ("abduction", abduction_epaule)}} if abduction_epaule else None,
                    lambda e: bras_c(e) or jambe_c(e), {c: pose_j})
    A, B = pose.ou(bras_c), pose.ou(jambe_c)
    return any(a.touche(b) for a in A for b in B)


def bras_ecarte(els, c, mod, mouvement, butee) -> dict:
    """Le bras pendant gêne la jambe (abduction de hanche : la cuisse vient sur la main) : (1) l'amplitude réellement
    disponible bras pendant ; (2) l'abduction d'épaule qui libère le bras à la butée, posée 0,5° au-delà."""
    f = scc.recherche(lambda t: bras_et_jambe_se_touchent(els, c, jb.pose_butee(mod, mouvement, t), 0.0),
                      0.0, butee, 1.0, 0.05)
    pj = jb.pose_butee(mod, mouvement, butee)
    ab = scc.recherche(lambda a: bras_et_jambe_se_touchent(els, c, pj, a), 0.0, 90.0, 2.0, 0.1)
    pose = 0.0 if not ab else math.ceil((ab + 0.5) * 2) / 2
    return {"cote": c, "amplitude_disponible_bras_pendant_deg": None if f is None else round(f, 2),
            "abduction_epaule_necessaire_deg": None if ab is None else round(ab, 2), "abduction_epaule_posee_deg": pose}


def premiere_collision(els, c, mod, mouvement, depart, fin, bras=None) -> tuple[float | None, str | None]:
    """Premier angle au-delà de `depart` où ce que le mouvement fait tourner touche le reste de l'ossature (pièces de
    la liaison exclues), et la paire qui touche. (None, None) : aucune jusqu'à `fin`."""
    niveaux = jb.niveaux_mobiles(mod, mouvement)
    exclus = noms_liaison(mod, c, mouvement)
    pose0 = jb.pose_butee(mod, mouvement, 0.0)
    p = scc.Pose(els, scc.matrices_tronc(None, None, {}), bras, None, {c: pose0})
    mob = p.ou(lambda e: e.cote == c and e.jambe in niveaux)
    reste = [s for k, v in cibles(p, c, niveaux, exclus).items() for s in v]
    co0 = [s.co.copy() for s in mob]
    axe = [m for m in mod.MOUVEMENTS if m.nom == mouvement][0].axe(c)
    O = am.centre_de(mod, [m for m in mod.MOUVEMENTS if m.nom == mouvement][0], c)
    # les niveaux mobiles sont posés à 0 ; la rotation du mouvement s'applique à tous (le reste de la pose, genou à 90°
    # pour les rotations de hanche, est déjà dans co0)

    def paires(t):
        R = jb.rot4(O, axe, t)
        for s, co in zip(mob, co0):
            s.maj(co @ R[:3, :3].T + R[:3, 3])
        return sorted(f"{a.el.nom} / {b.el.nom}" for a in mob for b in reste if a.touche(b))

    def contact(t):
        R = jb.rot4(O, axe, t)
        for s, co in zip(mob, co0):
            s.maj(co @ R[:3, :3].T + R[:3, 3])
        return any(a.touche(b) for a in mob for b in reste)
    libre, t = depart, depart + PAS_BALAYAGE
    while t <= fin + 1e-9:
        if contact(t):
            while t - libre > PRECISION:
                mi = (libre + t) / 2
                if contact(mi):
                    t = mi
                else:
                    libre = mi
            return round(libre, 2), (paires(t) or [None])[0]
        libre = t
        t += PAS_BALAYAGE
    return None, None


POSES = {
    # assise : hanche 90° + genou 90° (les deux jambes)
    "assise": {c: {"hanche": [("flexion", 90.0)], "genou": 90.0} for c in COTES},
    # à genoux : genou 140° + flexion plantaire (les deux jambes)
    "genoux": {c: {"genou": 140.0, "cheville": [("flexion_plantaire", 50.0)]} for c in COTES},
    # fente : jambe avant (G) hanche 90°, genou 90°, cheville en flexion dorsale 15° ; jambe arrière (D) hanche en
    # extension 20°, genou tendu, cheville en flexion dorsale 20° (orteils au sol)
    "fente": {"L": {"hanche": [("flexion", 90.0)], "genou": 90.0, "cheville": [("flexion_dorsale", 15.0)]},
              "R": {"hanche": [("extension", 20.0)], "cheville": [("flexion_dorsale", 20.0)]}},
}
TITRES_POSES = {"assise": "assise : hanche 90°, genou 90°", "genoux": "à genoux : genou 140°, flexion plantaire 50°",
                "fente": "fente : G hanche 90°, genou 90°, cheville 15° ; D hanche −20°, cheville 20°"}


def mesurer_pose_fonctionnelle(els, nom) -> dict:
    jambes = POSES[nom]
    pose = scc.Pose(els, scc.matrices_tronc(None, None, {}), None, None, jambes)
    out = {"jambes": {c: {k: v for k, v in jambes[c].items()} for c in COTES}, "par_jambe": {},
           "contacts_inattendus": pose.contacts_inattendus()}
    for c in COTES:
        mob = pose.ou(lambda e, c=c: e.cote == c and e.jambe != "fixe")
        propres = {p.nom for p in C1.pieces(c)}
        seg = [s for s in mob if s.el.nom not in propres]   # la jambe sans la coque de hanche (voir mesurer_pose)
        exclus = noms_liaison(C1, c, "flexion")
        reste = {"tronc_bras": pose.ou(lambda e: (e.cote is None or e.jambe == "fixe") and e.nom not in exclus),
                 "autre_jambe": pose.ou(lambda e, c=c: e.cote not in (None, c) and e.jambe != "fixe")}
        par = {k: dict(zip(("cm", "paire"), sep.distance(mob, v))) for k, v in reste.items()}
        par_seg = {k: dict(zip(("cm", "paire"), sep.distance(seg, v))) for k, v in reste.items()}
        kmin = min(par, key=lambda k: (par[k]["cm"] if par[k]["cm"] is not None else math.inf, k))
        smin = min(par_seg, key=lambda k: (par_seg[k]["cm"] if par_seg[k]["cm"] is not None else math.inf, k))
        out["par_jambe"][c] = {"distance_cm": par[kmin]["cm"], "paire": par[kmin]["paire"], "cible": kmin,
                               "par_cible": par, "segment_cm": par_seg[smin]["cm"],
                               "segment_paire": par_seg[smin]["paire"], "segment_cible": smin}
    return out


def angle_entre(u, v) -> float:
    u, v = np.array(u, float), np.array(v, float)
    return float(np.degrees(np.arccos(np.clip(u @ v / np.linalg.norm(u) / np.linalg.norm(v), -1, 1))))


def camera(sc, nom, vue, pts, resolution) -> dict:
    d = Vector(VUES[vue]).normalized()
    haut = Vector((0, 0, 1))
    droite = d.cross(haut).normalized()
    us = [Vector(p).dot(droite) for p in pts]
    zs = [p[2] for p in pts]
    w, h = max(us) - min(us), max(zs) - min(zs)
    ratio = resolution[0] / resolution[1]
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
    return {"objet": nom, "ortho_scale_cm": round(echelle, 3), "resolution": list(resolution),
            **ex.releve_camera(oc, vue)}


def v3(v):
    return [round(float(x), 4) for x in v]


def point_niveau(Mj, c, niveau, p):
    q = Mj[c][niveau] @ np.array([*p, 1.0])
    return q[:3]


def mesurer_ossature(els, butees, contacts_butee) -> tuple[dict, dict, dict, list]:
    """Repos, butées de C1 à C3, poses fonctionnelles sur UNE ossature (FR3DV2-4 étape 8, PR B : appelée pour
    chaque configuration de fr3d.checks.ossature.CONFIGURATIONS). Renvoie (sections, résultats, poses de bras,
    erreurs) ; la section `degagement` est déduite des résultats."""
    erreurs = []
    # --- 4. repos et butées
    p0 = scc.Pose(els, scc.matrices_tronc(None, None, {}))
    repos = {"contacts_inattendus": p0.contacts_inattendus()}
    erreurs += [f"repos : contact {x}" for x in repos["contacts_inattendus"]]
    resultats, bras_poses = {}, {}
    for cle, mod in MODULES:
        resultats[cle] = {}
        for c in COTES:
            resultats[cle][c] = {}
            for mv in mod.MOUVEMENTS:
                b = butees[cle][c][mv.nom]
                pj = jb.pose_butee(mod, mv.nom, b)
                r = mesurer_pose(els, c, mod, mv.nom, pj)
                bras = None
                if (r["distance_cm"] is None or r["distance_cm"] <= 0) and touche_le_bras(r["paire"]):
                    # le bras pendant est sur le chemin (comme l'inclinaison du tronc, étape 4) : l'épaule l'écarte
                    info = bras_ecarte(els, c, mod, mv.nom, b)
                    if info["abduction_epaule_posee_deg"]:
                        bras = {c: {"epaule": ("abduction", info["abduction_epaule_posee_deg"])}}
                        r = mesurer_pose(els, c, mod, mv.nom, pj, bras)
                    r["bras"] = info
                    print(f"[{cle}] {c} {mv.nom} : bras {json.dumps(info)}")
                bras_poses[(cle, c, mv.nom)] = bras
                col, pcol = premiere_collision(els, c, mod, mv.nom, b, b + AU_DELA_DEG, bras)
                r.update({"butee_deg": b, "pose": pj, "butee_contact": contacts_butee[cle][c][mv.nom],
                          "premiere_collision_corps_deg": col, "premiere_collision_paire": pcol})
                resultats[cle][c][mv.nom] = r
                if r["distance_cm"] is None or r["distance_cm"] <= 0:
                    erreurs.append(f"{cle} {c} {mv.nom} : contact os contre os à la butée ({r['paire']})")
                erreurs += [f"{cle} {c} {mv.nom} : contact {x}" for x in r["contacts_inattendus"]]
                print(f"[{cle}] {c} {mv.nom} : {json.dumps(r, ensure_ascii=False)}")

    # --- 5. poses fonctionnelles
    fonctionnelles = {}
    for nom in POSES:
        r = mesurer_pose_fonctionnelle(els, nom)
        fonctionnelles[nom] = r
        erreurs += [f"pose {nom} : contact {x}" for x in r["contacts_inattendus"]]
        print(f"[poses] {nom} : {json.dumps(r, ensure_ascii=False)}")
    sections = {'repos': repos, 'butees': resultats, 'poses_fonctionnelles': fonctionnelles,
                'degagement': cj.degagement(resultats, H)}
    return co_ossature.normaliser(sections), resultats, bras_poses, erreurs


def main():
    a = arguments()
    sc = ex.scene_vide()
    erreurs = []
    s_obj, pts_sil, s_info = ex.silhouette(sc, Path(a.bundle), 2)
    me_sil = s_obj.data

    # --- 1. le pied de la silhouette, sous chaque cheville
    pied_sil = {c: jb.sommets_silhouette_pied(pts_sil, J.cheville(c)[0]) for c in COTES}
    print(f"[jambes] pied de la silhouette : {json.dumps(pied_sil)}")

    # --- 2. ossature
    gabarits, prep = ex.preparer_gabarits(Path(a.refs))
    coupes, info_coupes = sep.preparer_coupes(gabarits)
    coupes_j, info_j = jb.preparer_coupes(gabarits)
    coupes.update(coupes_j)
    mat = ex.materiau(cv.MATERIAUX["sq"]["nom"], cv.MATERIAUX["sq"]["couleur"], cv.MATERIAUX["sq"]["rugosite"])

    # --- 3. butées mesurées sur les modules, des deux côtés ; surfaces qui portent chaque butée
    butees, contacts_butee = {}, {}
    for cle, mod in MODULES:
        butees[cle], contacts_butee[cle] = {}, {}
        for c in COTES:
            ms = am.mesurer(mod, c, precision_deg=mod.PRECISION_AMPLITUDE_DEG)
            butees[cle][c] = {m.mouvement: m.butee_deg for m in ms}
            contacts_butee[cle][c] = {}
            for mv in mod.MOUVEMENTS:
                fixes, mobiles = am.separer(mod, c, mv)
                b = butees[cle][c][mv.nom]
                contacts_butee[cle][c][mv.nom] = am.premier_contact(fixes, mobiles, mv.axe(c), b + 0.3,
                                                                    am.centre_de(mod, mv, c)) if b is not None else []
    print(f"[jambes] butées {json.dumps(butees)}")

    # --- 4 et 5, pour chaque ossature (FR3DV2-4 étape 8, PR B) : avant (main de Dummy 13, copie), main_b5, apres
    #     (B5, miroir) — dans le même passage ; les sections publiées sont celles de « apres »
    par_config, erreurs_config = {}, {}
    for nom_cfg, main_cfg, droite_cfg in co_ossature.CONFIGURATIONS:
        els_cfg = scc.elements(coupes, gabarits, mat, main=main_cfg, droite=droite_cfg)
        print(f'[jambes] === configuration {nom_cfg} : main {main_cfg}, droite {droite_cfg}, {len(els_cfg)} éléments')
        sections, res_cfg, bras_cfg, err_cfg = mesurer_ossature(els_cfg, butees, contacts_butee)
        par_config[nom_cfg], erreurs_config[nom_cfg] = sections, err_cfg
        if nom_cfg == 'apres':
            els, resultats, bras_poses = els_cfg, res_cfg, bras_cfg
            erreurs += err_cfg
    avant_apres = co_ossature.section_avant_apres(par_config, erreurs_config)
    S = par_config['apres']
    repos, fonctionnelles = S['repos'], S['poses_fonctionnelles']
    print(f'[jambes] avant / après : {json.dumps(avant_apres["par_cause"])}')

    # --- 6. repères relus dans la scène : centres, ligne de charge, valgus (sur l'axe de la charnière)
    reperes = {}
    for c in COTES:
        h, g, ch = J.hanche(c), J.genou(c), J.cheville(c)
        k = [m for m in C2.MOUVEMENTS if m.nom == "flexion"][0].axe(c)
        reperes[c] = {"hanche": v3(h), "genou": v3(g), "cheville": v3(ch), "sous_talienne": v3(C3.centre_sous_talien(c)),
                      "genou_distance_signee_ligne_cm": round(J.distance_signee_genou_ligne(), 4),
                      "axe_genou": v3(k),
                      "valgus_axe_horizontale_deg": round(angle_entre(k, (k[0], k[1], 0.0)), 6),
                      "valgus_axe_perp_axe_mecanique_deg": round(abs(90.0 - angle_entre(k, J.axe_mecanique(c))), 6),
                      "pied_silhouette": pied_sil[c],
                      "pied_c3": {"talon_y": C3.talon(c)[1], "tete_metatarsiens_y": C3.tete_metatarsiens(c)[1]}}

    # --- 7. planches
    ex.eclairage_et_sol(sc)
    mat_sil = ex.materiau_calque("REF_mat_silhouette", (0.55, 0.62, 0.70), 0.40)
    cams, annot = {}, {"planches": {}}
    Mt0 = scc.matrices_tronc(None, None, {})
    for sujet, corps in PLANCHES.items():
        annot["planches"][sujet] = {}
        for vue in ("face", "trois-quarts", "profil"):
            d = Vector(VUES[vue]).normalized()
            droite = d.cross(Vector((0, 0, 1))).normalized()
            pts, liste = [], []
            n = len(corps)
            for i, spec in enumerate(corps):
                dec = tuple(droite * ((i - (n - 1) / 2) * ECART))
                coll = ex.collection(sc, f"PL_{sujet}_{vue}_{i}")
                if sujet in POSES:
                    jambes = POSES[spec]
                    poses_c = {}
                else:
                    poses_c = {c: spec[c] for c in COTES if c in spec}
                    jambes = {c: jb.pose_butee(module_de(m), mv, butees[m][c][mv]) for c, (m, mv) in poses_c.items()}
                bras = {}
                for c, (m, mv) in poses_c.items():
                    bras.update(bras_poses.get((m, c, mv)) or {})
                objs = scc.instancier(coll, els, Mt0, dec, f"~{sujet}_{vue}_{i}", bras or None, jambes)
                pts += [q for o in objs.values() if o.get("fr3d_source_ossature") or "_sq_" in o.name
                        for q in ex.sommets_monde(o)]
                if sujet not in POSES and i == 0:
                    so = bpy.data.objects.new(f"REF_silhouette~{sujet}_{vue}", me_sil)
                    so.data.materials.clear()
                    so.data.materials.append(mat_sil)
                    so.matrix_world = Matrix.Translation(Vector(dec))
                    coll.objects.link(so)
                Mj = scc.matrices_jambes(jambes)
                D = np.array(dec)
                ann = {"decalage": list(dec), "poses": {}, "art": {}}
                if sujet in POSES:
                    ann["nom"] = spec
                for c in COTES:
                    ann["art"][f"hanche.{c}"] = v3(point_niveau(Mj, c, "fixe", J.hanche(c)) + D)
                    ann["art"][f"genou.{c}"] = v3(point_niveau(Mj, c, "femur", J.genou(c)) + D)
                    ann["art"][f"cheville.{c}"] = v3(point_niveau(Mj, c, "tibia", J.cheville(c)) + D)
                    ann["art"][f"sous_talienne.{c}"] = v3(point_niveau(Mj, c, "talus", C3.centre_sous_talien(c)) + D)
                    ann["art"][f"pied.{c}"] = v3(point_niveau(Mj, c, "pied", C3.tete_metatarsiens(c)) + D)
                    if c in poses_c:
                        m, mv = poses_c[c]
                        r = resultats[m][c][mv]
                        ann["poses"][c] = {"module": m, "mouvement": mv, "butee_deg": butees[m][c][mv],
                                           "distance_cm": r["distance_cm"], "paire": r["paire"],
                                           "segment_cm": r["segment_cm"], "segment_paire": r["segment_paire"],
                                           "bras": r.get("bras")}
                liste.append(ann)
            cams[f"{sujet}_{vue}"] = camera(sc, f"REF_camera_{sujet}_{vue}", vue, pts,
                                            RESOLUTION_POSE if sujet in POSES else RESOLUTION)
            annot["planches"][sujet][vue] = liste
    bpy.data.objects.remove(s_obj, do_unlink=True)
    for o in list(gabarits.values()) + list(coupes.values()):
        bpy.data.objects.remove(o, do_unlink=True)
    sc.render.resolution_x, sc.render.resolution_y = RESOLUTION
    annot.update({"cameras": cams, "resultats": resultats, "fonctionnelles": fonctionnelles, "butees": butees,
                  "reperes": reperes, "titres_poses": TITRES_POSES})
    t = bpy.data.texts.new("FR3D_jambes")
    t.write(json.dumps(annot, ensure_ascii=False, default=float))
    sortie = Path(a.sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(sortie.resolve()), compress=True)

    rapport = {
        "ticket": "FR3DV2-4",
        "etape": "5, PR B — hanche C1, genou C2, cheville C3",
        "blender": bpy.app.version_string,
        "script": "fr3d/blender/scene_jambes.py",
        "silhouette": {"hauteur_mesuree_cm": s_info["hauteur_mesuree_cm"], "bundle_sha256": ex.sha256(Path(a.bundle))},
        "parametres": cj.parametres_scene(),
        "ossature": {**declaration_ossature([e.nom for e in els],
                                            droite=co_ossature.SCENES["fr3d/articulations/mesures_c1_c3.json"]["droite"]),
                     "reglages": d13.reglages_dict(), "retires_jambes": list(jb.RETIRES), "coupes": info_j,
                     "coques_dans_la_scene": sorted(o.name for o in bpy.data.objects if "fr3d_source" in o.keys()
                                                    and d13.classer(o["fr3d_source"]) == d13.COQUE),
                     **{k: v for k, v in prep.items() if k != "attaches"}},
        "valeur_contact": ex.CONTACT,
        "hauteur_reference_cm": H,
        "protocole": {
            "autre_jambe": "fixée au repos (debout) pendant chaque mesure, adduction comprise",
            "rotations_de_hanche": "genou fléchi à 90°",
            "exclus_de_la_distance": "pièces du module qui portent la liaison côté fixe (leur contact est la butée : "
                                     "`butee_contact`)"},
        "butees_modules_deg": butees,
        "repos": repos,
        "reperes": reperes,
        "butees": S["butees"],
        "poses_fonctionnelles": fonctionnelles,
        "degagement": S["degagement"],
        "avant_apres": avant_apres,
        "cameras": cams,
        "erreurs": erreurs,
    }
    Path(a.mesures).parent.mkdir(parents=True, exist_ok=True)
    Path(a.mesures).write_text(json.dumps(rapport, indent=2, ensure_ascii=False, default=float) + "\n", encoding="utf-8")
    print(f"[jambes] erreurs : {erreurs}")
    if erreurs:
        raise SystemExit("contrôles en échec :\n  - " + "\n  - ".join(erreurs))


if __name__ == "__main__":
    main()

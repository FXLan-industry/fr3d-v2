"""Scène FR3DV2-4, étape 6 — C4 orteils monté sur l'ossature entière (Dummy 13 + A1, A4, B2, B3, B4, C1, C2, C3, C4) :
butées mesurées os contre os, plan du sol, deux poses d'acceptation.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/scene_orteils.py -- \
        --refs C:/Sessions/_refs/fr3dv2-dummy13 --bundle <dossier>/human_base_meshes_bundle.blend \
        --sortie out/orteils/scene.blend --mesures fr3d/articulations/mesures_c4.json

Ce que fait le script, dans l'ordre :
1. ossature (comme fr3d/blender/scene_jambes.py : `scc.elements`, jambes C1 à C4 comprises) ;
2. butées de C4 MESURÉES sur ses maillages (fr3d.checks.amplitudes), des deux côtés, et la surface qui porte chaque
   butée ;
3. à chaque butée : distance minimale entre les orteils et tout le reste de l'ossature, paire nommée (pièces de la
   liaison côté pied exclues : leur contact EST la butée) ; la paire orteils / barre du pied est triviale à la butée —
   ce qui informe FR3DV2-24, c'est l'axe et le sol ;
4. PLAN DU SOL : rien ne descend sous z = 0 — au repos, à chaque butée, dans chaque pose ; hauteur de chaque point bas
   (tête des métatarsiens, bout des orteils, talon, point le plus bas de chaque pied) au-dessus de z = 0 ;
5. deux poses d'acceptation, angles d'une source citée (POSES) : « appui sur la pointe du pied » (demi-pointe, deux
   pieds, talon levé, MTP à 60°, la cible, sous sa butée) et « appui terminal, talon décollé » (un cliché d'angles de
   la marche, bassin fixe, pied droit au-dessus du sol : pas un appui) ;
   aucun contact os contre os, ce qui touche le sol nommé ; l'équilibre est HORS critère (pas de modèle de masses) ;
6. corps des planches, caméras, .blend (produit) et artefact JSON (versionné), `degagement` pour FR3DV2-24, `sol` à
   part (le sol n'est pas une pièce du maillage), `axe` (position, direction, amplitude).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

from fr3d import conventions as cv  # noqa: E402
from fr3d.articulations import c3_cheville as C3  # noqa: E402
from fr3d.articulations import c4_orteils as C4  # noqa: E402
from fr3d.articulations import jambe as J  # noqa: E402
from fr3d.blender import cadre_scene as cs  # noqa: E402
from fr3d.blender import exploration_dummy13 as ex  # noqa: E402
from fr3d.blender import jambes as jb  # noqa: E402
from fr3d.blender import scene_colonne_cou as scc  # noqa: E402
from fr3d.blender import scene_epaule_poignet as sep  # noqa: E402
from fr3d.blender import scene_jambes as sj  # noqa: E402
from fr3d.checks import amplitudes as am  # noqa: E402
from fr3d.checks import jambe as cj  # noqa: E402
from fr3d.checks import orteils as co  # noqa: E402
from fr3d.checks import ossature as co_ossature  # noqa: E402
from fr3d.checks.ossature import declaration as declaration_ossature  # noqa: E402
from fr3d.exploration import dummy13 as d13  # noqa: E402
from fr3d.render.planches import VUES  # noqa: E402

COTES = ("L", "R")
H = d13.TAILLE_REFERENCE_CM
AU_DELA_DEG = 40.0
ECART = 95.0
RESOLUTION = (2880, 1640)
POSES = co.POSES


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--refs", required=True)
    p.add_argument("--bundle", required=True)
    p.add_argument("--sortie", required=True)
    p.add_argument("--mesures", required=True)
    return p.parse_args(argv)


def v3(v):
    return [round(float(x), 4) for x in v]


def vec_decalage(dz) -> np.ndarray:
    """Un décalage du corps entier : un nombre (vertical seul, poses de l'étape 6) ou un vecteur (x, y, z) (pose
    talonnée : le corps avance et monte, passe du pied)."""
    if isinstance(dz, (int, float)):
        return np.array((0.0, 0.0, float(dz)))
    return np.array([float(x) for x in dz])


def tronc_decale(dz) -> dict:
    """Le corps entier translaté de dz : chaque niveau du tronc porte la translation, les membres suivent."""
    T = np.array(Matrix.Translation(Vector(tuple(vec_decalage(dz)))))
    return {k: T @ v for k, v in scc.matrices_tronc(None, None, {}).items()}


def point(Mj, c, niveau, p, dz=0.0):
    q = Mj[c][niveau] @ np.array([*p, 1.0])
    return q[:3] + vec_decalage(dz)


def sol(pose: scc.Pose, jambes: dict, dz: float = 0.0) -> dict:
    """Le plan du sol z = 0 : point le plus bas de toute l'ossature (et sa pièce), et, par pied, la hauteur au-dessus
    du sol de la tête des métatarsiens (axe et dessous des joues), du bout des orteils, du talon, et le point le plus
    bas du pied."""
    Mj = scc.matrices_jambes(jambes)
    bas = min(((float(s.co[:, 2].min()), s.el.nom) for s in pose.sol.values()), key=lambda x: (x[0], x[1]))
    out = {"point_bas_cm": round(bas[0], 4), "piece_la_plus_basse": bas[1], "pieds": {}}
    for c in COTES:
        M = point(Mj, c, "pied", C4.centre(c), dz)
        B = point(Mj, c, "orteils", C4.bout_orteils(c), dz)
        T = point(Mj, c, "pied", C3.talon(c), dz)
        pied = [s for s in pose.sol.values() if s.el.cote == c and s.el.jambe in ("talus", "pied", "orteils")]
        bp = min(((float(s.co[:, 2].min()), s.el.nom) for s in pied), key=lambda x: (x[0], x[1]))
        out["pieds"][c] = {
            "tete_metatarsiens": {"axe_z": round(float(M[2]), 4), "dessous_z": round(float(M[2]) - C4.PARAMS.rayon_joue, 4)},
            "bout_orteils": {"centre_z": round(float(B[2]), 4), "dessous_z": round(float(B[2]) - C4.PARAMS.rayon_phalanges, 4)},
            "talon": {"centre_z": round(float(T[2]), 4), "dessous_z": round(float(T[2]) - C3.PARAMS.rayon_barre, 4)},
            "point_bas": {"z": round(bp[0], 4), "piece": bp[1]},
            # passe du pied : l'assise du talon et l'appui de l'avant-pied (points du sol liés au pied, au repos à z = 0)
            "assise_talon_z": round(float(point(Mj, c, "pied", C4.talon_semelle(c), dz)[2]), 4),
            "appui_avant_z": round(float(point(Mj, c, "pied", C4.appui_avant(c), dz)[2]), 4),
        }
    return out


def mesurer_pose_entiere(els, jambes, dz) -> dict:
    """Une pose des deux jambes, corps décalé de dz : contacts entre pièces d'os différents, distance de chaque jambe
    posée au reste (tronc et bras, autre jambe), paire nommée, et le sol."""
    Mt = tronc_decale(dz)
    pose = scc.Pose(els, Mt, None, None, jambes)
    out = {"contacts_inattendus": pose.contacts_inattendus(), "par_jambe": {}, "sol": sol(pose, jambes, dz)}
    for c in COTES:
        mob = pose.ou(lambda e, c=c: e.cote == c and e.jambe != "fixe")
        exclus = sj.noms_liaison(sj.C1, c, "flexion")
        reste = {"tronc_bras": pose.ou(lambda e: (e.cote is None or e.jambe == "fixe") and e.nom not in exclus),
                 "autre_jambe": pose.ou(lambda e, c=c: e.cote not in (None, c) and e.jambe != "fixe")}
        par = {k: dict(zip(("cm", "paire"), sep.distance(mob, v))) for k, v in reste.items()}
        kmin = min(par, key=lambda k: (par[k]["cm"] if par[k]["cm"] is not None else float("inf"), k))
        out["par_jambe"][c] = {"distance_cm": par[kmin]["cm"], "paire": par[kmin]["paire"], "cible": kmin,
                               "par_cible": par}
    return out


def dz_demi_pointe(jambes) -> float:
    """Le corps monte de ce qu'il faut pour que la tête des métatarsiens revienne à sa hauteur de repos (l'appui)."""
    Mj = scc.matrices_jambes(jambes)
    return float(C4.centre("L")[2] - point(Mj, "L", "pied", C4.centre("L"))[2])


def mesurer_ossature(els, butees, contacts_butee) -> tuple[dict, dict, dict, list]:
    """Repos, butées de C4, poses d'acceptation sur UNE ossature (FR3DV2-4 étape 8, PR B : appelée pour chaque
    configuration de fr3d.checks.ossature.CONFIGURATIONS). Renvoie (sections, résultats, poses, erreurs) ; les
    sections `degagement` et `sol` sont déduites des mesures."""
    erreurs = []
    # --- 3-4. repos, butées, sol
    p0 = scc.Pose(els, scc.matrices_tronc(None, None, {}))
    repos = {"contacts_inattendus": p0.contacts_inattendus(), "sol": sol(p0, {})}
    erreurs += [f"repos : contact {x}" for x in repos["contacts_inattendus"]]
    resultats = {"C4_orteils": {c: {} for c in COTES}}
    for c in COTES:
        for mv in C4.MOUVEMENTS:
            b = butees[c][mv.nom]
            pj = jb.pose_butee(C4, mv.nom, b)
            r = sj.mesurer_pose(els, c, C4, mv.nom, pj)
            col, pcol = sj.premiere_collision(els, c, C4, mv.nom, b, b + AU_DELA_DEG)
            pose = scc.Pose(els, scc.matrices_tronc(None, None, {}), None, None, {c: pj})
            r.update({"butee_deg": b, "pose": pj, "butee_contact": contacts_butee[c][mv.nom],
                      "premiere_collision_corps_deg": col, "premiere_collision_paire": pcol,
                      "sol": sol(pose, {c: pj})})
            resultats["C4_orteils"][c][mv.nom] = r
            if r["distance_cm"] is None or r["distance_cm"] <= 0:
                erreurs.append(f"C4_orteils {c} {mv.nom} : contact os contre os à la butée ({r['paire']})")
            erreurs += [f"C4_orteils {c} {mv.nom} : contact {x}" for x in r["contacts_inattendus"]]
            print(f"[C4] {c} {mv.nom} : {json.dumps(r, ensure_ascii=False, default=float)}")

    # --- 5. poses d'acceptation
    poses = {}
    for nom, P in POSES.items():
        jambes = P["jambes"]
        if P["verticale"] == "talon":     # passe du pied : translation calculée par c4_orteils.pose_talon
            dz = tuple(P["translation_cm"])
            r = mesurer_pose_entiere(els, jambes, dz)
            pt = C4.pose_talon(P["hauteur_cm"])
            r.update({"jambes": jambes, "translation_cm": [round(x, 4) for x in dz],
                      "decalage_vertical_cm": round(dz[2], 4), "hauteur_cm": P["hauteur_cm"],
                      "inclinaison_deg": pt["inclinaison_deg"], "bassin": pt["bassin"], "course": pt["course"]})
        else:
            dz = dz_demi_pointe(jambes) if P["verticale"] == "tete_au_sol" else 0.0
            r = mesurer_pose_entiere(els, jambes, dz)
            r.update({"jambes": jambes, "decalage_vertical_cm": round(dz, 4)})
        poses[nom] = r
        erreurs += [f"pose {nom} : contact {x}" for x in r["contacts_inattendus"]]
        print(f"[poses] {nom} : {json.dumps(r, ensure_ascii=False, default=float)}")
    poses_art = {nom: {**poses[nom], 'source': POSES[nom]['source'], 'instant': POSES[nom]['instant'],
                       'appui': POSES[nom]['appui'], 'verticale': POSES[nom]['verticale']} for nom in POSES}
    sections = {'repos': repos, 'butees': resultats, 'poses': poses_art,
                'degagement': cj.degagement(resultats, H, ('C4_orteils',)),
                'sol': co.section_sol(repos, resultats, poses)}
    return co_ossature.normaliser(sections), resultats, poses, erreurs


def main():
    a = arguments()
    sc = ex.scene_vide()
    erreurs = []
    s_obj, pts_sil, s_info = ex.silhouette(sc, Path(a.bundle), 2)
    me_sil = s_obj.data

    # --- 1. ossature
    gabarits, prep = ex.preparer_gabarits(Path(a.refs))
    coupes, _ = sep.preparer_coupes(gabarits)
    coupes_j, info_j = jb.preparer_coupes(gabarits)
    coupes.update(coupes_j)
    mat = ex.materiau(cv.MATERIAUX["sq"]["nom"], cv.MATERIAUX["sq"]["couleur"], cv.MATERIAUX["sq"]["rugosite"])

    # --- 2. butées de C4, des deux côtés, et la surface qui porte chaque butée
    butees, contacts_butee = {}, {}
    for c in COTES:
        ms = am.mesurer(C4, c, precision_deg=C4.PRECISION_AMPLITUDE_DEG)
        butees[c] = {m.mouvement: m.butee_deg for m in ms}
        contacts_butee[c] = {}
        for mv in C4.MOUVEMENTS:
            fixes, mobiles = am.separer(C4, c, mv)
            contacts_butee[c][mv.nom] = am.premier_contact(fixes, mobiles, mv.axe(c), butees[c][mv.nom] + 0.3,
                                                           am.centre_de(C4, mv, c))
    print(f"[orteils] butées {json.dumps(butees)}")

    # --- 3 à 5, pour chaque ossature (FR3DV2-4 étape 8, PR B) : avant (main de Dummy 13, copie), main_b5, apres
    #     (B5, miroir) — dans le même passage ; les sections publiées sont celles de « apres »
    par_config, erreurs_config = {}, {}
    for nom_cfg, main_cfg, droite_cfg in co_ossature.CONFIGURATIONS:
        els_cfg = scc.elements(coupes, gabarits, mat, main=main_cfg, droite=droite_cfg)
        print(f'[orteils] === configuration {nom_cfg} : main {main_cfg}, droite {droite_cfg}, {len(els_cfg)} éléments')
        sections, res_cfg, poses_cfg, err_cfg = mesurer_ossature(els_cfg, butees, contacts_butee)
        par_config[nom_cfg], erreurs_config[nom_cfg] = sections, err_cfg
        if nom_cfg == 'apres':
            els, resultats, poses = els_cfg, res_cfg, poses_cfg
            erreurs += err_cfg
    avant_apres = co_ossature.section_avant_apres(par_config, erreurs_config)
    S = par_config['apres']
    repos = S['repos']
    print(f'[orteils] avant / après : {json.dumps(avant_apres["par_cause"])}')

    # --- 6. axe (FR3DV2-24 : position, direction, amplitude)
    axe = {c: {"centre": v3(C4.centre(c)), "direction": v3(C4.AXE),
               "axe_de_l_extension": v3(C4.MOUVEMENTS[0].axe(c)),
               "definition": "axe transverse des 1re et 2e têtes (Bojsen-Møller 1979), parallèle à X",
               "y_cm": C4.centre(c)[1], "z_cm": C4.centre(c)[2],
               "amplitude_deg": {"extension": butees[c]["extension"], "flexion": butees[c]["flexion"]},
               "dette": "axe oblique des têtes 2 à 5 non construit"} for c in COTES}

    # --- 7. planches
    ex.eclairage_et_sol(sc)
    mat_sil = ex.materiau_calque("REF_mat_silhouette", (0.55, 0.62, 0.70), 0.40)
    planches = {
        "orteils": {"vues": ("face", "trois-quarts", "profil"),
                    "corps": [{"titre": "repos", "jambes": {}, "dz": 0.0},
                              {"titre": "butees", "jambes": {"L": jb.pose_butee(C4, "extension", butees["L"]["extension"]),
                                                              "R": jb.pose_butee(C4, "flexion", butees["R"]["flexion"])},
                               "dz": 0.0}]},
        "demipointe": {"vues": ("profil",),
                       "corps": [{"titre": "repos", "jambes": {}, "dz": 0.0},
                                 {"titre": "demi_pointe", "jambes": POSES["demi_pointe"]["jambes"],
                                  "dz": poses["demi_pointe"]["decalage_vertical_cm"]}]},
    }
    cams, annot = {}, {"planches": {}}
    for sujet, pl in planches.items():
        annot["planches"][sujet] = {}
        for vue in pl["vues"]:
            d = Vector(VUES[vue]).normalized()
            droite = d.cross(Vector((0, 0, 1))).normalized()
            pts, liste, objets = {}, [], []
            n = len(pl["corps"])
            for i, corps in enumerate(pl["corps"]):
                dec = tuple(droite * ((i - (n - 1) / 2) * ECART))
                coll = ex.collection(sc, f"PL_{sujet}_{vue}_{i}")
                Mt = tronc_decale(corps["dz"])
                suffixe = f"~{sujet}_{vue}_{i}"
                objs = scc.instancier(coll, els, Mt, dec, suffixe, None, corps["jambes"])
                pts.update(cs.points_ossature(objs.values()))      # ossature seule (passe du pied)
                pts[f"crane:corps_{i}"] = [cs.sommet_crane(Mt["tete"], dec)]
                objets += list(objs.values())
                if i == 0:
                    so = bpy.data.objects.new(f"REF_silhouette~{sujet}_{vue}", me_sil)
                    so.data.materials.clear()
                    so.data.materials.append(mat_sil)
                    so.matrix_world = Matrix.Translation(Vector(dec))
                    coll.objects.link(so)
                Mj = scc.matrices_jambes(corps["jambes"])
                D = np.array(dec)
                ann = {"decalage": list(dec), "titre": corps["titre"], "dz": corps["dz"], "art": {}, "pieds": {}}
                for c in COTES:
                    ann["art"][f"orteils.{c}"] = v3(point(Mj, c, "pied", C4.centre(c), corps["dz"]) + D)
                    ann["art"][f"cheville.{c}"] = v3(point(Mj, c, "tibia", J.cheville(c), corps["dz"]) + D)
                    talon = point(Mj, c, "pied", C3.talon(c), corps["dz"]) + D
                    bout = point(Mj, c, "orteils", C4.bout_orteils(c), corps["dz"]) + D
                    ann["pieds"][c] = {
                        "objets": sorted(e.nom + suffixe for e in els
                                         if e.cote == c and e.jambe in ("talus", "pied", "orteils")),
                        "orteils": sorted(e.nom + suffixe for e in els if e.cote == c and e.jambe == "orteils"),
                        "centre": v3((talon + bout) / 2), "talon": v3(talon), "bout": v3(bout),
                        "sol_z": 0.0}
                liste.append(ann)
            cams[f"{sujet}_{vue}"] = sj.camera(sc, f"REF_camera_{sujet}_{vue}", vue, pts, objets, RESOLUTION)
            annot["planches"][sujet][vue] = liste
    bpy.data.objects.remove(s_obj, do_unlink=True)
    for o in list(gabarits.values()) + list(coupes.values()):
        bpy.data.objects.remove(o, do_unlink=True)
    sc.render.resolution_x, sc.render.resolution_y = RESOLUTION
    annot.update({"cameras": cams, "resultats": resultats, "poses": poses, "butees": butees, "repos": repos,
                  "axe": axe, "rayon_phalanges_cm": C4.PARAMS.rayon_phalanges})
    erreurs += cs.erreurs_debord(cams)
    t = bpy.data.texts.new("FR3D_orteils")
    t.write(json.dumps(annot, ensure_ascii=False, default=float))
    sortie = Path(a.sortie)
    sortie.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(sortie.resolve()), compress=True)

    rapport = {
        "ticket": "FR3DV2-4",
        "etape": "6 — C4 orteils",
        "blender": bpy.app.version_string,
        "script": "fr3d/blender/scene_orteils.py",
        "silhouette": {"hauteur_mesuree_cm": s_info["hauteur_mesuree_cm"], "bundle_sha256": ex.sha256(Path(a.bundle))},
        "parametres": cj.parametres_scene(),
        "ossature": {**declaration_ossature([e.nom for e in els],
                                            droite=co_ossature.SCENES["fr3d/articulations/mesures_c4.json"]["droite"]),
                     "reglages": d13.reglages_dict(), "retires_jambes": list(jb.RETIRES), "coupes": info_j,
                     "coques_dans_la_scene": sorted(o.name for o in bpy.data.objects if "fr3d_source" in o.keys()
                                                    and d13.classer(o["fr3d_source"]) == d13.COQUE)},
        "valeur_contact": ex.CONTACT,
        "hauteur_reference_cm": H,
        "protocole": {
            "autre_jambe": "au repos (debout) pendant chaque mesure de butée",
            "exclus_de_la_distance": "pièces de C4 portées par le pied (tenon, axe, pont de butée) : leur contact est "
                                     "la butée (`butee_contact`)",
            "sol": "plan z = 0 ; la hauteur de 160,00 cm se mesure depuis la semelle : rien ne passe dessous",
            "paire_triviale": "à la butée, la paire la plus proche est orteils / barre du pied (même pied) : elle "
                              "n'informe pas FR3DV2-24 ; ce qui l'informe, c'est l'axe, sa position, l'amplitude et "
                              "le sol",
            "equilibre": "hors critère : pas de modèle de masses"},
        "butees_modules_deg": {"C4_orteils": butees},
        "repos": repos,
        "axe": axe,
        "butees": S["butees"],
        "poses": S["poses"],
        "degagement": S["degagement"],
        "sol": S["sol"],
        "avant_apres": avant_apres,
        "cameras": cams,
        "erreurs": erreurs,
    }
    Path(a.mesures).parent.mkdir(parents=True, exist_ok=True)
    Path(a.mesures).write_text(json.dumps(rapport, indent=2, ensure_ascii=False, default=float) + "\n", encoding="utf-8")
    print(f"[orteils] erreurs : {erreurs}")
    if erreurs:
        raise SystemExit("contrôles en échec :\n  - " + "\n  - ".join(erreurs))


if __name__ == "__main__":
    main()

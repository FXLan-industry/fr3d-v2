"""Passe 11 (FR3DV2-4, passe du pied) — l'ossature entière pied à plat, puis talonnée à 4 et à 5 cm (Cycles CPU).

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/planche_pied.py -- \
        --refs C:/Sessions/_refs/fr3dv2-dummy13 --dossier content/rendus/FR3DV2-4-passe-11 \
        --mesures fr3d/articulations/planches_passe11.json --echantillons 128

Ce que Tony juge, sur images : face, trois-quarts et profil, corps entier, pieds dans le cadre —
- `<vue>-repos-pied.png` : le repos de l'ossature nue, pied à plat, semelle à z = 0 ;
- `<vue>-<angle>-pied.png` : la pose talonnée à 4 cm et à 5 cm (`angle` = inclinaison du pied arrondie au degré) ;
- `planche-ensemble-pied.png` : les trois profils (repos, 4 cm, 5 cm) côte à côte, tels quels — pour voir l'écart.
Les trois planches d'une même vue ont le MÊME cadre (calculé sur l'ossature des trois poses réunies) : on passe de
l'une à l'autre sans que l'échelle bouge. Aucune coque, aucune chaussure (FR3DV2-24), aucune silhouette.

Sur chaque planche, un ENCART du pied gauche (copie agrandie à échelle fixe, ×k, le même k pour toute la passe) dans
la marge grise, avec le sol : k est le plus petit entier qui porte le diamètre des phalanges au-delà de 12 px dans
l'image -web (contrôlé, mise_en_page.controler_encarts). Les chiffres affichés sont LUS dans
fr3d/articulations/mesures_c4.json (scène scene_orteils, poses talon_4cm et talon_5cm) : rien n'est mesuré ici.

Cadre : fr3d.render.cadrage.cadre (règle de la PR C) sur l'ossature seule — sommets posés des pièces FR2_* et
extrémités posées des os FR2_os_* ; marge de la figure au bord mesurée sur le masque de rendu.
"""
from __future__ import annotations

import argparse
import datetime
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
from fr3d.articulations import c4_orteils as C4  # noqa: E402
from fr3d.articulations import jambe as J  # noqa: E402
from fr3d.blender import exploration_dummy13 as ex  # noqa: E402
from fr3d.blender import jambes as jb  # noqa: E402
from fr3d.blender import planche_ossature as po  # noqa: E402
from fr3d.blender import rendu_epaule_poignet as rep  # noqa: E402
from fr3d.blender import rendu_exploration as rx  # noqa: E402
from fr3d.blender import rendu_orteils as ro  # noqa: E402
from fr3d.blender import scene_colonne_cou as scc  # noqa: E402
from fr3d.blender import scene_epaule_poignet as sep  # noqa: E402
from fr3d.checks import ossature as co  # noqa: E402
from fr3d.exploration import dummy13 as d13  # noqa: E402
from fr3d.render import cadrage as cg  # noqa: E402
from fr3d.render import etiquettes as et  # noqa: E402
from fr3d.render import mise_en_page as mp  # noqa: E402
from fr3d.render.planches import VUES, nom_planche  # noqa: E402
from fr3d.squelette import os_du_squelette  # noqa: E402

fr = rx.fr
SCRIPT = "fr3d/blender/planche_pied.py"
ARTEFACT_SCENE = "fr3d/articulations/mesures_c4.json"
RESOLUTION = (1440, 1640)
H_TITRE, H_ETIQ, R_CERCLE, GARDE_PX = 30, 26, 70, 12.0
CONFIG = "apres"
GRIS_SOL = (0.25, 0.25, 0.25)
VUE_TEXTE = po.VUE_TEXTE
VUES_PASSE = ("face", "trois-quarts", "profil")
NIVEAUX_JAMBE = ("femur", "tibia", "talus", "pied", "orteils")


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--refs", required=True)
    p.add_argument("--dossier", required=True)
    p.add_argument("--mesures", required=True)
    p.add_argument("--echantillons", type=int, default=16)
    p.add_argument("--sans-rendu", action="store_true")
    return p.parse_args(argv)


def poses(scene: dict) -> list[dict]:
    """Les trois poses de la passe, valeurs LUES dans l'artefact de la scène."""
    out = [{"cle": "repos", "pose_nom": "repos", "hauteur_cm": 0.0, "jambes": {}, "translation_cm": [0.0, 0.0, 0.0],
            "mesure": {"sol": scene["repos"]["sol"]}}]
    for h in C4.HAUTEURS_TALON_CM:
        r = scene["poses"][f"talon_{h:g}cm"]
        out.append({"cle": f"talon{h:g}", "pose_nom": str(round(r["inclinaison_deg"])), "hauteur_cm": h,
                    "jambes": r["jambes"], "translation_cm": r["translation_cm"], "mesure": r})
    return out


def matrices_tronc_translatees(t) -> dict:
    T = np.array(Matrix.Translation(Vector(tuple(t))))
    return {k: T @ v for k, v in scc.matrices_tronc(None, None, {}).items()}


def points_os(t, jambes) -> dict:
    """Extrémités des os du squelette posées : tout le corps translaté de t ; os de jambe par leur niveau
    (fr3d.blender.jambes.matrices_jambe) ; bras et tronc au repos."""
    T = np.array(Matrix.Translation(Vector(tuple(t))))
    Mj = scc.matrices_jambes(jambes)
    out = {}
    for o in os_du_squelette():
        nom, _, c = o.nom.removeprefix("FR2_os_").partition(".")
        M = T @ Mj[c][nom] if c and nom in NIVEAUX_JAMBE else T
        out[o.nom] = [tuple(float(x) for x in (M @ np.array([*p, 1.0]))[:3]) for p in (o.tete, o.queue)]
    return out


def visibilite(cle):
    for c in bpy.data.collections:
        if c.name.startswith("PL_"):
            c.hide_render = c.name not in (f"PL_{cle}_0", f"PL_{cle}_0_encart")


def px_par_cm_web(cam: dict) -> float:
    w, h = cam["resolution"]
    return (rx.LARGEUR_WEB / w) / (cam["ortho_scale_cm"] / max(w, h))


def facteur_encart(cams: dict) -> int:
    d = 2 * C4.PARAMS.rayon_phalanges
    pire = min(px_par_cm_web(c) for c in cams.values())
    k = 1
    while not d * k * pire > mp.SEUIL_PX_WEB + 1.0:
        k += 1
    return k


def pied_gauche(objs: dict) -> list:
    """Les objets du pied gauche (pièces des niveaux talus, pied, orteils ; aucune pièce de Dummy 13 n'y est)."""
    return [o for n, o in sorted(objs.items()) if n.endswith(".L") and n.startswith("FR2_")
            and o.get("fr3d_niveau_jambe") in ("talus", "pied", "orteils")]


def poser_encart(sc, cal, cle, pieds, centre_pied, k, masque0, occupes, cam, hauteur):
    coll = bpy.data.collections.new(f"PL_{cle}_0_encart")
    sc.collection.children.link(coll)
    b0 = ro.boite_px(cal, pieds)
    bw, bh = (b0[2] - b0[0]) * k, (b0[3] - b0[1]) * k
    cible = cal.px(centre_pied)
    texte = f"encart ×{k} : pied gauche" + (f", talon {fr(hauteur, 0)} cm" if hauteur else ", à plat")
    # la place réservée couvre l'encart ET son libellé (plus large que l'encart de trois-quarts)
    b = ro.chercher_place((max(bw, cal.largeur_texte(texte, H_ETIQ)) + 32, bh + 16 + 64), cible, masque0, occupes,
                          cal.w, cal.h)
    occupes.append(b)
    cx, cy = (b[0] + b[2]) / 2, b[1] + 64 + (bh + 16) / 2
    c0 = (b0[0] + b0[2]) / 2, (b0[1] + b0[3]) / 2
    P0, P1 = ro.point_plan(cal, *c0), ro.point_plan(cal, cx, cy)
    T = Matrix.Translation(P1) @ Matrix.Scale(k, 4) @ Matrix.Translation(-P0)
    nouveaux = []
    for o in pieds:
        n = bpy.data.objects.new(o.name.split("~")[0] + f"~encart_{cle}", o.data)
        n.matrix_world = T @ o.matrix_world
        n.visible_shadow = False
        coll.objects.link(n)
        nouveaux.append(n)
    bpy.context.view_layer.update()
    bb = ro.boite_px(cal, nouveaux)
    sol = cal.px(T @ Vector((centre_pied[0], centre_pied[1], 0.0)))
    cal.trait((bb[0] - 6, sol[1]), (bb[2] + 6, sol[1]), 2, GRIS_SOL, 1)
    orteils = [n for n in nouveaux if "_orteils_" in n.name]
    bo = ro.boite_px(cal, orteils)
    cal.cartouche(texte, (bb[0] + bb[2]) / 2, bb[1] - 36, H_ETIQ, rx.NOIR, "CENTER")
    ppcm = px_par_cm_web(cam)
    return {"nom": f"pied gauche ({cle})", "facteur": k, "boite": [round(v, 1) for v in bb],
            "sur_figure": bool(masque0.occupe(bb, GARDE_PX)),
            "orteils_px_web": round(2 * C4.PARAMS.rayon_phalanges * k * ppcm, 2),
            "orteils_boite_px_web": [round((bo[2] - bo[0]) * rx.LARGEUR_WEB / cal.w, 1),
                                     round((bo[3] - bo[1]) * rx.LARGEUR_WEB / cal.w, 1)],
            "orteils_px_web_sans_encart": round(2 * C4.PARAMS.rayon_phalanges * ppcm, 2)}


def textes_pose(P) -> tuple[str, str, list[str]]:
    """(titre, étiquette du pied gauche, lignes de légende) — valeurs lues."""
    m = P["mesure"]
    pied = m["sol"]["pieds"]["L"]
    if P["hauteur_cm"] == 0:
        return ("Repos : ossature nue, pied à plat",
                f"G pied à plat\ntalon osseux à {fr(pied['talon']['dessous_z'], 1)} cm du sol",
                ["Repos : pied à plat, semelle à z = 0 ; 160,00 cm pieds nus, mesurés depuis la semelle.",
                 f"Rien sous z = 0 : point le plus bas à {fr(m['sol']['point_bas_cm'], 2)} cm (bout des orteils)."])
    a, h = m["inclinaison_deg"], P["hauteur_cm"]
    cm_, cc = m["course"]["mtp"], m["course"]["cheville"]
    t = m["translation_cm"]
    tenu = "tenu" if cm_["minimum_tenu"] else "NON TENU"
    return (f"Talon {fr(h, 0)} cm : pied incliné de {fr(a, 1)}°",
            f"G MTP {fr(a, 1)}° : reste {fr(cm_['reste_a_la_butee_deg'], 1)}°\ncheville {fr(a, 1)}° : reste "
            f"{fr(cc['reste_a_la_butee_deg'], 1)}°",
            [f"Talon {fr(h, 0)} cm (assise mesurée {fr(pied['assise_talon_z'], 2)} cm) : pied tourné de {fr(a, 2)}° sur "
             f"l'avant-pied ; corps +{fr(t[2], 2)} cm, avancé de {fr(-t[1], 2)} cm.",
             f"MTP : {fr(a, 1)}° pris sur 60°, reste {fr(cm_['reste_a_la_butee_deg'], 1)}° avant la butée 61° (marche : "
             f"45° minimum, {tenu}).",
             f"Cheville : {fr(a, 1)}° pris sur 50°, reste {fr(cc['reste_a_la_butee_deg'], 1)}° avant la butée 51°."])


def annoter(sc, cam_obj, cam, P, vue, cle, objs, k, dossier, masque0):
    cal = rx.Calque2D(sc, cam_obj)
    titre, etiq, lignes = textes_pose(P)
    t = np.array(P["translation_cm"])
    Mj = scc.matrices_jambes(P["jambes"])
    A = (Mj["L"]["tibia"] @ np.array([*J.cheville("L"), 1.0]))[:3] + t
    M = (Mj["L"]["pied"] @ np.array([*C4.centre("L"), 1.0]))[:3] + t
    pa, pm = cal.px(Vector(A)), cal.px(Vector(M))
    ecart = math.dist(pa, pm)
    ce = ((pa[0] + pm[0]) / 2, (pa[1] + pm[1]) / 2)
    rayon = min(mp.FACTEUR_RAYON_MAX * R_CERCLE - 2, ecart / 2 + R_CERCLE * 0.6)
    cercles = [(ce, rayon)]
    cal.cartouche(titre, cal.w / 2, 44, H_TITRE, rx.NOIR, "CENTER")
    # légende EN HAUT, sous le titre : le corps est cadré bas (pieds à 160 px du bord) et le cercle du pied y descend
    lignes = [f"{VUE_TEXTE[vue]} ; ossature nue entière ; aucune coque, aucune chaussure."] + lignes + [
        "Dummy 13 © 2024 Gabriel Rosiak, CC BY 4.0 ; Human Base Meshes, Blender Foundation, CC0.",
        f"Encart ×{k} : pied gauche, trait gris = le sol. Valeurs : mesures_c4.json (scene_orteils)."]
    y = 92
    for ligne in lignes:
        cal.cartouche(ligne, 20, y, 19)
        y += 34
    bas_legende = y
    for c, r in cercles:
        cal.anneau(c, r - 3, r + 2, rx.ROUGE, 3, role="zone")
    cal.rayon_ref = R_CERCLE
    po._relever_corps(cal, cle)
    # le trait vers le pied gauche ne traverse pas non plus les jambes : bas de jambe et pied de chaque côté (de face,
    # l'étiquette se pose de l'autre côté du corps ; un trait par-dessus le pied droit est refusé)
    for c in ("L", "R"):
        sel = [o for n, o in objs.items() if n.endswith(f".{c}") and o.get("fr3d_niveau_jambe") in ("tibia", "talus",
                                                                                                    "pied", "orteils")]
        cal.relever_polygone(f"bas de jambe {c} (corps 0)", mp.enveloppe_convexe(cal.px_sommets(sel).tolist()))
    occupes =[list(p) for p in cal.plaques] + [(c[0] - r - 8, c[1] - r - 8, c[0] + r + 8, c[1] + r + 8)
                                               for c, r in cercles]
    occupes.append((0, 0, cal.w, bas_legende + 10))
    pieds = pied_gauche(objs)
    centre_pied = Vector(((A + M) / 2).tolist())
    encart = poser_encart(sc, cal, cle, pieds, centre_pied, k, masque0, occupes, cam, P["hauteur_cm"])
    masque = rep.masque_figure(sc, dossier)        # encart compris : l'étiquette ne s'y pose pas
    demandes = [{"cle": "pied", "texte": etiq, "largeur": cal.largeur_texte(etiq, H_ETIQ), "lignes": 2, "cible": ce,
                 "rayon": rayon, "valeur": True, "cote": None}]
    places = et.placer_autour(demandes, cal.w, cal.h, H_ETIQ, cercles=cercles, obstacles=list(cal.plaques),
                              masque=masque, marge_figure=GARDE_PX + 2, polygones=[q["points"] for q in cal.polygones])
    par = {d["cle"]: d for d in demandes}
    for e in places:
        dm = par[e.cle]
        bord, bout = e.trait
        cal.trait(bord, bout, 3, rx.ROUGE, 2)
        cal.relever_trait(e.texte, bord, bout, dm["cible"], dm["rayon"])
        cal.plaque(e.boite)
        cal.texte(e.texte, e.boite[0] + 8, (e.boite[1] + e.boite[3]) / 2, H_ETIQ, rx.ROUGE, 2)
    return cal, masque, encart, len(places) == len(demandes)


def main():
    a = arguments()
    scene = json.loads((RACINE / ARTEFACT_SCENE).read_text(encoding="utf-8"))
    P_ = poses(scene)
    sc = ex.scene_vide()
    gabarits, _ = ex.preparer_gabarits(Path(a.refs))
    coupes, _ = sep.preparer_coupes(gabarits)
    coupes_j, _ = jb.preparer_coupes(gabarits)
    coupes.update(coupes_j)
    mat = ex.materiau(cv.MATERIAUX["sq"]["nom"], cv.MATERIAUX["sq"]["couleur"], cv.MATERIAUX["sq"]["rugosite"])
    main_, droite = next((m, d) for n, m, d in co.CONFIGURATIONS if n == CONFIG)
    els = scc.elements(coupes, gabarits, mat, main=main_, droite=droite)
    niveaux = {e.nom: e.jambe for e in els}
    decl = co.declaration([e.nom for e in els], droite=droite)
    ex.eclairage_et_sol(sc)
    cams, objs_par, planches = {}, {}, []
    for vue in VUES_PASSE:
        union = {}
        for P in P_:
            cle = f"{P['cle']}_{vue}"
            coll = ex.collection(sc, f"PL_{cle}_0")
            Mt = matrices_tronc_translatees(P["translation_cm"])
            objs = scc.instancier(coll, els, Mt, (0.0, 0.0, 0.0), f"~{cle}", None, P["jambes"])
            for n, o in objs.items():
                o["fr3d_niveau_jambe"] = niveaux[n]
            objs_par[cle] = objs
            union.update({f"{o['fr3d_instance']}~{P['cle']}": ex.sommets_monde(o) for o in objs.values()
                          if not cg.provisoire(o["fr3d_instance"])})
            union.update({f"{n}~{P['cle']}": v for n, v in points_os(P["translation_cm"], P["jambes"]).items()})
            planches.append((P, vue, cle))
        d = Vector(VUES[vue]).normalized()
        c = cg.cadre(union, tuple(d), RESOLUTION)
        for P in P_:
            cle = f"{P['cle']}_{vue}"
            cam = bpy.data.cameras.new(f"REF_camera_pied_{cle}")
            cam.type, cam.ortho_scale = "ORTHO", c["echelle_cm"]
            cam.clip_start, cam.clip_end = 1.0, 10000.0
            oc = bpy.data.objects.new(f"REF_camera_pied_{cle}", cam)
            oc.location = Vector(c["centre"]) - d * 2000.0
            oc.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
            sc.collection.objects.link(oc)
            cams[f"pied_{cle}"] = {"objet": oc.name, "ortho_scale_cm": c["echelle_cm"], "resolution": list(RESOLUTION),
                                   "cadre": json.loads(json.dumps(c)), **ex.releve_camera(oc, vue)}
    coques = sorted(o.name for o in bpy.data.objects if "fr3d_source" in o.keys()
                    and d13.classer(o["fr3d_source"]) == d13.COQUE)
    for o in list(gabarits.values()) + list(coupes.values()):
        bpy.data.objects.remove(o, do_unlink=True)
    erreurs = [f"coques dans la scène : {coques}"] if coques else []
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = a.echantillons
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.resolution_x, sc.render.resolution_y = RESOLUTION
    dossier = Path(a.dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    k = facteur_encart(cams)
    print(f"[encart] facteur ×{k}")
    faits, pages, refus, noms = [], {}, [], {}
    for P, vue, cle in planches:
        nom = nom_planche(vue, P["pose_nom"], "pied")
        noms[cle] = nom
        camd = cams[f"pied_{cle}"]
        sc.camera = bpy.data.objects[camd["objet"]]
        visibilite(cle)
        masque0, marge = po.masque_et_marge(sc, dossier)
        camd["cadre"]["marge_figure_px"] = marge
        cal, masque, encart, tout_place = annoter(sc, sc.camera, camd, P, vue, cle, objs_par[cle], k, dossier, masque0)
        page = cal.mise_en_page()
        page["enveloppe"] = {"garde_px": GARDE_PX, "boites_sur_figure": mp.boites_sur_figure(page, masque.occupe,
                                                                                             GARDE_PX)}
        page["encarts"] = [encart]
        pages[nom] = page
        err = mp.controler(page) + cg.controler_camera(nom, camd)
        if not tout_place:
            err.append("étiquette du pied non placée")
        print(f"[mise en page] {nom} : marge figure {marge} ; encart {encart['orteils_px_web']} px ; {len(err)} erreur(s)")
        for e in err:
            print(f"[mise en page]     - {e}")
        if err:
            refus.append(nom)
        elif not a.sans_rendu:
            rx.rendre(sc, dossier, nom, faits, vue)
        cal.vider()
        coll = bpy.data.collections.get(f"PL_{cle}_0_encart")
        if coll:
            for o in list(coll.objects):
                bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.collections.remove(coll)
    ensemble = ("planche-ensemble-pied.png", [noms[f"{P['cle']}_profil"] for P in P_])
    if not refus and not a.sans_rendu:
        po.assembler(dossier, ensemble[1], ensemble[0], faits)
    jeton = datetime.datetime.now().isoformat(timespec="seconds")
    valeurs = {P["cle"]: {"hauteur_cm": P["hauteur_cm"], "fichier_pose": P["pose_nom"],
                          "translation_cm": P["translation_cm"],
                          "inclinaison_deg": P["mesure"].get("inclinaison_deg", 0.0),
                          "course": P["mesure"].get("course"),
                          "sol_pied_gauche": P["mesure"]["sol"]["pieds"]["L"],
                          "source": f"{ARTEFACT_SCENE} : " + ("repos/sol" if P["hauteur_cm"] == 0 else
                                                               f"poses/talon_{P['hauteur_cm']:g}cm")} for P in P_}
    rapport = {"ticket": "FR3DV2-4", "etape": "passe du pied — passe 11 : repos à plat, talon 4 et 5 cm",
               "blender": bpy.app.version_string, "script": SCRIPT, "jeton": jeton,
               "ossature": {**decl, "configuration": CONFIG, "elements": len(els)},
               "valeurs_lues": valeurs, "facteur_encart": k, "regle_cadre": cg.REGLE, "cameras": cams,
               "coques_dans_la_scene": coques, "ensemble": {"fichier": ensemble[0], "composantes": ensemble[1]},
               "planches": noms, "erreurs": erreurs}
    Path(a.mesures).write_text(json.dumps(rapport, indent=2, ensure_ascii=False, default=float) + "\n", encoding="utf-8")
    (dossier / "mise_en_page.json").write_text(json.dumps({"script": SCRIPT, "jeton": jeton, "facteur_encart": k,
                                                           "planches": pages}, indent=1, ensure_ascii=False),
                                               encoding="utf-8")
    if refus or erreurs:
        raise SystemExit(f"planches refusées : {refus} ; erreurs : {erreurs}")
    if not a.sans_rendu:
        (dossier / "rendu.json").write_text(json.dumps({"script": SCRIPT, "echantillons": a.echantillons, "jeton": jeton,
                                                        "planches": faits}, indent=2, ensure_ascii=False),
                                            encoding="utf-8")


if __name__ == "__main__":
    main()

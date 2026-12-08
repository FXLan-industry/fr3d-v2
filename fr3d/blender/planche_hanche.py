"""Planches FR3DV2-4 étape 5, PR A — le déplacement du centre de hanche, avant / après (Cycles CPU).

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/planche_hanche.py -- \
        --refs C:/Sessions/_refs/fr3dv2-dummy13 --bundle <dossier>/human_base_meshes_bundle.blend \
        --dossier content/rendus/FR3DV2-4-passe-5 --echantillons 128

Deux planches (docs/PUBLIER.md §3), 2 880 × 1 640 px : `face-repos-hanche.png` et `profil-repos-hanche.png`. Deux
corps entiers au repos, côte à côte, silhouette 1,60 m en calque à 40 % sur chacun : à gauche l'ossature des étapes
2 à 4 (main e902859, `d13.ETAPE_4`), à droite l'ossature de la PR A (`d13.REGLAGES` : bassin et centres de hanche
avancés au y retenu). Même scène que l'étape 4 (fr3d/blender/scene_colonne_cou.elements : colonne A1, cou A4,
épaule, coude, poignet ; taille, abdomen et cou de Dummy 13 retirés) ; aucune coque, aucun gros plan.

Mise en page de docs/PUBLIER.md §3bis, comme l'étape 4 : la zone de la hanche est entourée d'un cercle VIDE ; la
valeur est dans sa propre étiquette dans la marge grise, reliée au cercle par un trait fin ; le centre de hanche
mesuré sur la silhouette est un point dans le cercle. Placement fr3d/render/etiquettes.placer_autour avec le masque
de la figure (silhouette comprise) et la garde de GARDE_PX = 12 px ; la mise en page relevée est écrite dans
`mise_en_page.json` et contrôlée (fr3d/render/mise_en_page.controler) avant le rendu : une planche non conforme
n'est pas rendue. Tous les chiffres sont calculés ici, par les mêmes fonctions que le build
(fr3d.checks.hanche_profondeur, fr3d.exploration.pivot_photos).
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
from fr3d.articulations import a1_lombaire as A1  # noqa: E402
from fr3d.blender import exploration_dummy13 as ex  # noqa: E402
from fr3d.blender import rendu_epaule_poignet as rep  # noqa: E402
from fr3d.blender import rendu_exploration as rx  # noqa: E402
from fr3d.blender import rendu_longueurs as rl  # noqa: E402
from fr3d.blender import scene_colonne_cou as scc  # noqa: E402
from fr3d.blender import scene_epaule_poignet as sep  # noqa: E402
from fr3d.checks import hanche_profondeur as hp  # noqa: E402
from fr3d.exploration import dummy13 as d13  # noqa: E402
from fr3d.exploration import pivot_photos as pp  # noqa: E402
from fr3d.render import etiquettes as et  # noqa: E402
from fr3d.render import mise_en_page as mp  # noqa: E402
from fr3d.render.planches import VUES, nom_planche  # noqa: E402

fr = rx.fr
SUJET = "hanche"
H_TITRE = 30
H_ETIQ = 26
R_CERCLE = 70
GARDE_PX = 12.0
MARGE_CADRAGE = 1.10
ECART = 90.0
CORPS = (("avant", d13.ETAPE_4, "avant : étapes 2 à 4 (main e902859)"),
         ("apres", d13.REGLAGES, "après : PR A (hanche avancée)"))


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--refs", required=True)
    p.add_argument("--bundle", required=True)
    p.add_argument("--dossier", required=True)
    p.add_argument("--echantillons", type=int, default=16)
    p.add_argument("--sans-rendu", action="store_true")
    return p.parse_args(argv)


def chiffres() -> dict:
    """Les chiffres des étiquettes et de la légende, par les fonctions du build."""
    lire = lambda p: json.loads((RACINE / p).read_text(encoding="utf-8"))  # noqa: E731
    dec = pp.decider(pp.trois_constructions(lire(pp.ARTEFACT_SILHOUETTE)), lire(pp.ARTEFACT)["y_independant_cm"],
                     d13.y_ossature_cm_160())
    c0, c1 = hp.chaine(d13.ETAPE_4), hp.chaine(d13.REGLAGES)
    return {"dec": dec, "avant": c0, "apres": c1,
            "seg_avant": hp.segment_hanche_thorax(A1.centre(), d13.ETAPE_4),
            "seg_apres": hp.segment_hanche_thorax(A1.centre(), d13.REGLAGES),
            "cuisse": d13.inclinaison_cuisse(), "lombaire": d13.inclinaison_lombaire(),
            "echelle": d13.TAILLE_REFERENCE_CM / d13.hauteur_figurine()}


def construire(a):
    sc = ex.scene_vide()
    s_obj, _, _ = ex.silhouette(sc, Path(a.bundle), 2)
    me_sil = s_obj.data
    gabarits, _ = ex.preparer_gabarits(Path(a.refs))
    coupes, _ = sep.preparer_coupes(gabarits)
    mat = ex.materiau(cv.MATERIAUX["sq"]["nom"], cv.MATERIAUX["sq"]["couleur"], cv.MATERIAUX["sq"]["rugosite"])
    # planche de la PR A (avant / après la hanche avancée) : les jambes de Dummy 13 de l'époque, pas C1 / C2 / C3
    # (passe 5, avant / après : planche historique, la main de Dummy 13 de l'époque — FR3DV2-4 étape 8, PR B)
    els = {k: scc.elements(coupes, gabarits, mat, main="dummy13", reglages=r, jambes=False) for k, r, _ in CORPS}
    ex.eclairage_et_sol(sc)
    mat_sil = ex.materiau_calque("REF_mat_silhouette", (0.55, 0.62, 0.70), 0.40)
    Mt = scc.matrices_tronc(None, None, {})
    s = A1.echelle()
    cams, annot = {}, {}
    for vue in ("face", "profil"):
        d = Vector(VUES[vue]).normalized()
        droite = d.cross(Vector((0, 0, 1))).normalized()
        pts, corps = [], []
        for i, (k, reg, titre) in enumerate(CORPS):
            dec = tuple(droite * ((i - 0.5) * ECART))
            coll = ex.collection(sc, f"PL_{SUJET}_{vue}_{i}")
            objs = scc.instancier(coll, els[k], Mt, dec, f"~{SUJET}_{vue}_{i}")
            pts += [q for o in objs.values() if o.get("fr3d_source_ossature") for q in ex.sommets_monde(o)]
            so = bpy.data.objects.new(f"REF_silhouette~{vue}_{i}", me_sil)
            so.data.materials.clear()
            so.data.materials.append(mat_sil)
            so.matrix_world = Matrix.Translation(Vector(dec))
            coll.objects.link(so)
            D = np.array(dec)
            f = d13.figurine(reglages=reg)
            hanche = np.array(f.reperes["hanche"]) * s
            if vue == "face" and i == 0:
                hanche[0] = -hanche[0]   # de face, la hanche du côté extérieur de la planche (droite du corps)
            corps.append({"cle": k, "titre": titre, "decalage": list(dec),
                          "hanche": list(hanche + D),
                          "hanche_silhouette": list(np.array((hanche[0], d13.PROFONDEUR_HANCHE_Y_CM_160, hanche[2])) + D)})
        cams[vue] = scc.camera_historique(sc, f"REF_camera_{SUJET}_{vue}", vue, pts)
        annot[vue] = corps
    bpy.data.objects.remove(s_obj, do_unlink=True)
    for o in list(gabarits.values()) + list(coupes.values()):
        bpy.data.objects.remove(o, do_unlink=True)
    return sc, cams, annot


def visibilite(vue):
    for c in bpy.data.collections:
        if c.name.startswith("PL_"):
            c.hide_render = not c.name.startswith(f"PL_{SUJET}_{vue}_")


def annoter(sc, cam, corps, vue, masque, C):
    cal = rx.Calque2D(sc, cam)
    dec = C["dec"]
    cercles, demandes = [], []
    for i, ann in enumerate(corps):
        cx = cal.px(ann["decalage"])[0]
        cal.cartouche(ann["titre"], cx, 40, H_TITRE, rx.NOIR, "CENTER")
        z = cal.px(ann["hanche"])
        zs = cal.px(ann["hanche_silhouette"])
        # le plus grand cercle admis : la zone de hanche déborde la cuisse, le trait part hors du corps
        r = mp.FACTEUR_RAYON_MAX * R_CERCLE - 2
        assert math.dist(z, zs) + 10 < r
        cercles.append((z, r))
        rx.poser_points(cal, [z])
        c = C[ann["cle"]]
        if ann["cle"] == "avant":
            texte = f"centre de hanche y {fr(c['hanche'][1], 2)} cm\n{fr(-dec['correction_cm'], 2)} cm derrière la mesure"
        else:
            texte = (f"centre de hanche y {fr(c['hanche'][1], 2)} cm\n"
                     f"avancé de {fr(-dec['correction_cm'], 2)} cm (± {fr(dec['incertitude_cm'], 2)})")
        if vue == "face":
            texte = f"hanche à {fr(c['hanche'][2], 2)} cm du sol\n" + texte.split("\n")[0]
        demandes.append({"cle": f"{i}v", "texte": texte, "largeur": cal.largeur_texte(texte, H_ETIQ), "lignes": 2,
                         "cible": z, "rayon": r, "valeur": True, "cote": None})
    for c, r in cercles:
        cal.anneau(c, r - 3, r + 2, rx.ROUGE, 3, role="zone")
    legende(cal, vue, C)
    cal.rayon_ref = R_CERCLE
    rep.relever_corps(cal, SUJET, vue, len(corps))
    places = et.placer_autour(demandes, cal.w, cal.h, H_ETIQ, cercles=cercles, obstacles=list(cal.plaques),
                              masque=masque, marge_figure=GARDE_PX + 2, polygones=[q["points"] for q in cal.polygones])
    par_cle = {d["cle"]: d for d in demandes}
    for e in places:
        dm = par_cle[e.cle]
        bord, bout = e.trait
        if dm["valeur"]:
            cal.trait(bord, bout, 3, rx.ROUGE, 2)
            cal.relever_trait(e.texte, bord, bout, dm["cible"], dm["rayon"])
        else:
            rl.fleche(cal, bord, e.point)
            cal.relever_trait(e.texte, bord, e.point, e.point, 0.0)
        cal.plaque(e.boite)
        cal.texte(e.texte, e.boite[0] + 8, (e.boite[1] + e.boite[3]) / 2, H_ETIQ,
                  rx.ROUGE if dm["valeur"] else rx.NOIR, 2)
    return cal


def legende(cal, vue, C):
    dec, s = C["dec"], C["echelle"]
    lignes = [
        f"Vue {'de face' if vue == 'face' else 'de profil (côté gauche)'} ; ossature nue de Dummy 13 + colonne A1 + cou A4 "
        "+ épaule, coude, poignet ; silhouette 1,60 m en calque à 40 % ; aucune coque.",
        f"Centre de hanche : MEILLEURE ESTIMATION y = {fr(dec['y_retenu_cm'], 2)} cm, incertitude ± "
        f"{fr(dec['incertitude_cm'], 2)} cm (trois constructions −11,19 / −9,70 / −8,01 cm ; planches de marche "
        "écartées, contour non libre) ; correction > incertitude : la hanche avance.",
        f"Segment hanche → base du thorax : {fr(C['seg_avant'], 2)} → {fr(C['seg_apres'], 2)} cm ; hauteur "
        f"{fr(C['avant']['hauteur'], 2)} → {fr(C['apres']['hauteur'], 2)} cm ; genou et cheville ne bougent pas "
        "(PR B).",
        f"Ce qui absorbe : la cuisse s'incline de {fr(C['cuisse']['angle_deg'], 2)}° et s'allonge de "
        f"{fr(C['cuisse']['allongement'] * s, 3)} cm ; le bassin de Dummy 13 avance avec la hanche.",
    ]
    y = cal.h - 30
    for ligne in reversed(lignes):
        cal.cartouche(ligne, 24, y, 22)
        y -= 38
    cal.anneau((36, y - 6), 11, 15, rx.ROUGE, 3)
    cal.cartouche("zone de la hanche ; le point est le centre de hanche de l'ossature ; valeur dans l'étiquette reliée",
                  62, y - 6, 22)


def main():
    a = arguments()
    C = chiffres()
    sc, cams, annot = construire(a)
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = a.echantillons
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    dossier = Path(a.dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    faits, pages, refus = [], {}, []
    for vue in ("face", "profil"):
        cam = cams[vue]
        sc.render.resolution_x, sc.render.resolution_y = cam["resolution"]
        sc.camera = bpy.data.objects[cam["objet"]]
        sc.camera.data.ortho_scale = cam["ortho_scale_cm"] * MARGE_CADRAGE
        visibilite(vue)
        masque = rep.masque_figure(sc, dossier)
        cal = annoter(sc, sc.camera, annot[vue], vue, masque, C)
        nom = nom_planche(vue, "repos", SUJET)
        page = cal.mise_en_page()
        page["enveloppe"] = {"garde_px": GARDE_PX,
                             "boites_sur_figure": mp.boites_sur_figure(page, masque.occupe, GARDE_PX)}
        pages[nom] = page
        erreurs = mp.controler(page)
        print(f"[mise en page] {nom} : {len(erreurs)} erreur(s)")
        for e in erreurs:
            print(f"[mise en page]     - {e}")
        if erreurs:
            refus.append(nom)
        elif not a.sans_rendu:
            rx.rendre(sc, dossier, nom, faits, vue)
        cal.vider()
    jeton = datetime.datetime.now().isoformat(timespec="seconds")
    (dossier / "mise_en_page.json").write_text(json.dumps({"script": "fr3d/blender/planche_hanche.py",
                                                           "jeton": jeton, "planches": pages},
                                                          indent=1, ensure_ascii=False), encoding="utf-8")
    if refus:
        raise SystemExit(f"mise en page refusée : {refus}")
    if a.sans_rendu:
        return
    (dossier / "rendu.json").write_text(json.dumps({"echantillons": a.echantillons, "jeton": jeton, "planches": faits},
                                                   indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()

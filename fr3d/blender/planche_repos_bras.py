"""Planche FR3DV2-4 étape 8, passe 9 — le bras au repos, avant / après la main B5 (Cycles CPU).

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/planche_repos_bras.py -- \
        --refs C:/Sessions/_refs/fr3dv2-dummy13 --bundle <dossier>/human_base_meshes_bundle.blend \
        --dossier content/rendus/FR3DV2-4-passe-9 --mesures fr3d/articulations/mesures_repos_bras.json \
        --echantillons 128

Les planches de la passe 9 montrent les bras en fin de course ; celle-ci montre le REPOS, pour juger sur image si
l'écartement du bras laisse assez d'espace entre le bras et le corps. Deux planches (docs/PUBLIER.md § 3), 2 880 × 1 640
px : `face-repos-bras.png` et `trois-quarts-repos-bras.png`. Sur chacune, deux squelettes entiers au repos, côte à
côte, jambes droites, aucune coque, aucun gros plan :

- avant : la main de Dummy 13 en bloc, côté droit en copie (configuration « avant » de
  fr3d.checks.ossature.CONFIGURATIONS), les deux bras écartés de l'abduction d'épaule que cette main imposait ;
- après : la main B5, côté droit en miroir (configuration « apres », celle des scènes publiées), bras écartés de
  l'abduction que B5 laisse.

Les deux angles ne sont PAS choisis ici : ils sont lus dans fr3d/articulations/mesures_c1_c3.json (scene_jambes,
section `avant_apres`, `butees/C1_hanche/<côté>/abduction/bras/abduction_epaule_posee_deg` : l'abduction d'épaule qui
libère la main de la cuisse à la butée d'abduction de hanche, posée 0,5° au-delà du contact). Aucune mesure, aucun
paramètre d'articulation n'est changé.

Ce que le script mesure (et seulement pour la planche ; artefact `--mesures`) : dans chaque corps, de chaque côté,
l'espace bras–corps au repos = la distance minimale entre ce que l'épaule porte (bras de Dummy 13, coude, avant-bras,
poignet, main ; les pièces de B2 exclues : leur jeu au thorax est l'articulation, mesuré par B2) et le corps qui ne
bouge pas avec le bras (tronc, bassin, cuisses ; clavicule, cou et tête exclus), paire nommée, deux points témoins (monde). Le cercle vide entoure le milieu des
deux témoins du côté gauche (côté de référence, docs/FR3DV2-4-etape8-pr-b.md) ; la valeur est dans l'étiquette, dans la
marge grise. Contrôles avant rendu (une planche non conforme n'est pas rendue) : fr3d/render/mise_en_page.controler
(cercle vide, rayon <= 1,6 × R_CERCLE, trait court qui ne traverse ni tronc, ni bassin, ni cuisse, garde de 12 px), et
fr3d/render/mise_en_page.controler_temoins (les deux témoins projetés sont dans le cercle : le cercle entoure bien
l'espace dont l'étiquette donne la valeur).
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
from mathutils import Vector  # noqa: E402

from fr3d import conventions as cv  # noqa: E402
from fr3d.articulations import b2_epaule as B2  # noqa: E402
from fr3d.articulations import b3_coude as B3  # noqa: E402
from fr3d.blender import exploration_dummy13 as ex  # noqa: E402
from fr3d.blender import jambes as jb  # noqa: E402
from fr3d.blender import rendu_epaule_poignet as rep  # noqa: E402
from fr3d.blender import rendu_exploration as rx  # noqa: E402
from fr3d.blender import scene_colonne_cou as scc  # noqa: E402
from fr3d.blender import scene_epaule_poignet as sep  # noqa: E402
from fr3d.checks import ossature as co  # noqa: E402
from fr3d.exploration import dummy13 as d13  # noqa: E402
from fr3d.render import etiquettes as et  # noqa: E402
from fr3d.render import mise_en_page as mp  # noqa: E402
from fr3d.render.planches import VUES, nom_planche  # noqa: E402

fr = rx.fr
SCRIPT = "fr3d/blender/planche_repos_bras.py"
SUJET = "bras"
VUES_PLANCHE = ("face", "trois-quarts")
H_TITRE = 30
H_ETIQ = 26
R_CERCLE = 70
GARDE_PX = 12.0
MARGE_CADRAGE = 1.10
ECART = 105.0
COTES = ("L", "R")
SOURCE = "fr3d/articulations/mesures_c1_c3.json"
CLE_ANGLE = "butees/C1_hanche/{c}/abduction/bras/abduction_epaule_posee_deg"
# (clé, configuration de fr3d.checks.ossature.CONFIGURATIONS, titre)
CORPS = (("avant", "avant : main de Dummy 13"), ("apres", "après : main B5"))
SEGMENTS = {"bras": ("humerus",), "avant-bras": ("avant_bras", "radius", "carpe"), "main": ("main",)}
EXCLUS_CORPS = ("epaule", "clavicule", "tete", "cou")
# les pièces de l'épaule B2 portées par l'humérus (cuvette) : leur distance au thorax est celle de l'articulation,
# mesurée par B2 (mesures_b2_b4.json, repos membre / torse) — pas l'espace entre le bras et le corps
EXCLUS_BRAS = ("FR2_sq_epaule_",)


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--refs", required=True)
    p.add_argument("--bundle", required=True)
    p.add_argument("--dossier", required=True)
    p.add_argument("--mesures", required=True)
    p.add_argument("--echantillons", type=int, default=16)
    p.add_argument("--sans-rendu", action="store_true")
    return p.parse_args(argv)


def angles() -> dict:
    """{clé de corps: {côté: abduction d'épaule posée}} lus dans l'artefact de scene_jambes (section avant_apres)."""
    art = json.loads((RACINE / SOURCE).read_text(encoding="utf-8"))
    dd = art["avant_apres"]["deltas"]
    out = {k: {} for k, _ in CORPS}
    for c in COTES:
        d = dd[CLE_ANGLE.format(c=c)]
        out["avant"][c], out["apres"][c] = float(d["avant"]), float(d["apres"])
    return out


def configuration(cle) -> tuple[str, str]:
    for nom, main, droite in co.CONFIGURATIONS:
        if nom == cle:
            return main, droite
    raise KeyError(cle)


def bras_ecartes(ang: dict) -> dict:
    return {c: {"epaule": ("abduction", ang[c])} for c in COTES}


def v3(v):
    return [round(float(x), 4) for x in v]


def angle_bras(c, abduction) -> dict:
    """Ce que l'œil voit de l'écartement : le bras (centre d'épaule B2 -> centre de coude B3, posé) par rapport à la
    verticale, dans le plan frontal (x, z). L'abduction de la planche se compte depuis le bras de repos de l'ossature,
    qui n'est pas vertical : les deux angles sont écrits."""
    def frontal(a):
        e = np.array(B2.centre(c), float)
        k = (sep.matrices(c, {"epaule": ("abduction", a)} if a else {})["humerus"] @ np.array([*B3.centre(c), 1.0]))[:3]
        v = k - e
        return round(math.degrees(math.atan2(abs(v[0]), -v[2])), 2)
    return {"repos_ossature_deg": frontal(0.0), "pose_deg": frontal(abduction)}


def mesurer(els, ang) -> dict:
    """Espace bras–corps au repos, bras écartés de `ang`, de chaque côté : minimum, paire, témoins, et par segment."""
    pose = scc.Pose(els, scc.matrices_tronc(None, None, {}), bras_ecartes(ang))
    out = {}
    for c in COTES:
        mobile = pose.ou(lambda e: e.cote == c and e.bras != "fixe" and not e.nom.startswith(EXCLUS_BRAS))
        corps = pose.ou(lambda e: e.bras == "fixe" and e.groupe not in EXCLUS_CORPS)
        d = sep.distance_temoins(mobile, corps)
        par = {}
        for seg, niveaux in SEGMENTS.items():
            m = [s for s in mobile if s.el.bras in niveaux]
            cm, paire = sep.distance(m, corps) if m else (None, None)
            par[seg] = {"cm": None if cm is None else round(cm, 4), "paire": paire}
        out[c] = {"abduction_epaule_deg": ang[c], "bras_verticale_frontal_deg": angle_bras(c, ang[c]),
                  "cm": d["cm"], "paire": d["paire"],
                  "temoins": [v3(d["a"][1]), v3(d["b"][1])] if d["a"] and d["a"][1] is not None else None,
                  "par_segment": par}
        print(f"[repos bras] {c} {ang[c]}° : {json.dumps(out[c], ensure_ascii=False)}")
    out["contacts_inattendus"] = pose.contacts_inattendus()
    return out


def construire(a, ang):
    sc = ex.scene_vide()
    gabarits, _ = ex.preparer_gabarits(Path(a.refs))
    coupes, _ = sep.preparer_coupes(gabarits)
    coupes_j, _ = jb.preparer_coupes(gabarits)
    coupes.update(coupes_j)
    mat = ex.materiau(cv.MATERIAUX["sq"]["nom"], cv.MATERIAUX["sq"]["couleur"], cv.MATERIAUX["sq"]["rugosite"])
    els, mesures, ossatures = {}, {}, {}
    for k, _ in CORPS:
        main, droite = configuration(k)
        els[k] = scc.elements(coupes, gabarits, mat, main=main, droite=droite)
        ossatures[k] = {"configuration": k, "main": main, "droite": droite, "elements": len(els[k])}
        mesures[k] = mesurer(els[k], ang[k])
    ex.eclairage_et_sol(sc)
    Mt = scc.matrices_tronc(None, None, {})
    cams, annot = {}, {}
    for vue in VUES_PLANCHE:
        d = Vector(VUES[vue]).normalized()
        droite = d.cross(Vector((0, 0, 1))).normalized()
        pts, corps = [], []
        for i, (k, titre) in enumerate(CORPS):
            dec = tuple(droite * ((i - 0.5) * ECART))
            coll = ex.collection(sc, f"PL_{SUJET}_{vue}_{i}")
            objs = scc.instancier(coll, els[k], Mt, dec, f"~{SUJET}_{vue}_{i}", bras_ecartes(ang[k]))
            pts += [q for o in objs.values() for q in ex.sommets_monde(o)]
            D = np.array(dec)
            corps.append({"cle": k, "titre": titre, "decalage": list(dec),
                          "temoins": {c: [list(np.array(t) + D) for t in mesures[k][c]["temoins"]] for c in COTES}})
        cams[vue] = scc.camera_historique(sc, f"REF_camera_{SUJET}_{vue}", vue, pts)
        annot[vue] = corps
    coques = sorted(o.name for o in bpy.data.objects if "fr3d_source" in o.keys()
                    and d13.classer(o["fr3d_source"]) == d13.COQUE)
    for o in list(gabarits.values()) + list(coupes.values()):
        bpy.data.objects.remove(o, do_unlink=True)
    return sc, cams, annot, mesures, ossatures, coques


def visibilite(vue):
    for c in bpy.data.collections:
        if c.name.startswith("PL_"):
            c.hide_render = not c.name.startswith(f"PL_{SUJET}_{vue}_")


def texte_etiquette(m) -> str:
    return (f"G : bras à {fr(m['bras_verticale_frontal_deg']['pose_deg'], 1)}° de la verticale\n"
            f"espace bras–corps {fr(m['cm'], 2)} cm ({nom_court(m['paire'])})")


NOMS = (("D13_thigh", "cuisse"), ("D13_hips", "bassin"), ("D13_chest", "thorax"), ("D13_hand", "main D13"),
        ("FR2_sq_main", "main B5"), ("D13_forearm", "avant-bras"), ("D13_upper_arm", "bras"),
        ("FR2_sq_hanche", "hanche C1"), ("FR2_sq_poignet", "poignet B4"), ("FR2_sq_coude", "coude B3"),
        ("FR2_sq_epaule", "épaule B2"), ("FR2_sq_lombaire", "colonne A1"))


def nom_court(paire: str) -> str:
    def un(n):
        for p, t in NOMS:
            if n.startswith(p):
                return t
        return n
    return " / ".join(un(n) for n in paire.split(" / "))


def annoter(sc, cam, corps, vue, masque, M):
    cal = rx.Calque2D(sc, cam)
    cercles, demandes, temoins = [], [], []
    for i, ann in enumerate(corps):
        cx = cal.px(ann["decalage"])[0]
        m = M[ann["cle"]]["L"]
        cal.cartouche(f"{ann['titre']}, abduction {fr(m['abduction_epaule_deg'], 1)}°", cx, 40, H_TITRE,
                      rx.NOIR, "CENTER")
        ta, tb = (cal.px(t) for t in ann["temoins"]["L"])
        z = ((ta[0] + tb[0]) / 2, (ta[1] + tb[1]) / 2)
        r = R_CERCLE
        cercles.append((z, r))
        temoins.append({"corps": ann["cle"], "cote": "L", "cercle": len(cercles) - 1,
                        "points": [[round(p[0], 1), round(p[1], 1)] for p in (ta, tb)]})
        texte = texte_etiquette(m)
        demandes.append({"cle": f"{i}v", "texte": texte, "largeur": cal.largeur_texte(texte, H_ETIQ), "lignes": 2,
                         "cible": z, "rayon": r, "cote": None})
    for c, r in cercles:
        cal.anneau(c, r - 3, r + 2, rx.ROUGE, 3, role="espace bras-corps")
    legende(cal, vue, M)
    cal.rayon_ref = R_CERCLE
    rep.relever_corps(cal, SUJET, vue, len(corps))
    places = et.placer_autour(demandes, cal.w, cal.h, H_ETIQ, cercles=cercles, obstacles=list(cal.plaques),
                              masque=masque, marge_figure=GARDE_PX + 2, polygones=[q["points"] for q in cal.polygones])
    par_cle = {d["cle"]: d for d in demandes}
    for e in places:
        dm = par_cle[e.cle]
        bord, bout = e.trait
        cal.trait(bord, bout, 3, rx.ROUGE, 2)
        cal.relever_trait(e.texte, bord, bout, dm["cible"], dm["rayon"])
        cal.plaque(e.boite)
        cal.texte(e.texte, e.boite[0] + 8, (e.boite[1] + e.boite[3]) / 2, H_ETIQ, rx.ROUGE, 2)
    return cal, temoins


def legende(cal, vue, M):
    av, ap = M["avant"]["L"], M["apres"]["L"]
    lignes = [
        f"Vue {'de face' if vue == 'face' else 'de trois-quarts avant gauche'} ; squelettes entiers au repos, jambes "
        "droites ; ossature nue de Dummy 13 + A1, A4, B2, B3, B4, C1 à C3 ; aucune coque, aucune silhouette.",
        f"Écartement : abduction d'épaule lue dans mesures_c1_c3.json (avant / après), {fr(av['abduction_epaule_deg'], 1)}° "
        f"(main de Dummy 13), {fr(ap['abduction_epaule_deg'], 1)}° (B5) ; bras de repos vertical "
        f"({fr(ap['bras_verticale_frontal_deg']['repos_ossature_deg'], 1)}°, épaule -> coude) ; l'avant-bras s'écarte en "
        "plus de l'angle de port de B3.",
        "Espace bras–corps : distance minimale entre le membre sous l'épaule (bras, coude, avant-bras, poignet, main ; "
        "pièces de B2 exclues) et le tronc, le bassin, les cuisses, sur l'ossature posée (mesures_repos_bras.json) ; "
        "côté gauche.",
        "Par segment, avant → après (cm, côté gauche) : " + " ; ".join(
            f"{seg} {fr(av['par_segment'][seg]['cm'], 2)} → {fr(ap['par_segment'][seg]['cm'], 2)} "
            f"({nom_court(ap['par_segment'][seg]['paire']).split(' / ')[1]})" for seg in SEGMENTS) + ".",
    ]
    y = cal.h - 30
    for ligne in reversed(lignes):
        cal.cartouche(ligne, 24, y, 22)
        y -= 38
    cal.anneau((36, y - 6), 11, 15, rx.ROUGE, 3)
    cal.cartouche("espace bras–corps du côté gauche ; valeur dans l'étiquette reliée", 62, y - 6, 22)


def main():
    a = arguments()
    ang = angles()
    sc, cams_scene, annot, mesures, ossatures, coques = construire(a, ang)
    erreurs = [f"coques dans la scène : {coques}"] if coques else []
    for k, _ in CORPS:
        erreurs += [f"{k} : contact {x}" for x in mesures[k]["contacts_inattendus"]]
        for c in COTES:
            if mesures[k][c]["cm"] is None or mesures[k][c]["cm"] <= 0:
                erreurs.append(f"{k} {c} : bras contre le corps au repos ({mesures[k][c]['paire']})")
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = a.echantillons
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    dossier = Path(a.dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    faits, pages, refus, cams = [], {}, [], {}
    for vue in VUES_PLANCHE:
        cam = cams_scene[vue]
        sc.render.resolution_x, sc.render.resolution_y = cam["resolution"]
        sc.camera = bpy.data.objects[cam["objet"]]
        sc.camera.data.ortho_scale = cam["ortho_scale_cm"] * MARGE_CADRAGE
        cams[f"{SUJET}_{vue}"] = {**cam, "ortho_scale_cm": round(sc.camera.data.ortho_scale, 3),
                                  **ex.releve_camera(sc.camera, vue)}
        visibilite(vue)
        masque = rep.masque_figure(sc, dossier)
        cal, temoins = annoter(sc, sc.camera, annot[vue], vue, masque, mesures)
        nom = nom_planche(vue, "repos", SUJET)
        page = cal.mise_en_page()
        page["enveloppe"] = {"garde_px": GARDE_PX,
                             "boites_sur_figure": mp.boites_sur_figure(page, masque.occupe, GARDE_PX)}
        page["temoins"] = temoins
        pages[nom] = page
        err = mp.controler(page) + mp.controler_temoins(page)
        print(f"[mise en page] {nom} : {len(err)} erreur(s)")
        for e in err:
            print(f"[mise en page]     - {e}")
        if err:
            refus.append(nom)
        elif not a.sans_rendu:
            rx.rendre(sc, dossier, nom, faits, vue)
        cal.vider()
    jeton = datetime.datetime.now().isoformat(timespec="seconds")
    rapport = {
        "ticket": "FR3DV2-4", "etape": "8, passe 9 — planche de repos du bras, avant / après",
        "blender": bpy.app.version_string, "script": SCRIPT, "jeton": jeton,
        "source_angles": {"artefact": SOURCE, "cle": CLE_ANGLE, "section": "avant_apres/deltas"},
        "ossatures": ossatures, "coques_dans_la_scene": coques,
        "definition": "distance minimale entre les pièces portées par l'épaule (bras de Dummy 13, coude, avant-bras, "
                      "poignet, main ; pièces de B2 exclues : leur jeu au thorax est celui de l'articulation, mesuré par "
                      "B2) et le corps fixe (tronc, bassin, cuisses ; pièces fixes de l'épaule, clavicule, cou et tête "
                      "exclus), "
                      "squelette au repos, jambes droites, deux bras écartés de l'angle lu",
        "mesures": {k: {c: mesures[k][c] for c in COTES} | {"contacts_inattendus": mesures[k]["contacts_inattendus"]}
                    for k, _ in CORPS},
        "cameras": cams, "erreurs": erreurs,
    }
    Path(a.mesures).write_text(json.dumps(rapport, indent=2, ensure_ascii=False, default=float) + "\n",
                               encoding="utf-8")
    (dossier / "mise_en_page-repos-bras.json").write_text(
        json.dumps({"script": SCRIPT, "jeton": jeton, "planches": pages}, indent=1, ensure_ascii=False),
        encoding="utf-8")
    if refus or erreurs:
        raise SystemExit(f"mise en page refusée : {refus} ; erreurs : {erreurs}")
    if a.sans_rendu:
        return
    (dossier / "rendu-repos-bras.json").write_text(
        json.dumps({"script": SCRIPT, "echantillons": a.echantillons, "jeton": jeton, "planches": faits},
                   indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()

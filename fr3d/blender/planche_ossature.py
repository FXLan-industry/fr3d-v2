"""Passe 10 (FR3DV2-4 étape 8, PR C) — l'ossature entière au repos, sa planche d'ensemble, et le coude (Cycles CPU).

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/planche_ossature.py -- \
        --refs C:/Sessions/_refs/fr3dv2-dummy13 --dossier content/rendus/FR3DV2-4-passe-10 \
        --mesures fr3d/articulations/planches_passe10.json --echantillons 128

Nouvelle passe : aucune planche des passes 1 à 9 n'est re-rendue. L'ossature est celle des scènes vivantes publiées
(`scc.elements(main="b5", droite="miroir")` : configuration « apres » de fr3d.checks.ossature.CONFIGURATIONS) : A1, A4,
B2 à B5, C1 à C4 sur l'ossature de Dummy 13 déshabillée ; aucune coque, aucune silhouette.

Planches (docs/PUBLIER.md § 3) :
- `face-repos-ossature.png`, `trois-quarts-repos-ossature.png`, `profil-repos-ossature.png` : les vues individuelles ;
- `planche-ensemble-ossature.png` : les trois PNG ci-dessus, assemblés côte à côte tels quels (même rendu, même
  lumière) — elle les accompagne, elle ne les remplace pas ;
- `face-repos-coude.png` et `profil-max-coude.png` : le coude B3 avec l'ossature actuelle (les passes 1 et 2 venaient
  des scènes historiques gelées scene_coude / scene_longueurs, qui ne sont pas remontées ici). Les chiffres affichés
  sont LUS : angle de port dans fr3d/articulations/mesures_b5.json (b3_scene_pivot, scène pivot), butée de flexion et
  marge avant-bras / bras dans fr3d/articulations/degagements.json (B3_coude, côté gauche).

Cadre (fr3d.render.cadrage) : calculé sur l'ossature seule — sommets posés des pièces FR2_* et extrémités posées des os
FR2_os_* — jamais sur une pièce de Dummy 13 ; la marge de la figure rendue (toutes pièces) au bord de l'image est
mesurée sur le masque de rendu et écrite dans le bloc `cadre` de chaque caméra ; une planche sous la marge minimale
n'est pas rendue.
"""
from __future__ import annotations

import argparse
import datetime
import json
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402

from fr3d import conventions as cv  # noqa: E402
from fr3d.articulations import b3_coude as B3  # noqa: E402
from fr3d.blender import exploration_dummy13 as ex  # noqa: E402
from fr3d.blender import jambes as jb  # noqa: E402
from fr3d.blender import rendu_epaule_poignet as rep  # noqa: E402
from fr3d.blender import rendu_exploration as rx  # noqa: E402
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
SCRIPT = "fr3d/blender/planche_ossature.py"
RESOLUTION = (1440, 1640)          # un corps debout : portrait ; l'ensemble en met trois côte à côte
H_TITRE, H_ETIQ, R_CERCLE, GARDE_PX = 30, 26, 70, 12.0
CONFIG = "apres"                   # fr3d.checks.ossature.CONFIGURATIONS : main B5, côté droit en miroir (publié)
TABLE = "fr3d/articulations/degagements.json"
PIVOT = "fr3d/articulations/mesures_b5.json"
PAIRE_COUDE = "D13_forearm.L / D13_upper_arm.L"   # la marge intrinsèque du coude à sa butée (table, côté gauche)
VUE_TEXTE = {"face": "Vue de face", "trois-quarts": "Vue de trois-quarts avant gauche",
             "profil": "Vue de profil, côté gauche"}
# (sujet, vue, pose de planche, bras) ; bras = pose de scene_epaule_poignet.matrices par côté
PLANCHES = [("ossature", v, "repos", None) for v in ("face", "trois-quarts", "profil")]
ENSEMBLE = ("planche-ensemble-ossature.png", [nom_planche(v, "repos", "ossature") for v in ("face", "trois-quarts",
                                                                                            "profil")])
NIVEAU_OS = {"humerus": "humerus", "avant_bras": "avant_bras", "radius": "radius", "carpe": "carpe"}  # autres : main
FIXES = ("clavicule", "femur", "tibia", "talus", "pied", "orteils")


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--refs", required=True)
    p.add_argument("--dossier", required=True)
    p.add_argument("--mesures", required=True)
    p.add_argument("--echantillons", type=int, default=16)
    p.add_argument("--sans-rendu", action="store_true")
    return p.parse_args(argv)


def lire(p):
    return json.loads((RACINE / p).read_text(encoding="utf-8"))


def valeurs_coude() -> dict:
    """Ce que la planche du coude affiche, LU dans les artefacts (rien n'est mesuré ici)."""
    t = lire(TABLE)["table"]["B3_coude"]["L"]["flexion"]
    e = t[PAIRE_COUDE]
    piv = lire(PIVOT)["b3_scene_pivot"]["L"]["angle_port_deg"]
    return {"flexion_butee_deg": e["butee_deg"], "marge_cm": e["cm"], "paire": e["paire"], "classe": e["classe"],
            "provisoire": e["provisoire"], "angle_port_deg": piv,
            "sources": {"flexion": f"{TABLE} : B3_coude/L/flexion/{PAIRE_COUDE}",
                        "angle_port": f"{PIVOT} : b3_scene_pivot/L/angle_port_deg"}}


def points_os(bras: dict | None) -> dict:
    """Extrémités des os du squelette (fr3d/squelette.py), posées : os du bras par la chaîne de
    scene_epaule_poignet.matrices (main et doigts sur le niveau « main ») ; jambes, clavicules et tronc au repos (les
    planches de la passe 10 ne posent que le coude)."""
    Mb = {c: sep.matrices(c, (bras or {}).get(c, {})) for c in ("L", "R")}
    out = {}
    for o in os_du_squelette():
        nom, _, c = o.nom.removeprefix("FR2_os_").partition(".")
        if not c or nom in FIXES:
            M = np.eye(4)
        else:
            M = Mb[c][NIVEAU_OS.get(nom, "main")]
        out[o.nom] = [tuple(float(x) for x in (M @ np.array([*p, 1.0]))[:3]) for p in (o.tete, o.queue)]
    return out


def camera_ossature(sc, nom, vue, objs, bras) -> dict:
    """Caméra orthographique cadrée par fr3d.render.cadrage sur l'ossature seule (pièces FR2_*, os FR2_os_*)."""
    pts = {o["fr3d_instance"]: ex.sommets_monde(o) for o in objs.values()
           if not cg.provisoire(o["fr3d_instance"])}
    pts.update(points_os(bras))
    d = Vector(VUES[vue]).normalized()
    c = cg.cadre(pts, tuple(d), RESOLUTION)
    cam = bpy.data.cameras.new(nom)
    cam.type = "ORTHO"
    cam.ortho_scale = c["echelle_cm"]
    cam.clip_start, cam.clip_end = 1.0, 10000.0
    oc = bpy.data.objects.new(nom, cam)
    oc.location = Vector(c["centre"]) - d * 2000.0
    oc.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(oc)
    return {"objet": nom, "ortho_scale_cm": c["echelle_cm"], "resolution": list(RESOLUTION), "cadre": c,
            **ex.releve_camera(oc, vue)}


def masque_et_marge(sc, dossier):
    """Masque de la figure (rep.masque_figure) et marge de la figure rendue au bord de l'image (px maître)."""
    m = rep.masque_figure(sc, dossier)
    cases = [[m.occupe((i * m.echelle, j * m.echelle, (i + 1) * m.echelle - 1e-6, (j + 1) * m.echelle - 1e-6))
              for i in range(m.ni)] for j in range(m.nj)]
    return m, cg.marge_figure_px(cases, m.echelle)


def visibilite(cle):
    for c in bpy.data.collections:
        if c.name.startswith("PL_"):
            c.hide_render = c.name != f"PL_{cle}_0"


def legende(cal, lignes):
    y = cal.h - 30
    for ligne in reversed(lignes):
        cal.cartouche(ligne, 24, y, 21)
        y -= 34


def annoter(sc, cam, sujet, vue, pose, masque, V, cle):
    cal = rx.Calque2D(sc, cam)
    cercles, demandes = [], []
    if sujet == "ossature":
        titre = "Ossature actuelle au repos"
        lignes = [f"{VUE_TEXTE[vue]} ; squelette entier, jambes droites ; aucune coque, aucune silhouette.",
                  "Modules A1, A4, B2 à B5, C1 à C4 sur l'ossature de Dummy 13 (provisoire) ;",
                  "main B5 ; côté droit de Dummy 13 en miroir du gauche (configuration publiée)."]
    else:
        titre = "Coude B3, ossature actuelle"
        z = cal.px(Vector(B3.centre("L")))
        cercles.append((z, R_CERCLE))
        if pose == "repos":
            texte = f"G : angle de port {fr(V['angle_port_deg'], 1)}°\n(scène pivot, bras pendants)"
        else:
            texte = (f"G : flexion {fr(V['flexion_butee_deg'], 1)}° (butée)\navant-bras / bras "
                     f"{fr(V['marge_cm'], 2)} cm (provisoire)")
        demandes.append({"cle": "coude", "texte": texte, "largeur": cal.largeur_texte(texte, H_ETIQ), "lignes": 2,
                         "cible": z, "rayon": R_CERCLE, "cote": None})
        lignes = [f"{VUE_TEXTE[vue]} ; squelette entier ; aucune coque, aucune silhouette ; main B5, droite en miroir.",
                  ("Bras au repos ; angle de port lu dans mesures_b5.json (b3_scene_pivot)." if pose == "repos" else
                   "Coude gauche à sa butée de flexion, l'autre au repos ; valeurs lues dans degagements.json "
                   "(B3_coude)."),
                  "Marge avant-bras / bras entre pièces de Dummy 13 : provisoire (FR3DV2-16)." if pose != "repos" else
                  "Coude gauche cerclé (côté de référence)."]
    cal.cartouche(titre, cal.w / 2, 44, H_TITRE, rx.NOIR, "CENTER")
    legende(cal, lignes)
    for c, r in cercles:
        cal.anneau(c, r - 3, r + 2, rx.ROUGE, 3, role="articulation")
    cal.rayon_ref = R_CERCLE
    _relever_corps(cal, cle)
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
    return cal


def _relever_corps(cal, cle):
    """Tronc (avec le bassin) et cuisses, enveloppes convexes projetées (traits interdits) — rep.relever_corps, pour
    la collection PL_<cle>_0."""
    objs = [o for c in bpy.data.collections if c.name == f"PL_{cle}_0" for o in c.all_objects if o.type == "MESH"]
    for nom, pieces in rep.GROUPES_CORPS.items():
        sel = [o for o in objs if o.name.split("~")[0] in pieces]
        if not sel:
            raise SystemExit(f"PL_{cle}_0 : pièces {pieces} introuvables")
        cal.relever_polygone(f"{nom} (corps 0)", mp.enveloppe_convexe(cal.px_sommets(sel).tolist()))


def assembler(dossier: Path, composantes: list, nom: str, faits: list):
    """La planche d'ensemble : les PNG maîtres des vues individuelles, côte à côte, tels quels."""
    imgs = [bpy.data.images.load(str((dossier / c).resolve())) for c in composantes]
    w, h = imgs[0].size
    if any(tuple(i.size) != (w, h) for i in imgs):
        raise SystemExit("ensemble : composantes de tailles différentes")
    px = [np.array(i.pixels[:], dtype=np.float32).reshape(h, w, 4) for i in imgs]
    tout = np.concatenate(px, axis=1)
    out = bpy.data.images.new("ensemble", w * len(px), h, alpha=True)
    out.pixels.foreach_set(tout.ravel())
    png = dossier / nom
    out.filepath_raw = str(png.resolve())
    out.file_format = "PNG"
    out.save()
    for i in imgs:
        bpy.data.images.remove(i)
    bpy.data.images.remove(out)
    img = bpy.data.images.load(str(png.resolve()))
    W, H = img.size
    img.scale(rx.LARGEUR_WEB, round(rx.LARGEUR_WEB * H / W))
    jpg = png.with_name(png.stem + "-web.jpg")
    img.filepath_raw = str(jpg.resolve())
    img.file_format = "JPEG"
    img.save(quality=85)
    bpy.data.images.remove(img)
    faits.append({"fichier": nom, "largeur_px": W, "hauteur_px": H, "web": jpg.name, "web_largeur_px": rx.LARGEUR_WEB,
                  "vue": "ensemble", "composantes": composantes})
    print(f"[rendu] {png} ({W} x {H}) + {jpg.name} (ensemble de {composantes})")


def main():
    a = arguments()
    V = valeurs_coude()
    planches = PLANCHES + [("coude", "face", "repos", None),
                           ("coude", "profil", "max", {"L": {"coude": V["flexion_butee_deg"]}})]
    sc = ex.scene_vide()
    gabarits, _ = ex.preparer_gabarits(Path(a.refs))
    coupes, _ = sep.preparer_coupes(gabarits)
    coupes_j, _ = jb.preparer_coupes(gabarits)
    coupes.update(coupes_j)
    mat = ex.materiau(cv.MATERIAUX["sq"]["nom"], cv.MATERIAUX["sq"]["couleur"], cv.MATERIAUX["sq"]["rugosite"])
    main_, droite = next((m, d) for n, m, d in co.CONFIGURATIONS if n == CONFIG)
    els = scc.elements(coupes, gabarits, mat, main=main_, droite=droite)
    decl = co.declaration([e.nom for e in els], droite=droite)
    ex.eclairage_et_sol(sc)
    Mt = scc.matrices_tronc(None, None, {})
    cams, objs_par = {}, {}
    for sujet, vue, pose, bras in planches:
        cle = f"{sujet}_{vue}"
        coll = ex.collection(sc, f"PL_{cle}_0")
        objs = scc.instancier(coll, els, Mt, (0.0, 0.0, 0.0), f"~{cle}", bras)
        cams[cle] = camera_ossature(sc, f"REF_camera_{cle}", vue, objs, bras)
        objs_par[cle] = objs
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
    faits, pages, refus = [], {}, []
    for sujet, vue, pose, bras in planches:
        cle = f"{sujet}_{vue}"
        sc.camera = bpy.data.objects[cams[cle]["objet"]]
        visibilite(cle)
        masque, marge = masque_et_marge(sc, dossier)
        cams[cle]["cadre"]["marge_figure_px"] = marge
        cal = annoter(sc, sc.camera, sujet, vue, pose, masque, V, cle)
        nom = nom_planche(vue, pose, sujet)
        page = cal.mise_en_page()
        page["enveloppe"] = {"garde_px": GARDE_PX, "boites_sur_figure": mp.boites_sur_figure(page, masque.occupe,
                                                                                             GARDE_PX)}
        pages[nom] = page
        err = mp.controler(page) + cg.controler_camera(nom, cams[cle])
        print(f"[mise en page] {nom} : marge figure {marge} ; {len(err)} erreur(s)")
        for e in err:
            print(f"[mise en page]     - {e}")
        if err:
            refus.append(nom)
        elif not a.sans_rendu:
            rx.rendre(sc, dossier, nom, faits, vue)
        cal.vider()
    if not refus and not a.sans_rendu:
        assembler(dossier, ENSEMBLE[1], ENSEMBLE[0], faits)
    jeton = datetime.datetime.now().isoformat(timespec="seconds")
    rapport = {"ticket": "FR3DV2-4", "etape": "8, PR C — passe 10 : ossature entière, planche d'ensemble, coude",
               "blender": bpy.app.version_string, "script": SCRIPT, "jeton": jeton,
               "ossature": {**decl, "configuration": CONFIG, "elements": len(els)},
               "coude": V, "regle_cadre": cg.REGLE, "cameras": cams, "coques_dans_la_scene": coques,
               "ensemble": {"fichier": ENSEMBLE[0], "composantes": ENSEMBLE[1]}, "erreurs": erreurs}
    Path(a.mesures).write_text(json.dumps(rapport, indent=2, ensure_ascii=False, default=float) + "\n", encoding="utf-8")
    (dossier / "mise_en_page.json").write_text(json.dumps({"script": SCRIPT, "jeton": jeton, "planches": pages},
                                                          indent=1, ensure_ascii=False), encoding="utf-8")
    if refus or erreurs:
        raise SystemExit(f"planches refusées : {refus} ; erreurs : {erreurs}")
    if not a.sans_rendu:
        (dossier / "rendu.json").write_text(json.dumps({"script": SCRIPT, "echantillons": a.echantillons, "jeton": jeton,
                                                        "planches": faits}, indent=2, ensure_ascii=False),
                                            encoding="utf-8")


if __name__ == "__main__":
    main()

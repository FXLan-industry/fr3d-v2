"""Rendu des planches FR3DV2-4 « longueurs » (Cycles CPU) : avant / après, face et profil.

    blender -b out/longueurs/scene-longueurs.blend --python-exit-code 1 --python fr3d/blender/rendu_longueurs.py -- \
        --dossier content/rendus/FR3DV2-4-passe-2 --echantillons 128

Planches (docs/PUBLIER.md §3), 2 880 px de large (deux corps entiers côte à côte, 1 440 px chacun), même
cadrage et même échelle pour AVANT (à gauche) et APRÈS (à droite) :
- `face-repos-longueurs.png`, `profil-repos-longueurs.png` : silhouette 1,60 m en calque à 40 %, ossature
  retenue (Dummy 13 nettoyée + coude B3), bras le long du corps ; centres de hanche, genou, cheville de
  l'ossature (points bleus) et de la silhouette (anneaux verts) ; zones modifiées entourées (cercle rouge,
  valeur du changement dedans) ; ce qui est petit (résidus au genou, à la cheville) désigné par une
  flèche et un libellé court, jamais par un gros plan.
Tous les chiffres viennent de l'annotation `FR3D_longueurs` écrite par fr3d/blender/scene_longueurs.py
(mêmes valeurs que l'artefact fr3d/exploration/mesures_longueurs.json). PNG maître + `-web.jpg` 1 600 px.
Refuse de rendre si une coque est dans la scène.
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

from fr3d.blender import rendu_exploration as rx  # noqa: E402
from fr3d.exploration.dummy13 import COQUE, classer  # noqa: E402
from fr3d.render import etiquettes as et  # noqa: E402
from fr3d.render.planches import nom_planche  # noqa: E402

fr = rx.fr
H_TITRE = 40
H_ETIQ = 32
R_CERCLE = 115


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--dossier", required=True)
    p.add_argument("--echantillons", type=int, default=16)
    return p.parse_args(argv)


def visibilite(vue: str):
    for c in bpy.data.collections:
        if c.name.startswith("LG_"):
            c.hide_render = not c.name.startswith(f"LG_{vue}_")


def mm(v_cm: float) -> str:
    return f"{'+' if v_cm >= 0 else '−'}{fr(abs(v_cm) * 10, 2)} mm"


def cm(v: float, n: int = 2, signe: bool = True) -> str:
    s = ("+" if v >= 0 else "−") if signe else ""
    return f"{s}{fr(abs(v), n)} cm"


def fleche(cal, a, b, couleur=rx.NOIR):
    """Trait de a vers b terminé par une pointe en b (b = le repère désigné, retrait de quelques px)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy) or 1.0
    ux, uy = dx / n, dy / n
    pointe = (b[0] - ux * (rx.R_POINT + 6), b[1] - uy * (rx.R_POINT + 6))
    base = (pointe[0] - ux * 22, pointe[1] - uy * 22)
    cal.trait(a, base, 3, couleur, 2)
    cal.poly([pointe, (base[0] - uy * 10, base[1] + ux * 10), (base[0] + uy * 10, base[1] - ux * 10)], couleur, 2)


def cercle_valeur(cal, c, lignes, interdits, autres, r=R_CERCLE, h=24):
    """Cercle rouge autour d'une zone modifiée, le nom et la valeur du changement à l'intérieur (deux lignes),
    sans couvrir aucun repère ni le chiffre d'un autre cercle."""
    cal.anneau(c, r - 3, r + 2, rx.ROUGE, 3)
    w = max(cal.largeur_texte(l, h) for l in lignes)
    hb = h * (1 + 1.25 * (len(lignes) - 1)) + 10
    for dy in (-0.55, 0.55, -0.45, 0.45, -0.25, 0.25, 0.0):
        for dx in (0.0, -0.25, 0.25):
            x, y = c[0] + dx * r, c[1] + dy * r
            boite = (x - w / 2 - 6, y - hb / 2, x + w / 2 + 6, y + hb / 2)
            coins = [(boite[i], boite[j]) for i in (0, 2) for j in (1, 3)]
            if not all(math.dist(q, c) < r - 4 for q in coins):
                continue
            if any(not (boite[2] <= b[0] or b[2] <= boite[0] or boite[3] <= b[1] or b[3] <= boite[1]) for b in autres):
                continue
            if any(et.recouvre(boite, p, rx.R_POINT + 3) for p in interdits):
                continue
            cal.poly([(boite[0], boite[1]), (boite[2], boite[1]), (boite[2], boite[3]), (boite[0], boite[3])],
                     rx.BLANC, 1, force=1.25)
            for i, l in enumerate(lignes):
                cal.texte(l, x, boite[1] + 5 + h / 2 + i * 1.25 * h, h, rx.ROUGE, 2, "CENTER")
            return boite
    raise et.EtiquetageImpossible(f"{lignes!r} ({w:.0f} x {hb:.0f} px) ne tient pas dans son cercle de {r} px "
                                  f"sans couvrir un repère")


def annoter(sc, cam, A, vue):
    cal = rx.Calque2D(sc, cam)
    V = A["vues"][vue]
    cotes = ("L", "R") if vue == "face" else ("L",)
    m, ch, res = A["mesures"], A["changements"], A["residus"]
    pts_oss, pts_sil = [], []
    P = {}
    for etat in ("avant", "apres"):
        art = V[etat]["art"]
        P[etat] = {k: cal.px(v) for k, v in art.items()}
        for c in cotes:
            for k in ("hanche", "genou", "cheville"):
                pts_oss.append(P[etat][f"{k}.{c}"])
                pts_sil.append(P[etat][f"sil_{k}.{c}"])
    rx.poser_points(cal, pts_oss, pts_sil)
    interdits = pts_oss + pts_sil

    # zones modifiées, sur APRÈS : centre de hanche, fémur, colonne lombaire ; valeur dans le cercle
    boites = []
    pa = P["apres"]
    art_ap = V["apres"]["art"]
    colonne = cal.px([b + 1.0 * (t - b) for b, t in zip(art_ap["bassin"], art_ap["torse"])])
    for centre, lignes in ((pa["hanche.L"], ["hanche", cm(ch["hanche_cm"])]),
                           (cal.px([h_ + 0.8 * (g - h_) for h_, g in zip(art_ap["hanche.L"], art_ap["genou.L"])]), ["fémur", cm(ch["femur_cm"])]),
                           (colonne, ["colonne", cm(ch["colonne_cm"])])):
        boites.append(cercle_valeur(cal, centre, lignes, interdits, boites))

    # petits écarts : flèche + libellé court, dans les marges (AVANT à gauche, APRÈS à droite)
    av, ap = m["avant"]["reperes"]["L"], m["apres"]["reperes"]["L"]
    sil = A["silhouette"]
    items = [
        ("av_hanche", f"hanche : écart\n{cm(av['hanche'] - sil['hanche'])}", P["avant"]["hanche.L"], "gauche"),
        ("av_genou", f"genou : écart {mm(av['genou'] - sil['genou'])}", P["avant"]["genou.L"], "gauche"),
        ("av_cheville", f"cheville : écart {mm(av['cheville'] - sil['cheville'])}", P["avant"]["cheville.L"], "gauche"),
        ("ap_hanche", f"hanche : écart {mm(res['L']['hanche'])}", pa["hanche.L"], "droite"),
        ("ap_genou", f"genou : écart {mm(res['L']['genou'])}", pa["genou.L"], "droite"),
        ("ap_cheville", f"cheville : écart {mm(res['L']['cheville'])}", pa["cheville.L"], "droite"),
    ]
    if vue == "profil":  # en profil, le repère de hanche de la silhouette est sur la peau (pli de l'aine)
        items.append(("av_pli", "pli de l'aine\n(silhouette)", P["avant"]["sil_hanche.L"], "gauche"))
    if vue == "face":   # en face, le côté gauche du personnage (+X) est à droite de chaque corps
        items = [(k, t, P["avant" if k.startswith("av") else "apres"][
            {"av_hanche": "hanche.R", "av_genou": "genou.R", "av_cheville": "cheville.R"}.get(k, k[3:] + ".L")],
            c) for k, t, _, c in items]
    fx = rx.figure_x(cal, [o for c in bpy.data.collections if c.name.startswith(f"LG_{vue}_") for o in c.objects])
    pts = [{"cle": k, "texte": t, "x": p[0], "y": p[1], "largeur": cal.largeur_texte(t, H_ETIQ),
            "lignes": t.count("\n") + 1, "cote": c} for k, t, p, c in items]
    etq = et.placer(pts, cal.w, cal.h, fx, H_ETIQ, ecart_marge=30, rayon_point=rx.R_POINT + 3, autres_points=interdits)
    for e in etq:
        a, _ = e.trait
        fleche(cal, a, e.point)
        cal.poly([(e.boite[0], e.boite[1]), (e.boite[2], e.boite[1]), (e.boite[2], e.boite[3]), (e.boite[0], e.boite[3])],
                 rx.BLANC, 1, force=1.25)
        cal.texte(e.texte, e.boite[0] + 8, (e.boite[1] + e.boite[3]) / 2, H_ETIQ, rx.NOIR, 2)

    # titres des deux corps
    for etat, l1, l2 in (("avant", "AVANT — passe 3", "hanche calée sur la référence D-C"),
                         ("apres", "APRÈS — fémur corrigé", "hanche mesurée sur la silhouette")):
        cx = cal.px(V[etat]["decalage"])[0]
        cal.cartouche(l1, cx, 44, H_TITRE, rx.NOIR, "CENTER")
        cal.cartouche(l2, cx, 98, 30, rx.NOIR, "CENTER")
    lignes = [
        f"{'Face' if vue == 'face' else 'Profil (côté gauche)'}, bras le long du corps, même cadrage et même échelle ; "
        "silhouette 1,60 m en calque à 40 % (A-pose) ; ossature nue de Dummy 13 + coude B3 ; aucune coque.",
        f"Hauteur totale {fr(m['avant']['hauteur_cm'], 2)} cm avant, {fr(m['apres']['hauteur_cm'], 2)} cm après. "
        f"Fémur {fr(av['femur'], 2)} → {fr(ap['femur'], 2)} cm ; tibia {fr(av['tibia'], 2)} cm inchangé ; "
        f"la colonne lombaire absorbe : {fr(av['colonne_lombaire'], 2)} → {fr(ap['colonne_lombaire'], 2)} cm.",
        f"Jeu main–hanche os contre os : {fr(A['jeux']['avant']['L'], 2)} cm avant, {fr(A['jeux']['apres']['L'], 2)} cm "
        "après (≥ 2 cm). Mesures : fr3d/exploration/mesures_longueurs.json.",
    ]
    y = cal.h - 34
    for ligne in reversed(lignes):
        cal.cartouche(ligne, 24, y, 26)
        y -= 44
    leg = [("pt", "centre de l'ossature (hanche, genou, cheville)"),
           ("sil", "repère mesuré sur la silhouette" + (" (hanche : sa hauteur, au pli de l'aine)" if vue == "profil"
                                                        else "")),
           ("ecart", "zone modifiée, valeur du changement")]
    y = 160   # en haut à gauche, sous les titres : la marge du bas porte les libellés des chevilles
    for genre, texte in leg:
        x = 36
        if genre == "pt":
            cal.disque((x, y), rx.R_POINT + 3, rx.BLANC, 3)
            cal.disque((x, y), rx.R_POINT, rx.BLEU, 4)
        elif genre == "sil":
            cal.anneau((x, y), rx.R_POINT - 1, rx.R_POINT + 3, rx.VERT, 3)
        else:
            cal.anneau((x, y), 11, 15, rx.ROUGE, 3)
        cal.cartouche(texte, x + 26, y, 24)
        y += 38
    return cal


def main():
    a = arguments()
    sc = bpy.context.scene
    coques = sorted(o.name for o in sc.objects if "fr3d_source" in o.keys() and classer(o["fr3d_source"]) == COQUE)
    if coques:
        raise SystemExit(f"coques présentes dans la scène, rendu refusé : {coques}")
    A = json.loads(bpy.data.texts["FR3D_longueurs"].as_string())
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = a.echantillons
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.transparent_max_bounces = 16
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    dossier = Path(a.dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    faits = []
    for vue in ("face", "profil"):
        cam = A["cameras"][vue]
        sc.render.resolution_x, sc.render.resolution_y = cam["resolution"]
        sc.camera = bpy.data.objects[cam["objet"]]
        visibilite(vue)
        cal = annoter(sc, sc.camera, A, vue)
        rx.rendre(sc, dossier, nom_planche(vue, "repos", "longueurs"), faits, vue)
        cal.vider()
    (dossier / "rendu.json").write_text(json.dumps({"echantillons": a.echantillons, "planches": faits},
                                                   indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()

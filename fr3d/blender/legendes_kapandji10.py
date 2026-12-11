"""FR3DV2-27 § 25.4 — légendes de la planche Kapandji 10 (`planche_kapandji10.py`). Python système, Pillow, aucun calcul
de B5 : tous les chiffres viennent des JSON (rendu ; `mesures_kapandji10.json`). Étiquettes dans la MARGE GRISE
seulement ; la cible (face palmaire à la base de l'auriculaire) entourée d'un cercle sur chaque image ; barre de 2 cm.

    python fr3d/blender/legendes_kapandji10.py <dossier des brutes> <image de sortie>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from legendes_pivot_mobile import (CERCLE, ECART, GRIS_T, H_BARRE, H_LIGNE, H_TITRE, MARGE_G, NOIR, NOM_VUE,  # noqa: E402
                                   RACINE, ROUGE, TRAIT_CERCLE, fr, police)

RAPPORT = "planche_kapandji10.json"
VUES = ("face", "trois_quarts")
ETATS = ("proche", "cible")
RAYON_CIBLE_CM = 0.6
COUL = {"pouce": (240, 120, 30), "auriculaire (cible à sa base)": (30, 95, 215), "doigts": (110, 112, 118),
        "paume : bloc rigide de B5": (205, 190, 140), "poignet B4, avant-bras": (175, 178, 182),
        "cible : pulpe sous la base de l'auriculaire (cercle)": CERCLE}


def angles(a: dict) -> str:
    return (f"CMC flexion {fr(a['cmc_flexion'], 1)}°, abduction {fr(a['cmc_abduction'], 1)}° ; "
            f"MCP {fr(a['pouce_mcp'], 1)}° ; IP {fr(a['pouce_ip'], 1)}°")


def main():
    brutes, sortie = Path(sys.argv[1]), Path(sys.argv[2])
    R = json.loads((brutes / RAPPORT).read_text(encoding="utf-8"))
    M = json.loads((RACINE / "fr3d/articulations/mesures_kapandji10.json").read_text(encoding="utf-8"))
    c, s24 = M["modeles"]["commite"], M["modeles"]["s24"]
    px = R["px_par_cm"]
    I = R["images"]
    refus = {n: x["raison"] for n, x in I.items() if not x["rendu"]}
    if refus:
        raise SystemExit(f"vues refusées : {refus}")
    im = {n: Image.open(brutes / x["fichier"]).convert("RGB") for n, x in I.items()}
    fond = next(iter(im.values())).getpixel((3, 3))
    wv = {v: max(im[n].width for n in im if n.endswith(v)) for v in VUES}
    hl = max(x.height for x in im.values())
    W_col = wv["face"] + wv["trois_quarts"] + ECART
    b, ca = c["meilleure"], c["cible_atteinte"]
    pv = c["premier_volume_atteint"]
    rel = c["butee_relachee_seule"]
    ordre = " -> ".join(f"{o['butee'].replace('_max', '')} {fr(o['valeur_deg'], 1)}°" for o in c["ordre_atteinte"]["butees"])
    titres = {"proche": ("B5 : LA POSE LA PLUS PROCHE (butées actuelles)",
                         f"il manque {fr(b['distance_cm'])} cm ; P1 / plan palmaire {fr(b['angle_p1_deg'], 1)}°"),
              "cible": ("CIBLE DES PHOTOS (Kapandji 10) portée sur B5",
                        f"pulpe à {fr(ca['distance_cm'], 3)} cm ; P1 / plan palmaire {fr(ca['angle_p1_deg'], 1)}°")}
    sous = {"proche": angles(b["angles_deg"]),
            "cible": angles(ca["angles_deg"]) + f"  (butée CMC flexion relâchée à {fr(ca['butee_flexion_cmc_deg'], 1)}°, "
                                                "en mémoire)"}
    pied = [
        (f"Distance manquante (pulpe -> face palmaire à la base de l'auriculaire) : {fr(b['distance_cm'])} cm.   "
         f"Angle P1 / plan palmaire : {fr(b['angle_p1_deg'], 1)}° (cible : 0°, P1 à plat).", True),
        (f"   Écart (u distal, v cubital, w palmaire) : {', '.join(fr(x) for x in b['ecart_uvw_cm'])} cm — la pulpe "
         f"flotte au-dessus de la paume, aucune pièce ne la touche.", False),
        (f"CE QUI BLOQUE : la butée de FLEXION de la CMC (26,5°), atteinte en premier ; puis MCP 60,5°, puis abduction "
         f"CMC 25°.  Ordre : {ordre}.", True),
        (f"   Gain pour +10° :  CMC flexion {fr(rel['cmc_flexion_max+10']['gain_cm'])} cm,  MCP "
         f"{fr(rel['pouce_mcp_max+10']['gain_cm'])} cm,  CMC abduction {fr(rel['cmc_abduction_max+10']['gain_cm'])} cm,  "
         f"IP {fr(rel['pouce_ip_max+10']['gain_cm'])} cm.", False),
        (f"   Aucun volume dans la pose proche : seule paire, paume / manchon de CMC "
         f"{fr(b['penetrations'][0]['penetration_cm'], 3) if b['penetrations'] else '0'} cm (dette tolérée ≤ 0,08 cm).", False),
        ("Premier volume quand on pousse la flexion de la CMC : "
         + (f"{pv['paires'][0]['paire']} {fr(pv['paires'][0]['penetration_cm'], 3)} cm à "
            f"{fr(pv['butee_flexion_cmc_deg'], 1)}° (plaque retirée : "
            f"{'aucune pénétration' if not pv['sans_plaque'] else pv['sans_plaque']})" if pv else "aucun") + ".", True),
        (f"Modèle § 24 (éventail k 31°, MC1 48 / 39°, arche, thénar) : il manque {fr(s24['meilleure']['distance_cm'])} cm, "
         f"P1 {fr(s24['meilleure']['angle_p1_deg'], 1)}°, mêmes trois butées ; premier volume : "
         + (f"{s24['premier_volume_atteint']['paires'][0]['paire']} "
            f"{fr(s24['premier_volume_atteint']['paires'][0]['penetration_cm'], 3)} cm à "
            f"{fr(s24['premier_volume_atteint']['butee_flexion_cmc_deg'], 1)}°" if s24['premier_volume_atteint'] else "aucun")
         + ".", False),
        ("Lecture seule : aucune butée, longueur, seuil ni pièce de B5 modifiés.  Main gauche, × 1,0, B5 commité "
         f"(MC1 37,6 / 23,8°).  Même caméra, même échelle ({fr(px, 0)} px/cm).", False)]
    h_pied = 2 * 60 + 46 * len(pied) + 60
    H = H_TITRE + 60 + H_LIGNE + hl + H_BARRE + h_pied
    mesure = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    w_txt = max(30 + mesure.textlength(t, font=police(32, g)) + 30 for t, g in pied)
    # largeur de chaque colonne : les images, ou le plus long texte de son en-tête (titres sans chevauchement)
    larg = {e: int(max(W_col, mesure.textlength(titres[e][0], font=police(44, True)),
                       mesure.textlength(titres[e][1], font=police(38, True)),
                       mesure.textlength(sous[e], font=police(28)))) + ECART for e in ETATS}
    x_col = {e: MARGE_G + ECART + sum(larg[f] for f in ETATS[:j]) for j, e in enumerate(ETATS)}
    Wt = int(max(MARGE_G + ECART + sum(larg.values()), w_txt))
    pl = Image.new("RGB", (Wt, H), fond)
    dr = ImageDraw.Draw(pl)
    y = 30
    for j, e in enumerate(ETATS):
        x0 = x_col[e]
        dr.text((x0, y), titres[e][0], font=police(44, True), fill=NOIR)
        dr.text((x0, y + 64), titres[e][1], font=police(38, True), fill=ROUGE if e == "proche" else NOIR)
        dr.text((x0, y + 120), sous[e], font=police(28), fill=GRIS_T)
        dr.text((x0, y + 170), f"{NOM_VUE['face']}   |   {NOM_VUE['trois_quarts']}", font=police(30), fill=GRIS_T)
    y = H_TITRE + 60
    dr.text((30, y + H_LIGNE + hl // 2 - 40), "Pouce couché", font=police(36, True), fill=NOIR)
    dr.text((30, y + H_LIGNE + hl // 2 + 6), "en travers de", font=police(32, True), fill=NOIR)
    dr.text((30, y + H_LIGNE + hl // 2 + 48), "la paume", font=police(32, True), fill=NOIR)
    for j, e in enumerate(ETATS):
        xx = x_col[e]
        for v in VUES:
            n = f"{e}_{v}"
            a = im[n].copy()
            da = ImageDraw.Draw(a)
            cx, cy = I[n]["cible_px"]
            r_ = RAYON_CIBLE_CM * px
            da.ellipse((cx - r_, cy - r_, cx + r_, cy + r_), outline=CERCLE, width=TRAIT_CERCLE)
            pl.paste(a, (xx + (wv[v] - a.width) // 2, y + H_LIGNE))
            L = int(round(2 * px))
            yb = y + H_LIGNE + hl + 12
            dr.rectangle((xx + wv[v] - L - 10, yb + 34, xx + wv[v] - 10, yb + 46), fill=NOIR)
            dr.text((xx + wv[v] - L - 10, yb - 4), "2 cm", font=police(30, True), fill=NOIR)
            xx += wv[v] + ECART
    y = H - h_pied + 10
    x = 30
    for nom, col in COUL.items():
        larg = 40 + int(dr.textlength(nom, font=police(30))) + 40
        if x + larg > Wt - 20:
            x, y = 30, y + 60
        dr.rectangle((x, y + 8, x + 30, y + 38), fill=col)
        dr.text((x + 40, y), nom, font=police(30), fill=NOIR)
        x += larg
    y += 60
    for t, gras in pied:
        dr.text((30, y), t, font=police(32, gras), fill=NOIR)
        y += 46
    sortie.parent.mkdir(parents=True, exist_ok=True)
    pl.save(sortie)
    print(f"écrit {sortie} ({pl.width} x {pl.height})")


if __name__ == "__main__":
    main()

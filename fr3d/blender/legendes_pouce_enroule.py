"""FR3DV2-27 § 24.5 — légendes de la planche AVANT / APRÈS (`planche_pouce_enroule.py`). Python système, Pillow, aucun
calcul de B5 : tous les chiffres viennent des JSON (rendu ; `mesures_pouce_enroule.json`). Étiquettes dans la MARGE
GRISE seulement ; base du pouce entourée (même rayon, même trait) sur chaque image ; longueur du pouce (P1 + P2, et
son rapport à P2 + P3 de l'index) dans la marge de chaque ligne.

    python fr3d/blender/legendes_pouce_enroule.py <dossier des brutes> <image de sortie>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from legendes_eventail import COUL  # noqa: E402
from legendes_pivot_mobile import (CERCLE, ECART, GRIS_T, H_BARRE, H_LIGNE, H_TITRE, MARGE_G, NOIR, NOM_VUE,  # noqa: E402
                                   RACINE, RAYON_CERCLE_CM, ROUGE, TRAIT_CERCLE, fr, police)

RAPPORT = "planche_pouce_enroule.json"
VUES = ("face", "trois_quarts")
LIGNES = (("index", "Pouce →", "l'index"), ("annulaire", "Pouce →", "l'annulaire"),
          ("auriculaire", "Pouce →", "l'auriculaire"), ("photos", "Photos :", "auric. sous le pouce"))
MODELES = ("avant", "apres")


def ecart(r) -> str:
    return "touche" if r["exacte"] else fr(r["residu_cm"], 3)


def main():
    brutes, sortie = Path(sys.argv[1]), Path(sys.argv[2])
    R = json.loads((brutes / RAPPORT).read_text(encoding="utf-8"))
    M = json.loads((RACINE / "fr3d/articulations/mesures_pouce_enroule.json").read_text(encoding="utf-8"))
    res, Lg, ev = M["resultats"], M["longueurs"], M["eventail"]
    ph1, ph2 = M["photo"]["estimateur_1_ligne_mediane"], M["photo"]["estimateur_2_pulpe_base"]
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
    mod = ev["modeles"]

    def trio(nom, x="x1"):
        return "   ".join(f"{d} {ecart(res[nom][x][d])}" for d in ("index", "annulaire", "auriculaire"))

    def poing(nom):
        q = res[nom]["x1"]["index"]["poing"]
        return (f"MCP seule {fr(q['mcp_seule']['croisement_annulaire_auriculaire_cm'], 3)} cm, "
                f"enroulé {fr(q['entier']['croisement_annulaire_auriculaire_cm'], 3)} cm")

    def plage(nom):
        g = res[nom]["x1"]["auriculaire"]["recouvrement_plage"]
        if g["min"]["recouvrement_cm"] == g["max"]["recouvrement_cm"]:
            return f"{fr(g['min']['recouvrement_cm'])} cm sur les {len(g['recouvrement_cm'])} poses"
        return (f"min {fr(g['min']['recouvrement_cm'])} cm ({g['min']['pose']}), "
                f"max {fr(g['max']['recouvrement_cm'])} cm ({g['max']['pose']})")
    pouce = (f"Pouce P1 + P2 = {fr(Lg['pouce_p1_p2_cm'], 2)} cm ; index P2 + P3 = {fr(Lg['index_p2_p3_cm'], 2)} cm ; "
             f"rapport {fr(Lg['rapport_b5'], 3)} (Tony : 5,25 / 4,25 = {fr(Lg['rapport_tony'], 3)}, écart "
             f"+{fr(Lg['ecart_rapport_pct'], 1)} %) — longueurs de Buchholz 1992, INCHANGÉES dans les deux colonnes")
    pied = [
        (pouce, True),
        ("   Le pouce de B5 est plus LONG que celui de Tony par rapport à l'index, pas plus court : il n'est pas "
         "rallongé (la consigne n'autorise qu'un allongement).", False),
        (f"Éventail : avant k = {fr(mod['avant'], 1)}° ; après k = {fr(mod['apres'], 1)}° — {ev['statut']}.", True),
        (f"   Photo de Tony (panneau 1, axes des doigts 2-5) : {fr(ph1['ecart_2_5_deg'], 1)}° (ligne médiane) / "
         f"{fr(ph2['ecart_2_5_deg'], 1)}° (pulpe -> base), convergence à "
         f"{fr(ph1['convergence_globale_sous_ligne_mcp_largeurs_paume'], 2)} / "
         f"{fr(ph2['convergence_globale_sous_ligne_mcp_largeurs_paume'], 2)} largeur de paume sous les MCP.  "
         f"Jeu Moore-Crisco : 41 ± 3,7° (moignons), 34,4° (diaphyse).", False),
        ("Écart pouce / doigt (cm, × 1,0) :", True),
        (f"   avant : {trio('avant')}     |     après : {trio('apres')}", False),
        (f"   sensibilité après :  {fr(mod['apres_bas'], 1)}° : {trio('apres_bas')}   |   {fr(mod['apres_haut'], 1)}° : "
         f"{trio('apres_haut')}", False),
        (f"Poing (panneaux 2-4), croisement annulaire / auriculaire :  avant {poing('avant')}   |   après "
         f"{poing('apres')}", True),
        (f"Recouvrement de l'auriculaire par le pouce, MCP 90°, IPP 0-100° × IPD 0-70° :  avant {plage('avant')}   |   "
         f"après {plage('apres')}", True),
        ("Avant : auriculaire replié à sa MCP seule (90°).  Après : enroulé MCP 90° / IPP 100° / IPD 70° (butées AMA "
         "inchangées).  MC1 48 / 39° dans les deux.", False),
        ("Pivot mobile inchangé.  Paume rigide (bloc unique, non découpée).  Arche 4-5 engagée.  Main gauche, × 1,0.  "
         f"Même caméra, même échelle ({fr(px, 0)} px/cm).", False)]
    h_pied = 2 * 60 + 46 * len(pied) + 60
    H = H_TITRE + len(LIGNES) * (H_LIGNE + hl + H_BARRE) + h_pied
    mesure = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    w_txt = max(30 + mesure.textlength(t, font=police(32, g)) + 30 for t, g in pied)
    titres = {"avant": f"AVANT — k {fr(mod['avant'], 1)}°, auriculaire replié à la MCP",
              "apres": f"APRÈS — k {fr(mod['apres'], 1)}°, auriculaire enroulé"}
    w_titres = max(MARGE_G + ECART + j * (W_col + ECART) + mesure.textlength(titres[c], font=police(46, True)) + 40
                   for j, c in enumerate(MODELES))
    Wt = int(max(MARGE_G + len(MODELES) * W_col + (len(MODELES) + 1) * ECART, w_txt, w_titres))
    pl = Image.new("RGB", (Wt, H), fond)
    dr = ImageDraw.Draw(pl)
    for j, c in enumerate(MODELES):
        x0 = MARGE_G + ECART + j * (W_col + ECART)
        dr.text((x0, 30), titres[c], font=police(46, True), fill=NOIR)
        dr.text((x0, 110), f"{NOM_VUE['face']}   |   {NOM_VUE['trois_quarts']}", font=police(32), fill=GRIS_T)
    y = H_TITRE
    for cas, l1, l2 in LIGNES:
        yc = y + H_LIGNE + hl // 2
        dr.text((30, yc - 60), l1, font=police(40, True), fill=NOIR)
        dr.text((30, yc), l2, font=police(34, True), fill=NOIR)
        dr.text((30, yc + 60), f"pouce P1+P2 {fr(Lg['pouce_p1_p2_cm'], 2)} cm", font=police(28), fill=GRIS_T)
        dr.text((30, yc + 96), f"/ index P2+P3 = {fr(Lg['rapport_b5'], 2)}", font=police(28), fill=GRIS_T)
        for j, c in enumerate(MODELES):
            x0 = MARGE_G + ECART + j * (W_col + ECART)
            s = I[f"{c}_{cas}_face"]
            if s["recouvrement"] is not None:
                r = s["recouvrement"]
                titre = f"recouvrement {fr(r['recouvrement_cm'])} cm (superposé {fr(r['superpose_cm'])} cm)"
                ok = r["recouvrement_cm"] > 0
                a_ = s["auriculaire"]
                sous = f"auriculaire MCP {fr(a_['mcp'], 0)}° / IPP {fr(a_['ipp'], 0)}° / IPD {fr(a_['ipd'], 0)}°"
            else:
                titre = "ça touche" if s["exacte"] else f"il manque {fr(s['residu_cm'])} cm"
                ok = s["exacte"]
                sous = f"CMC flexion {fr(s['cmc_deg'][0], 1)}°, abduction {fr(s['cmc_deg'][1], 1)}°"
            dr.text((x0, y + 20), titre, font=police(42, True), fill=NOIR if ok else ROUGE)
            dr.text((x0, y + 76), sous, font=police(30), fill=GRIS_T)
            xx = x0
            for v in VUES:
                n = f"{c}_{cas}_{v}"
                a = im[n].copy()
                da = ImageDraw.Draw(a)
                bx, by = I[n]["base_pouce_px"]
                r_ = RAYON_CERCLE_CM * px
                da.ellipse((bx - r_, by - r_, bx + r_, by + r_), outline=CERCLE, width=TRAIT_CERCLE)
                pl.paste(a, (xx + (wv[v] - a.width) // 2, y + H_LIGNE))
                L = int(round(2 * px))
                yb = y + H_LIGNE + hl + 12
                dr.rectangle((xx + wv[v] - L - 10, yb + 34, xx + wv[v] - 10, yb + 46), fill=NOIR)
                dr.text((xx + wv[v] - L - 10, yb - 4), "2 cm", font=police(30, True), fill=NOIR)
                xx += wv[v] + ECART
        y += H_LIGNE + hl + H_BARRE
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

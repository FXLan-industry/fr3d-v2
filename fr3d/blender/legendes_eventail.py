"""FR3DV2-27 § 23.5 — légendes de la planche à deux modèles : ACTUEL (éventail 0, MC1 37,6 / 23,8°) et AVEC ÉVENTAIL
(k retenu, MC1 48 / 39°). Rendu par `planche_eventail.py`. Python système, Pillow, aucun calcul de B5 : tous les
chiffres viennent des JSON (rendu ; `mesures_eventail.json`). Étiquettes dans la MARGE GRISE seulement ; base du pouce
entourée (même rayon, même trait) sur chaque image.

    python fr3d/blender/legendes_eventail.py <dossier des brutes> <image de sortie>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from legendes_pivot_mobile import (CERCLE, ECART, GRIS_T, H_BARRE, H_LIGNE, H_TITRE, MARGE_G, NOIR, NOM_VUE,  # noqa: E402
                                   RACINE, RAYON_CERCLE_CM, ROUGE, TRAIT_CERCLE, fr, police)

RAPPORT = "planche_eventail.json"
VUES = ("face", "trois_quarts")
LIGNES = (("index", "Pouce →", "l'index"), ("annulaire", "Pouce →", "l'annulaire"),
          ("auriculaire", "Pouce →", "l'auriculaire"), ("photos_mcp90", "Photos :", "auric. replié, MCP 90°"),
          ("photos_mcp60", "Photos :", "auric. replié, MCP 60°"))
COUL = {"pouce": (240, 120, 30), "doigt visé": (30, 95, 215), "rayons 4-5 avec arche": (110, 95, 140),
        "doigts": (110, 112, 118), "paume : bloc rigide de B5 (non découpée)": (205, 190, 140),
        "axe et bras de CMC (repère)": (40, 140, 90), "poignet B4, avant-bras": (175, 178, 182),
        "base du pouce (cercle)": CERCLE}


def cle(k, mc1, x=1.0) -> str:
    return f"k{k:g}_mc1_{mc1[0]:g}_{mc1[1]:g}_x{x:g}"


def ecart(r) -> str:
    return "touche" if r["exacte"] else fr(r["residu_cm"], 3)


def main():
    brutes, sortie = Path(sys.argv[1]), Path(sys.argv[2])
    R = json.loads((brutes / RAPPORT).read_text(encoding="utf-8"))
    M = json.loads((RACINE / "fr3d/articulations/mesures_eventail.json").read_text(encoding="utf-8"))
    res = M["resultats"]
    k = R["k_eventail_deg"]
    mod = R["modeles"]
    px = R["px_par_cm"]
    I = R["images"]
    refus = {n: x["raison"] for n, x in I.items() if not x["rendu"]}
    if refus:
        raise SystemExit(f"vues refusées : {refus}")
    im = {n: Image.open(brutes / x["fichier"]).convert("RGB") for n, x in I.items()}
    fond = next(iter(im.values())).getpixel((3, 3))
    noms = list(mod)
    wv = {v: max(im[n].width for n in im if n.endswith(v)) for v in VUES}
    hl = max(x.height for x in im.values())
    W_col = wv["face"] + wv["trois_quarts"] + ECART
    a0, e0 = M["mc1"]["actuel_deg"]
    a1, e1 = M["mc1"]["osseux_deg"]
    sa, se = M["mc1"]["sensibilite_deg"]
    kb, kh = M["eventail"]["k_bornes_deg"]

    def trio(c):
        return "   ".join(f"{d} {ecart(res[c][d])}" for d in ("index", "annulaire", "auriculaire"))

    def rec(c, a=90):
        r = res[c]["auriculaire"]["recouvrement_auriculaire"][f"mcp_{a:g}"]
        return f"{fr(r['recouvrement_cm'])} cm"
    ca, ce = cle(*mod["actuel"]), cle(*mod["eventail"])
    coins = [cle(k, (a1 + i * sa, e1 + j * se)) for i in (-1, 1) for j in (-1, 1)]
    pied = [
        (f"Éventail k = {fr(k, 1)}° retenu (MC2 +k/2, MC4 −k/4, MC5 −k/2, pivot à la base de MC3) — {M['eventail']['statut']}.",
         True),
        (f"   Valeur centrale mesurée 41,0 ± 3,7° (méthode A) ; borne basse 34,4° (méthode B). k retenu sur le geste des "
         f"photos : recouvrement > 0 avec pince et opposition auriculaire exactes (k ≤ 10°).", False),
        (f"MC1 au repos : {fr(a0, 1)} / {fr(e0, 1)}° -> {fr(a1, 0)} / {fr(e1, 0)}° (écartement / élévation), écart appliqué "
         f"+{fr(a1 - a0, 1)}° / +{fr(e1 - e0, 1)}°.  Sujets 22985 et 28528 exclus (pouce non tenu en neutre) — "
         "sans eux la moyenne serait 50,4 / 41,9°.", True),
        ("Écart pouce / doigt (cm, × 1,0) :", True),
        (f"   actuel : {trio(ca)}     |     avec éventail : {trio(ce)}", False),
        (f"Recouvrement de l'auriculaire replié par le pouce :  MCP 90° (référence) : actuel {rec(ca)}, avec éventail "
         f"{rec(ce)}  ;  MCP 60° : actuel {rec(ca, 60)}, avec éventail {rec(ce, 60)}", True),
        (f"Sensibilité k (MC1 48 / 39°) :  {fr(kb, 1)}° : {trio(cle(kb, (a1, e1)))}   |   {fr(kh, 1)}° : "
         f"{trio(cle(kh, (a1, e1)))}", False),
        (f"Sensibilité MC1 ± {fr(sa, 0)}° / ± {fr(se, 0)}° (k = {fr(k, 1)}°), recouvrement MCP 60° :  "
         + "   ".join(f"{fr(a1 + i * sa, 0)}/{fr(e1 + j * se, 0)}° {rec(c, 60)}"
                      for (i, j), c in zip(((-1, -1), (-1, 1), (1, -1), (1, 1)), coins) if c in res), False),
        ("Pivot mobile inchangé (translation du repère entier, +0,2 cm w).  Paume rigide (bloc unique, non découpée).  "
         "Arche 4-5 engagée.  Main gauche, × 1,0.", False),
        (f"Même caméra, même échelle pour toutes les images ({fr(px, 0)} px/cm).  Poses lues dans mesures_eventail.json.",
         False)]
    h_pied = 2 * 60 + 46 * len(pied) + 60
    H = H_TITRE + len(LIGNES) * (H_LIGNE + hl + H_BARRE) + h_pied
    mesure = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    w_txt = max(30 + mesure.textlength(t, font=police(32, g)) + 30 for t, g in pied)
    titres = {"actuel": f"MODÈLE ACTUEL — éventail 0, MC1 {fr(a0, 1)} / {fr(e0, 1)}°",
              "eventail": f"AVEC ÉVENTAIL — k {fr(k, 1)}°, MC1 {fr(a1, 0)} / {fr(e1, 0)}°"}
    w_titres = max(MARGE_G + ECART + j * (W_col + ECART) + mesure.textlength(titres[c], font=police(46, True)) + 40
                   for j, c in enumerate(noms))
    Wt = int(max(MARGE_G + len(noms) * W_col + (len(noms) + 1) * ECART, w_txt, w_titres))
    pl = Image.new("RGB", (Wt, H), fond)
    dr = ImageDraw.Draw(pl)
    for j, c in enumerate(noms):
        x0 = MARGE_G + ECART + j * (W_col + ECART)
        dr.text((x0, 30), titres[c], font=police(46, True), fill=NOIR)
        dr.text((x0, 110), f"{NOM_VUE['face']}   |   {NOM_VUE['trois_quarts']}", font=police(32), fill=GRIS_T)
    y = H_TITRE
    for cas, l1, l2 in LIGNES:
        dr.text((30, y + H_LIGNE + hl // 2 - 60), l1, font=police(40, True), fill=NOIR)
        dr.text((30, y + H_LIGNE + hl // 2), l2, font=police(34, True), fill=NOIR)
        for j, c in enumerate(noms):
            x0 = MARGE_G + ECART + j * (W_col + ECART)
            s = I[f"{c}_{cas}_face"]
            if s["recouvrement"] is not None:
                r = s["recouvrement"]
                titre = f"recouvrement {fr(r['recouvrement_cm'])} cm (superposé {fr(r['superpose_cm'])} cm)"
                ok = r["recouvrement_cm"] > 0
            else:
                titre = "ça touche" if s["exacte"] else f"il manque {fr(s['residu_cm'])} cm"
                ok = s["exacte"]
            dr.text((x0, y + 20), titre, font=police(42, True), fill=NOIR if ok else ROUGE)
            dr.text((x0, y + 76), f"CMC flexion {fr(s['cmc_deg'][0], 1)}°, abduction {fr(s['cmc_deg'][1], 1)}°",
                    font=police(30), fill=GRIS_T)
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

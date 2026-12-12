"""FR3DV2-27 § 22.6 — légendes de la planche à trois colonnes : pivot fixe, pivot à 1 cm (§ 20), pivot aligné sur
l'index (§ 22, hypothèse). Rendu par `planche_pivot_mobile.py --configs pivot_fixe,pivot_1cm,pivot_mobile`. Python
système, Pillow, aucun calcul de B5 : tous les chiffres viennent des JSON (rendu ; `mesures_pivot_mobile.json`).
Étiquettes dans la MARGE GRISE seulement ; base du pouce entourée (même rayon, même trait) ; axe du 2ᵉ métacarpien en
trait fin sur les vues de face (projeté par la caméra du rendu).

    python fr3d/blender/legendes_pivot_aligne.py <dossier des brutes> <image de sortie>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from legendes_pivot_mobile import (CERCLE, DOIGTS, ECART, GRIS_T, H_BARRE, H_LIGNE, H_TITRE, LONGUEURS,  # noqa: E402
                                   MARGE_G, NOIR, NOM_VUE, NOMS, RACINE, RAYON_CERCLE_CM, ROUGE, TRAIT_CERCLE, VUES,
                                   fr, police, trois)

RAPPORT = "planche_pivot_aligne.json"
AXE = (25, 25, 25)
TRAIT_AXE = 2
COUL = {"pouce": (240, 120, 30), "doigt visé": (30, 95, 215), "rayons 4-5 avec arche": (110, 95, 140),
        "doigts": (110, 112, 118), "paume : bloc rigide de B5": (205, 190, 140),
        "axe et bras de CMC (repère)": (40, 140, 90), "poignet B4, avant-bras": (175, 178, 182),
        "base du pouce (cercle)": CERCLE, "axe du 2e métacarpien (trait fin, vues de face)": AXE}
TITRES = {"pivot_fixe": "PIVOT FIXE (= 306772b)", "pivot_1cm": "PIVOT À 1 CM (§ 20)",
          "pivot_mobile": "PIVOT ALIGNÉ SUR L'INDEX"}


def par_longueur(M, conf, d, cle) -> str:
    return " / ".join(fr(M["oppositions"][conf][d][k]["base"][cle], 3) for k in LONGUEURS)


def recouvrement(M, conf) -> str:
    out = []
    for k in LONGUEURS:
        r = M["oppositions"][conf]["auriculaire"][k]["recouvrement_auriculaire"]
        out.append(fr(r[r["reference"]]["recouvrement_cm"]))
    return " / ".join(out)


def main():
    brutes, sortie = Path(sys.argv[1]), Path(sys.argv[2])
    R = json.loads((brutes / RAPPORT).read_text(encoding="utf-8"))
    M = json.loads((RACINE / "fr3d/articulations/mesures_pivot_mobile.json").read_text(encoding="utf-8"))
    configs = R["configs"]
    px = R["px_par_cm"]
    I = R["images"]
    refus = {k: x["raison"] for k, x in I.items() if not x["rendu"]}
    if refus:
        raise SystemExit(f"vues refusées : {refus}")
    im = {k: Image.open(brutes / x["fichier"]).convert("RGB") for k, x in I.items()}
    fond = next(iter(im.values())).getpixel((3, 3))
    wv = {v: max(im[f"{c}_{d}_{v}"].width for c in configs for d in DOIGTS) for v in VUES}
    hl = max(im[f"{c}_{d}_{v}"].height for c in configs for d in DOIGTS for v in VUES)
    W_col = wv["face"] + wv["trois_quarts"] + ECART
    al = M["pivot"]["alignement"]
    amp = M["pivot"]["amplitudes_par_longueur_cm"]
    a3 = lambda c: " / ".join(fr(amp[k][c], 3) for k in LONGUEURS)  # noqa: E731
    ref = M["oppositions"]["pivot_mobile"]["auriculaire"]["x1.0"]["recouvrement_auriculaire"]["reference"]
    pied = [
        (f"Amplitude retenue = distance de C (opposition vers l'annulaire, pivot fixe) à l'axe du 2e métacarpien, "
         f"{al['statut']} :", True),
        (f"   {a3('pivot_mobile')} cm (× 0,9 / × 1,0 / × 1,1), au lieu de 1 cm ; "
         f"sensibilité ± 5 mm : {a3('pivot_moins_5mm')} et {a3('pivot_plus_5mm')} cm.", False),
        ("Résidus (écart pouce / doigt, cm, × 0,9 / × 1,0 / × 1,1) :", True),
        (f"   annulaire :  fixe {trois(M, 'pivot_fixe', 'annulaire')}   |   1 cm {trois(M, 'pivot_1cm', 'annulaire')}"
         f"   |   aligné {trois(M, 'pivot_mobile', 'annulaire')}", False),
        (f"   auriculaire :  fixe {trois(M, 'pivot_fixe', 'auriculaire')}   |   1 cm "
         f"{trois(M, 'pivot_1cm', 'auriculaire')}   |   aligné {trois(M, 'pivot_mobile', 'auriculaire')}", False),
        (f"   ± 5 mm (aligné) : annulaire {trois(M, 'pivot_moins_5mm', 'annulaire')} et "
         f"{trois(M, 'pivot_plus_5mm', 'annulaire')} ; auriculaire {trois(M, 'pivot_moins_5mm', 'auriculaire')} et "
         f"{trois(M, 'pivot_plus_5mm', 'auriculaire')}.   Index (pince) : touche partout.", False),
        (f"C hors de l'axe du 2e métacarpien (cm), opposition auriculaire :  fixe "
         f"{par_longueur(M, 'pivot_fixe', 'auriculaire', 'distance_axe_mc2_cm')}   |   1 cm "
         f"{par_longueur(M, 'pivot_1cm', 'auriculaire', 'distance_axe_mc2_cm')}   |   aligné "
         f"{par_longueur(M, 'pivot_mobile', 'auriculaire', 'distance_axe_mc2_cm')}", False),
        (f"Recouvrement de l'auriculaire replié à sa MCP ({ref.split('_')[1]}°) par le pouce, cm (indicateur, sans "
         f"cible) :  fixe {recouvrement(M, 'pivot_fixe')}   |   1 cm {recouvrement(M, 'pivot_1cm')}   |   aligné "
         f"{recouvrement(M, 'pivot_mobile')}", False),
        ("Pivot mobile = HYPOTHÈSE (aucune source) : le repère entier de la CMC (origine, axes de Crisco, axe + manchon) "
         f"glisse vers l'intérieur et de {fr(M['pivot']['composante_w_cm'], 1)} cm vers la paume,", False),
        (f"atteint à φ = {fr(M['pivot']['phi_plafond_deg'], 1)}° de flexion de CMC, plafond ensuite ; nul en pose "
         "ouverte.  Paume rigide (bloc unique de B5).  Arche 4-5 engagée.", False),
        (f"Main gauche, × 1,0.  Même caméra, même échelle pour les dix-huit images ({fr(px, 0)} px/cm).  Poses lues "
         "dans mesures_pivot_mobile.json.", False)]
    h_pied = 3 * 60 + 46 * len(pied) + 60
    H = H_TITRE + 3 * (H_LIGNE + hl + H_BARRE) + h_pied
    mesure = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    w_txt = max(30 + mesure.textlength(t, font=police(32, g)) + 30 for t, g in pied)
    titres = {}
    for c in configs:
        t = TITRES.get(c, c)
        if c in amp["x1.0"] and amp["x1.0"][c]:
            t += f" — {fr(amp['x1.0'][c], 3)} cm"
        titres[c] = t
    w_titres = max(MARGE_G + ECART + j * (W_col + ECART) + mesure.textlength(titres[c], font=police(50, True)) + 40
                   for j, c in enumerate(configs))
    Wt = int(max(MARGE_G + len(configs) * W_col + (len(configs) + 1) * ECART, w_txt, w_titres))
    pl = Image.new("RGB", (Wt, H), fond)
    dr = ImageDraw.Draw(pl)
    for j, c in enumerate(configs):
        x0 = MARGE_G + ECART + j * (W_col + ECART)
        dr.text((x0, 30), titres[c], font=police(50, True), fill=NOIR)
        dr.text((x0, 110), f"{NOM_VUE['face']}   |   {NOM_VUE['trois_quarts']}", font=police(32), fill=GRIS_T)
    y = H_TITRE
    for d in DOIGTS:
        dr.text((30, y + H_LIGNE + hl // 2 - 60), "Pouce →", font=police(44, True), fill=NOIR)
        dr.text((30, y + H_LIGNE + hl // 2), NOMS[d], font=police(44, True), fill=NOIR)
        for j, c in enumerate(configs):
            x0 = MARGE_G + ECART + j * (W_col + ECART)
            s = I[f"{c}_{d}_face"]
            titre = "ça touche" if s["exacte"] else f"il manque {fr(s['residu_cm'])} cm"
            e = M["oppositions"][c][d]["x1.0"]["base"]["distance_axe_mc2_cm"]
            dr.text((x0, y + 20), titre, font=police(46, True), fill=NOIR if s["exacte"] else ROUGE)
            dr.text((x0, y + 78), f"CMC flexion {fr(s['cmc_deg'][0], 1)}°, abduction {fr(s['cmc_deg'][1], 1)}° ; "
                                  f"C à {fr(e, 2)} cm de l'axe MC2", font=police(30), fill=GRIS_T)
            xx = x0
            for v in VUES:
                k = f"{c}_{d}_{v}"
                a = im[k].copy()
                da = ImageDraw.Draw(a)
                if v == "face":
                    (ax, ay), (bx_, by_) = I[k]["axe_mc2_px"]
                    da.line((ax, ay, bx_, by_), fill=AXE, width=TRAIT_AXE)
                bx, by = I[k]["base_pouce_px"]
                r = RAYON_CERCLE_CM * px
                da.ellipse((bx - r, by - r, bx + r, by + r), outline=CERCLE, width=TRAIT_CERCLE)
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
        if nom.startswith("axe du 2e"):
            dr.line((x, y + 23, x + 30, y + 23), fill=col, width=TRAIT_AXE)
        else:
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

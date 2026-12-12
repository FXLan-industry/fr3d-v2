"""FR3DV2-27 § 31.7 — légendes de la planche avant / après (`planche_s31.py`). Python système, Pillow. Les chiffres
viennent des JSON (mesures : `fr3d/checks/planche_s31_mesures.py` ; pixels : rapports de `planche_s31.py`). Les zones
changées sont entourées sur les vues (base de la CMC 1 : cercle ; segments MC1 / P1 / P2 : ellipses le long du
segment), la cible de la pose aussi ; TOUS les libellés sont dans la marge grise (au-dessus des vues, à gauche, au
pied) ; barre de 2 cm sous chaque vue.

    python fr3d/blender/legendes_s31.py <brutes> <image de sortie>
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from legendes_pivot_mobile import ECART, GRIS_T, H_BARRE, H_LIGNE, H_TITRE, MARGE_G, NOIR, ROUGE, fr, police  # noqa: E402

VUES = ("face", "trois_quarts")
NOM_VUE = {"face": "de face (vue de la paume)", "trois_quarts": "de trois-quarts (45°, côté pouce)"}
GESTES = ("pose1", "pose2", "poing")
ETATS = ("avant", "apres")
TITRE = {"pose1": "POSE 1 — pouce couché (pulpe au pli de la MCP de l'index)",
         "pose2": "POSE 2 — pulpe du pouce / pulpe de l'annulaire", "poing": "POING — doigts enroulés, pouce au repos"}
C_BASE, C_SEG, C_CIBLE = (215, 20, 20), (150, 30, 200), (30, 95, 215)
RAYON_BASE_CM, RAYON_CIBLE_CM, DEMI_LARGEUR_SEG_CM, TRAIT = 0.7, 0.5, 0.55, 5
COUL = {"pouce (MC1, P1, P2)": (240, 120, 30), "éminence thénar": (250, 178, 115), "doigt de la cible": (30, 95, 215),
        "doigts": (77, 79, 87), "paume": (205, 190, 140), "poignet B4, avant-bras": (133, 138, 145),
        "base de la CMC 1 (cercle rouge)": C_BASE, "segments MC1 / P1 / P2 (ellipses violettes)": C_SEG,
        "cible (cercle bleu)": C_CIBLE}


def pens(lst, n=3) -> str:
    return " ; ".join(f"{x['paire']} {fr(x['penetration_cm'], 3)} cm" for x in (lst or [])[:n]) or "aucune"


def angles(a) -> str:
    return f"CMC {fr(a[0], 1)} / {fr(a[1], 1)}° ; MCP {fr(a[2], 1)}° ; IP {fr(a[3], 1)}°" if a else "pouce au repos"


def ellipse_segment(d, a, b, demi, couleur):
    (x0, y0), (x1, y1) = a, b
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    L = math.hypot(x1 - x0, y1 - y0) / 2 + demi * 0.6
    t = math.atan2(y1 - y0, x1 - x0)
    pts = [(cx + L * math.cos(s) * math.cos(t) - demi * math.sin(s) * math.sin(t),
            cy + L * math.cos(s) * math.sin(t) + demi * math.sin(s) * math.cos(t))
           for s in (2 * math.pi * i / 72 for i in range(73))]
    d.line(pts, fill=couleur, width=TRAIT)


def main():
    b, sortie = Path(sys.argv[1]), Path(sys.argv[2])
    M = {e: json.loads((b / f"mesures_{e}.json").read_text(encoding="utf-8")) for e in ETATS}
    R = {e: json.loads((b / f"planche_s31_{e}.json").read_text(encoding="utf-8")) for e in ETATS}
    px = R["apres"]["px_par_cm"]
    if R["avant"]["px_par_cm"] != px:
        raise SystemExit("échelles différentes")
    I = {f"{e}_{g}_{v}": R[e]["images"][f"{e}_{g}_{v}"] for e in ETATS for g in GESTES for v in VUES}
    refus = {n: x["raison"] for n, x in I.items() if not x["rendu"]}
    if refus:
        raise SystemExit(f"vues refusées : {refus}")
    im = {n: Image.open(b / x["fichier"]).convert("RGB") for n, x in I.items()}
    fond = next(iter(im.values())).getpixel((3, 3))
    wv = {v: max(im[n].width for n in im if n.endswith(v)) for v in VUES}
    hl = max(x.height for x in im.values())
    W_col = wv["face"] + wv["trois_quarts"] + ECART
    lib = {e: M[e]["libelles"] for e in ETATS}

    def ligne(e, g):
        s = M[e][g]
        if g == "pose1":
            return (f"pulpe à {fr(s['distance_cm'], 3)} cm du pli ; P1 {fr(s['angle_p1_deg'], 1)}°",
                    f"{angles(s['angles'])} ; pénétrations : {pens(s['penetrations'], 1)}")
        if g == "pose2":
            vise = f" (visé {fr(s['p1_vise_deg'], 1)}°)" if s.get("p1_vise_deg") else ""
            return (f"contact {fr(s['distance_cm'], 4)} cm ; P1 {fr(s['angle_p1_deg'], 1)}°{vise}",
                    f"{angles(s['angles'])} ; pénétrations : {pens(s['penetrations'], 1)}")
        return (f"croisement annulaire / auriculaire {fr(s['croisement_annulaire_auriculaire_cm'], 3)} cm "
                f"({s['paires_controlees']} paires, k {fr(s['k_deg'], 0)}°)", "pouce au repos (neutre)")

    lignes = {(e, g): ligne(e, g) for e in ETATS for g in GESTES}

    def recouvrement(e):
        r = lib[e]["recouvrement"]
        return (f"{r['definition']} {angles([r['pose'][k] for k in ('cmc_flexion', 'cmc_abduction', 'pouce_mcp', 'pouce_ip')])}"
                f" : {fr(r['min_cm'], 3)} à {fr(r['max_cm'], 3)} cm ; pénétrations {pens(r['penetrations'])}")

    la, lp = lib["avant"], lib["apres"]
    pied = [
        (f"AVANT = {M['avant']['racine_sha']} (§ 29)    APRÈS = {M['apres']['racine_sha']} (§ 30-31).  Main gauche, × 1,0, "
         f"{fr(px, 0)} px/cm.", True),
        (f"Rapport P1 + P2 du pouce / P2 + P3 de l'index : {fr(la['rapport_pouce_index'], 3)} -> "
         f"{fr(lp['rapport_pouce_index'], 3)} (Tony, photo : 1,235 ; Cao 2021 : 1,333).   Base de la CMC 1 : "
         f"{fr(la['base_cmc_u_cm'], 2)} -> {fr(lp['base_cmc_u_cm'], 2)} cm du pli du poignet (Cao 2021 : 0,110 HL = 2,00).",
         True),
        (f"Segments MC1 / P1 / P2 (cm) : {' / '.join(fr(x, 2) for x in la['segments_pouce_cm'])} -> "
         f"{' / '.join(fr(x, 2) for x in lp['segments_pouce_cm'])} (Cao 2021 tableau 2).   Neutre CMC 1 : "
         f"{fr(la['neutre_deg'][0], 1)} / {fr(la['neutre_deg'][1], 1)} -> {fr(lp['neutre_deg'][0], 1)} / "
         f"{fr(lp['neutre_deg'][1], 1)}° ; orientation axiale {fr(la['orientation_axiale_deg'], 1)} -> "
         f"{fr(lp['orientation_axiale_deg'], 1)}°.", True),
        (f"Recouvrement pouce / auriculaire (88 poses) — avant, {recouvrement('avant')}.", False),
        (f"— après, {recouvrement('apres')}.", False),
        (f"Pince : face à face {fr(la['pince']['face_a_face_deg'], 2)} -> {fr(lp['pince']['face_a_face_deg'], 2)}° "
         f"({'verte' if lp['pince']['ok'] else 'ROUGE'}).   Pénétrations restantes — pose 1 : "
         f"{pens(M['apres']['pose1']['penetrations'])} ; pose 2 : {pens(M['apres']['pose2']['penetrations'])}.", False)]
    h_pied = 2 * 60 + 46 * len(pied) + 60
    H = H_TITRE + 60 + 2 * (H_LIGNE + hl + H_BARRE) + h_pied
    mesure = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    w_txt = max(30 + mesure.textlength(t, font=police(32, g)) + 30 for t, g in pied)
    larg = {g: int(max(W_col, mesure.textlength(TITRE[g], font=police(40, True)),
                       *(mesure.textlength(lignes[(e, g)][0], font=police(32, True)) for e in ETATS),
                       *(mesure.textlength(lignes[(e, g)][1], font=police(28)) for e in ETATS))) + ECART
            for g in GESTES}
    x_col = {g: MARGE_G + ECART + sum(larg[h] for h in GESTES[:j]) for j, g in enumerate(GESTES)}
    Wt = int(max(MARGE_G + ECART + sum(larg.values()), w_txt))
    pl = Image.new("RGB", (Wt, H), fond)
    dr = ImageDraw.Draw(pl)
    for g in GESTES:
        dr.text((x_col[g], 30), TITRE[g], font=police(40, True), fill=NOIR)
        dr.text((x_col[g], 90), f"{NOM_VUE['face']}   |   {NOM_VUE['trois_quarts']}", font=police(28), fill=GRIS_T)
    y = H_TITRE + 60
    for e in ETATS:
        dr.text((30, y + H_LIGNE + hl // 2 - 20), e.upper().replace("APRES", "APRÈS"), font=police(40, True), fill=NOIR)
        for g in GESTES:
            xx = x_col[g]
            dr.text((xx, y), lignes[(e, g)][0], font=police(32, True), fill=ROUGE)
            dr.text((xx, y + 42), lignes[(e, g)][1], font=police(28), fill=GRIS_T)
            for v in VUES:
                n = f"{e}_{g}_{v}"
                a = im[n].copy()
                da = ImageDraw.Draw(a)
                P = I[n]["points_px"]
                for s0, s1 in (("C", "MCP"), ("MCP", "IP"), ("IP", "bout")):
                    ellipse_segment(da, P[s0], P[s1], DEMI_LARGEUR_SEG_CM * px, C_SEG)
                for k, r_, c in (("C", RAYON_BASE_CM, C_BASE), ("cible", RAYON_CIBLE_CM, C_CIBLE)):
                    if g == "poing" and k == "cible":
                        continue
                    cx, cy = P[k]
                    r_ *= px
                    da.ellipse((cx - r_, cy - r_, cx + r_, cy + r_), outline=c, width=TRAIT)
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
        lg = 40 + int(dr.textlength(nom, font=police(30))) + 40
        if x + lg > Wt - 20:
            x, y = 30, y + 60
        dr.rectangle((x, y + 8, x + 30, y + 38), fill=col)
        dr.text((x + 40, y), nom, font=police(30), fill=NOIR)
        x += lg
    y += 60
    for t, gras in pied:
        dr.text((30, y), t, font=police(32, gras), fill=NOIR)
        y += 46
    sortie.parent.mkdir(parents=True, exist_ok=True)
    pl.save(sortie)
    print(f"écrit {sortie} ({pl.width} x {pl.height})")


if __name__ == "__main__":
    main()

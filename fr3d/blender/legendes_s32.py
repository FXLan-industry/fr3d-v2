"""FR3DV2-27 § 32.5 — légendes de la planche de la branche principale (`planche_s32.py`). Python système, Pillow. Une
rangée (pose 1, pose 2, poing sur le modèle à éventail), chaque geste de face et de trois-quarts ; base de la CMC 1
entourée (rouge), segments MC1 / P1 / P2 (ellipses violettes), cible (bleu) ; barre de 2 cm sous chaque vue ; TOUS
les libellés dans la marge grise : distances résiduelles, recouvrement sur la pose figée, pénétrations restantes, pivot,
et le palier d'adduction retenu (aucun : exploration § 33, branche séparée, rappelée en pied).

    python fr3d/blender/legendes_s32.py <brutes> <image de sortie>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from legendes_pivot_mobile import ECART, GRIS_T, H_BARRE, H_LIGNE, H_TITRE, MARGE_G, NOIR, ROUGE, fr, police  # noqa: E402
from legendes_s31 import (C_BASE, C_CIBLE, C_SEG, COUL, DEMI_LARGEUR_SEG_CM, NOM_VUE, RAYON_BASE_CM,  # noqa: E402
                          RAYON_CIBLE_CM, TRAIT, angles, ellipse_segment, pens)

VUES = ("face", "trois_quarts")
GESTES = ("pose1", "pose2", "poing")
TITRE = {"pose1": "POSE 1 — pouce couché (pulpe au pli de la MCP de l'index)",
         "pose2": "POSE 2 — pulpe du pouce / pulpe de l'annulaire",
         "poing": "POING — modèle à éventail (k = 31°, MC1 48 / 39), pouce au repos"}


def main():
    b, sortie = Path(sys.argv[1]), Path(sys.argv[2])
    M = json.loads((b / "mesures_s32.json").read_text(encoding="utf-8"))
    R = json.loads((b / "planche_s32_s32.json").read_text(encoding="utf-8"))
    px = R["px_par_cm"]
    I = {f"{g}_{v}": R["images"][f"s32_{g}_{v}"] for g in GESTES for v in VUES}
    refus = {n: x["raison"] for n, x in I.items() if not x["rendu"]}
    if refus:
        raise SystemExit(f"vues refusées : {refus}")
    im = {n: Image.open(b / x["fichier"]).convert("RGB") for n, x in I.items()}
    fond = next(iter(im.values())).getpixel((3, 3))
    wv = {v: max(im[n].width for n in im if n.endswith(v)) for v in VUES}
    hl = max(x.height for x in im.values())
    W_col = wv["face"] + wv["trois_quarts"] + ECART
    lib = M["libelles"]

    def ligne(g):
        s = M[g]
        if g == "pose1":
            return (f"pulpe à {fr(s['distance_cm'], 3)} cm du pli (visé < 0,3) ; P1 {fr(s['angle_p1_deg'], 1)}°",
                    f"{angles(s['angles'])} ; pénétrations : {pens(s['penetrations'], 1)}")
        if g == "pose2":
            return (f"contact {fr(s['distance_cm'], 4)} cm ; P1 {fr(s['angle_p1_deg'], 2)}° (visé 54,5°)",
                    f"{angles(s['angles'])} ; pénétrations : {pens(s['penetrations'], 1)}")
        return (f"{s['paires_penetrantes']} paire pénétrante / {s['paires_controlees']} contrôlées ; croisement "
                f"annulaire / auriculaire {fr(s['croisement_annulaire_auriculaire_cm'], 3)} cm",
                "doigts 90 / 100 / 70, pouce au repos (neutre)")

    r = lib["recouvrement"]
    bc = lib["butees_cmc"]
    ex = lib.get("exploration")
    pied = [
        (f"Branche principale {M['racine_sha']} (§ 32).  Main gauche, × 1,0, {fr(px, 0)} px/cm.  Butées CMC 1 : flexion "
         f"{fr(bc['flexion'], 1)} / extension {fr(bc['extension'], 1)} (partage 35 / 18) ; abduction {fr(bc['abduction'], 0)} "
         f"/ adduction {fr(bc['adduction'], 0)} (arc 60°).", True),
        (f"Recouvrement pouce / auriculaire sur la pose figée ({angles([r['pose'][k] for k in ('cmc_flexion', 'cmc_abduction', 'pouce_mcp', 'pouce_ip')])}) : "
         f"{fr(r['min_cm'], 3)} cm, {r['n_au_moins_1cm']} / {r['n_poses']} poses ≥ 1,0 cm ; pénétrations {pens(r['penetrations'])}.",
         True),
        (f"Pince : face à face {fr(lib['pince']['face_a_face_deg'], 2)}° ({'verte' if lib['pince']['ok'] else 'ROUGE'}, "
         f"≤ 90°).   Pivot mobile : {fr(lib['amplitude_pivot_cm'], 3)} cm (calage φ {fr(lib['phi_plafond_deg'], 1)}°, "
         f"α 20°).   Pénétrations restantes — pose 1 : {pens(M['pose1']['penetrations'])} ; pose 2 : "
         f"{pens(M['pose2']['penetrations'])} ; poing : {pens(M['poing']['penetrations'])}.", False)]
    if ex:
        pal = " ; ".join(f"{x['arc_deg']}° -> {fr(x['pose1_cm'], 3)} cm" for x in ex["paliers"])
        pied.append((f"Palier d'adduction retenu : AUCUN (branche d'exploration, § 33, non fusionnée).  Pose 1 par arc "
                     f"d'adduction CMC 1 : {pal} ; les quatre autres contrôles tiennent à chaque palier.", False))
    h_pied = 2 * 60 + 46 * len(pied) + 60
    H = H_TITRE + 60 + (H_LIGNE + hl + H_BARRE) + h_pied
    mesure = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    w_txt = max(30 + mesure.textlength(t, font=police(32, g)) + 30 for t, g in pied)
    larg = {g: int(max(W_col, mesure.textlength(TITRE[g], font=police(40, True)),
                       mesure.textlength(ligne(g)[0], font=police(32, True)),
                       mesure.textlength(ligne(g)[1], font=police(28)))) + ECART for g in GESTES}
    x_col = {g: MARGE_G + ECART + sum(larg[h] for h in GESTES[:j]) for j, g in enumerate(GESTES)}
    Wt = int(max(MARGE_G + ECART + sum(larg.values()), w_txt))
    pl = Image.new("RGB", (Wt, H), fond)
    dr = ImageDraw.Draw(pl)
    for g in GESTES:
        dr.text((x_col[g], 30), TITRE[g], font=police(40, True), fill=NOIR)
        dr.text((x_col[g], 90), f"{NOM_VUE['face']}   |   {NOM_VUE['trois_quarts']}", font=police(28), fill=GRIS_T)
    y = H_TITRE + 60
    for g in GESTES:
        xx = x_col[g]
        l0, l1 = ligne(g)
        dr.text((xx, y), l0, font=police(32, True), fill=ROUGE)
        dr.text((xx, y + 42), l1, font=police(28), fill=GRIS_T)
        for v in VUES:
            n = f"{g}_{v}"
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

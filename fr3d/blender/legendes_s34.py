"""FR3DV2-27 § 34.5 — légendes de la planche finale (clôture), `planche_s34.py`. Python système, Pillow.

Rangée 1 — LE GABARIT, même échelle : la photo de Tony (l'index de l'autre main posé de la base du pouce à la base de
l'index ; « mesure photo Tony, gabarit index de l'autre main ») mise à l'échelle de la planche en posant la longueur du
doigt-gabarit (bout -> articulation MCP, repères lus à l'œil, ± 40 px) égale à l'index du modèle (MCP 2 -> pointe) ; à
côté, le modèle au repos vu de la paume : C -> MCP 2 (rouge) et MCP 2 -> pointe de l'index (bleu). La photo n'est PAS
commitée (dépôt public) : seule la planche composée l'est, comme aux § 29-32.
Rangée 2 — pose 1, pose 2, poing (modèle à éventail), de face et de trois-quarts (repris du § 32.5).
Barre de 2 cm sous chaque vue ; TOUS les libellés dans la marge grise.

    python fr3d/blender/legendes_s34.py <brutes> <photo gabarit> <image de sortie>
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from legendes_pivot_mobile import ECART, GRIS_T, H_BARRE, H_LIGNE, H_TITRE, MARGE_G, NOIR, ROUGE, fr, police  # noqa: E402
from legendes_s31 import (C_BASE, C_CIBLE, C_SEG, COUL, DEMI_LARGEUR_SEG_CM, NOM_VUE, RAYON_BASE_CM,  # noqa: E402
                          RAYON_CIBLE_CM, TRAIT, angles, ellipse_segment, pens)

VUES = ("face", "trois_quarts")
GESTES = ("pose1", "pose2", "poing")
TITRE = {"pose1": "POSE 1 — pouce couché (pulpe au pli de la MCP de l'index) — LIMITE CONNUE",
         "pose2": "POSE 2 — pulpe du pouce / pulpe de l'annulaire",
         "poing": "POING — modèle à éventail (k = 31°, MC1 48 / 39), pouce au repos"}
# Repères du doigt-gabarit sur la photo (946 × 2048 px), lus à l'œil sur une grille de 100 px, ± 40 px :
PHOTO_BOUT_GABARIT_PX = (470, 615)     # bout de l'ongle du doigt-gabarit, à la base de l'index de la main mesurée
PHOTO_MCP_GABARIT_PX = (235, 1110)     # articulation MCP du doigt-gabarit (pli de la commissure de l'autre main)
BLEU = (30, 90, 220)


def segment(d, a, b, col, larg=8):
    d.line((*a, *b), fill=col, width=larg)
    for q in (a, b):
        d.ellipse((q[0] - 12, q[1] - 12, q[0] + 12, q[1] + 12), outline=col, width=5)


def main():
    b, photo, sortie = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    M = json.loads((b / "mesures_s34.json").read_text(encoding="utf-8"))
    R = json.loads((b / "planche_s34_s34.json").read_text(encoding="utf-8"))
    px = R["px_par_cm"]
    I = {f"{g}_{v}": R["images"][f"s34_{g}_{v}"] for g in GESTES + ("gabarit",) for v in VUES}
    refus = {n: x["raison"] for n, x in I.items() if not x["rendu"]}
    if refus:
        raise SystemExit(f"vues refusées : {refus}")
    im = {n: Image.open(b / x["fichier"]).convert("RGB") for n, x in I.items()}
    fond = next(iter(im.values())).getpixel((3, 3))
    wv = {v: max(im[f"{g}_{v}"].width for g in GESTES) for v in VUES}
    hl = max(im[f"{g}_{v}"].height for g in GESTES for v in VUES)
    W_col = wv["face"] + wv["trois_quarts"] + ECART
    lib = M["libelles"]
    G = M["gabarit"]
    gm, gr = G["mesure"], G["recul"]

    # --- rangée 1 : photo à l'échelle + modèle au repos (face)
    ph = Image.open(photo).convert("RGB")
    l_ph = math.dist(PHOTO_BOUT_GABARIT_PX, PHOTO_MCP_GABARIT_PX)
    ech = gm["index_mcp2_pointe_cm"] * px / l_ph
    ph = ph.resize((int(round(ph.width * ech)), int(round(ph.height * ech))), Image.LANCZOS)
    dp = ImageDraw.Draw(ph)
    segment(dp, [c * ech for c in PHOTO_MCP_GABARIT_PX], [c * ech for c in PHOTO_BOUT_GABARIT_PX], BLEU)
    gab = im["gabarit_face"].copy()
    dg = ImageDraw.Draw(gab)
    P = I["gabarit_face"]["points_px"]
    segment(dg, P["C"], P["mcp2"], ROUGE)
    segment(dg, P["mcp2"], P["bout_index"], BLEU)
    h1 = max(ph.height, gab.height)
    l1 = [("GABARIT — photo de Tony (l'index de l'autre main, de la base du pouce à la base de l'index) | modèle au "
           "repos, même échelle", True),
          (f"Modèle (centres articulaires, sans plis de peau) : C -> MCP 2 = {fr(gm['dist_cmc1_mcp2_cm'], 3)} cm "
           f"(rouge) ; index MCP 2 -> pointe = {fr(gm['index_mcp2_pointe_cm'], 3)} cm (bleu) ; rapport "
           f"{fr(gm['rapport'], 3)} (écart {fr(gm['ecart_a_1'], 3)} à 1,0 ; tolérance ± 10 % : HORS).", False),
          (f"Photo : mise à l'échelle par le doigt-gabarit = l'index du modèle ({fr(l_ph, 0)} px -> "
           f"{fr(gm['index_mcp2_pointe_cm'], 2)} cm) ; repères lus à l'œil (± 40 px), photo non publiée seule.", False),
          (f"Recul unique vers 1,0 (C de u {fr(gr['cmc_avant_uvw_cm'][0], 2)} à {fr(gr['cmc_apres_uvw_cm'][0], 3)} cm, "
           f"{fr(gr['deplacement_u_axe_main_cm'], 3)} cm le long de l'axe, 0 dans la paume) : recouvrement 0 / 88, "
           f"pose 2 sans contact -> REJETÉ, B5 inchangée.", False)]

    def ligne(g):
        s = M[g]
        if g == "pose1":
            return (f"pulpe à {fr(lib['pose1_index_s31_cm'], 3)} cm du pli (visé < 0,3) — LIMITE CONNUE, à revoir "
                    f"avec les coques ; P1 {fr(s['angle_p1_deg'], 1)}°",
                    f"{angles(s['angles'])} ; pénétrations : {pens(s['penetrations'], 1)}")
        if g == "pose2":
            return (f"contact {fr(s['distance_cm'], 4)} cm ; P1 {fr(s['angle_p1_deg'], 2)}° (visé 54,5°)",
                    f"{angles(s['angles'])} ; pénétrations : {pens(s['penetrations'], 1)}")
        return (f"{s['paires_penetrantes']} paire pénétrante / {s['paires_controlees']} contrôlées ; croisement "
                f"annulaire / auriculaire {fr(s['croisement_annulaire_auriculaire_cm'], 3)} cm",
                "doigts 90 / 100 / 70, pouce au repos (neutre)")

    r = lib["recouvrement"]
    bc = lib["butees_cmc"]
    pied = [
        (f"Branche principale {M['racine_sha']} (§ 34, clôture).  Main gauche, × 1,0, {fr(px, 0)} px/cm.  Butées CMC 1 : "
         f"flexion {fr(bc['flexion'], 1)} / extension {fr(bc['extension'], 1)} (partage 35 / 18) ; abduction "
         f"{fr(bc['abduction'], 0)} / adduction {fr(bc['adduction'], 0)} (arc 60°) ; rapport pouce / index "
         f"{fr(lib['rapport_pouce_index'], 3)}.", True),
        (f"Recouvrement pouce / auriculaire sur la pose figée ({angles([r['pose'][k] for k in ('cmc_flexion', 'cmc_abduction', 'pouce_mcp', 'pouce_ip')])}) : "
         f"{fr(r['min_cm'], 3)} cm, {r['n_au_moins_1cm']} / {r['n_poses']} poses ≥ 1,0 cm ; pénétrations {pens(r['penetrations'])}.",
         True),
        (f"Pince : face à face {fr(lib['pince']['face_a_face_deg'], 2)}° ({'verte' if lib['pince']['ok'] else 'ROUGE'}, "
         f"≤ 90°).   Pivot mobile : {fr(lib['amplitude_pivot_cm'], 3)} cm (calage φ {fr(lib['phi_plafond_deg'], 1)}°, "
         f"α 20°).   Pénétrations restantes — pose 1 : {pens(M['pose1']['penetrations'])} ; pose 2 : "
         f"{pens(M['pose2']['penetrations'])} ; poing : {pens(M['poing']['penetrations'])}.", False),
        ("Pose 1 : limite connue (non bloquante). Voie explorée, non fusionnée : paliers d'adduction (branche "
         "fr3dv2-27-explo-adduction, 4691514) — arc 60 -> 75°, 1,972 cm à 75°, ≈ 0,53 cm / 5°, ≈ 90° pour < 0,3 cm.",
         False)]
    h_pied = 2 * 60 + 46 * len(pied) + 60
    H_R1 = 60 + 46 * len(l1) + h1 + H_BARRE
    H = H_TITRE + 60 + (H_LIGNE + hl + H_BARRE) + H_R1 + h_pied
    mesure = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    w_txt = max(30 + mesure.textlength(t, font=police(32, g)) + 30 for t, g in pied + l1)
    larg = {g: int(max(W_col, mesure.textlength(TITRE[g], font=police(40, True)),
                       mesure.textlength(ligne(g)[0], font=police(32, True)),
                       mesure.textlength(ligne(g)[1], font=police(28)))) + ECART for g in GESTES}
    x_col = {g: MARGE_G + ECART + sum(larg[h] for h in GESTES[:j]) for j, g in enumerate(GESTES)}
    Wt = int(max(MARGE_G + ECART + sum(larg.values()), w_txt, MARGE_G + ECART + ph.width + ECART + gab.width + 60))
    pl = Image.new("RGB", (Wt, H), fond)
    dr = ImageDraw.Draw(pl)
    # rangée 1
    y = 30
    for t, gras in l1:
        dr.text((30, y), t, font=police(40 if gras else 32, gras), fill=NOIR if gras else ROUGE)
        y += 46 + (8 if gras else 0)
    x = MARGE_G + ECART
    for a in (ph, gab):
        pl.paste(a, (x, y + (h1 - a.height)))
        L = int(round(2 * px))
        yb = y + h1 + 12
        dr.rectangle((x + a.width - L - 10, yb + 34, x + a.width - 10, yb + 46), fill=NOIR)
        dr.text((x + a.width - L - 10, yb - 4), "2 cm", font=police(30, True), fill=NOIR)
        x += a.width + ECART
    # rangée 2
    y0 = H_R1 + 20
    for g in GESTES:
        dr.text((x_col[g], y0 + 30), TITRE[g], font=police(40, True), fill=NOIR)
        dr.text((x_col[g], y0 + 90), f"{NOM_VUE['face']}   |   {NOM_VUE['trois_quarts']}", font=police(28), fill=GRIS_T)
    y = y0 + H_TITRE + 60
    for g in GESTES:
        xx = x_col[g]
        t0, t1 = ligne(g)
        dr.text((xx, y), t0, font=police(32, True), fill=ROUGE)
        dr.text((xx, y + 42), t1, font=police(28), fill=GRIS_T)
        for v in VUES:
            n = f"{g}_{v}"
            a = im[n].copy()
            da = ImageDraw.Draw(a)
            Pn = I[n]["points_px"]
            for s0, s1 in (("C", "MCP"), ("MCP", "IP"), ("IP", "bout")):
                ellipse_segment(da, Pn[s0], Pn[s1], DEMI_LARGEUR_SEG_CM * px, C_SEG)
            for k, r_, c in (("C", RAYON_BASE_CM, C_BASE), ("cible", RAYON_CIBLE_CM, C_CIBLE)):
                if g == "poing" and k == "cible":
                    continue
                cx, cy = Pn[k]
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
    for nom, col in list(COUL.items()) + [("C -> MCP 2 (modèle)", ROUGE), ("index / doigt-gabarit", BLEU)]:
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
    print(f"écrit {sortie} ({pl.width} x {pl.height}), échelle photo {ech:.4f}")


if __name__ == "__main__":
    main()

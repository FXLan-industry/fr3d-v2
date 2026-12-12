"""FR3DV2-27 § 24 : longueur du pouce, éventail retenu sur la photo, auriculaire ENROULÉ, oppositions et pénétrations
(docs/FR3DV2-27-arche-palmaire-methode.md § 24). MESURE : B5 n'est pas modifié (éventail, MC1, pivot et arche installés
dans le processus, comme `mesure_eventail`) ; aucune butée, aucun seuil, aucune longueur touchés.

- § 24.1 longueurs : P1 + P2 du pouce, P2 + P3 de l'index (centre à centre, P2 / P3 jusqu'au bout du doigt), leur
  rapport, comparés aux chiffres de Tony ; et leurs longueurs PROJETÉES dans la vue de face des planches.
- § 24.3 poing (panneaux 2 à 4) : index, majeur, annulaire repliés en entier (MCP / IPP / IPD à leurs cibles 90 / 100 /
  70), pouce au repos ; l'auriculaire replié à sa MCP seule (définition du § 22.4) ou EN ENTIER ; pénétrations en cm.
- § 24.3 recouvrement de l'auriculaire (`pivot_mobile.recouvrement_auriculaire`) sur la plage IPP 0-100° × IPD 0-70°
  (pas de 10°), MCP à 90°, pouce de l'opposition vers l'auriculaire.
- § 24.4 oppositions (index / annulaire / auriculaire) aux trois longueurs (`mesure_eventail.tache`), avant (k 10°) et
  après (k retenu), plus la pose des photos (MCP seule avant, enroulé après) : pénétrations paire par paire, sans
  correction.

    python -m fr3d.checks.mesure_pouce_enroule [--processus N]
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import arche_flexion as A
from fr3d.checks import eventail as E
from fr3d.checks import eventail_photo as EP
from fr3d.checks import mesure_eventail as ME
from fr3d.checks import pivot_mobile as PM

RACINE = Path(__file__).resolve().parents[2]
SORTIE = RACINE / "fr3d/articulations/mesures_pouce_enroule.json"

# § 24.1 : chiffres de Tony (sa main, mesurés sur la peau, message du 11/12/2026)
TONY_POUCE_P1_P2_CM = (5.0, 5.5)
TONY_INDEX_P2_P3_CM = (4.0, 4.5)
RAPPORT_TONY = (sum(TONY_POUCE_P1_P2_CM) / 2) / (sum(TONY_INDEX_P2_P3_CM) / 2)   # 5,25 / 4,25 = 1,235

PLEIN = {"mcp": B5.CIBLES_FLEXION["mcp"], "ipp": B5.CIBLES_FLEXION["ipp"], "ipd": B5.CIBLES_FLEXION["ipd"]}
MCP_SEULE = {"mcp": B5.CIBLES_FLEXION["mcp"], "ipp": 0.0, "ipd": 0.0}
IPP_PLAGE = tuple(float(x) for x in range(0, 101, 10))
IPD_PLAGE = tuple(float(x) for x in range(0, 71, 10))
LONGUEURS = (0.9, 1.0, 1.1)


def modeles() -> dict:
    """Avant (§ 23, dd315a6) et après (§ 24 : k retenu), avec les bornes de sensibilité de l'après (± écart sujets)."""
    k = E.K_RETENU_DEG
    return {"avant": E.K_AVANT_DEG, "apres": k, "apres_bas": round(k - E.K_ECART_SUJETS_DEG, 2),
            "apres_haut": round(k + E.K_ECART_SUJETS_DEG, 2)}


def longueurs(p: B5.Parametres = B5.PARAMS) -> dict:
    P, I = p.longueurs("pouce"), p.longueurs("index")
    pouce, index = P[1] + P[2], I[2] + I[3]
    r = pouce / index
    return {"pouce_p1_cm": round(P[1], 4), "pouce_p2_cm": round(P[2], 4), "pouce_p1_p2_cm": round(pouce, 4),
            "index_p2_cm": round(I[2], 4), "index_p3_cm": round(I[3], 4), "index_p2_p3_cm": round(index, 4),
            "rapport_b5": round(r, 4), "rapport_tony": round(RAPPORT_TONY, 4),
            "ecart_rapport_pct": round(100.0 * (r / RAPPORT_TONY - 1.0), 1),
            "difference_b5_cm": round(pouce - index, 3), "difference_tony_cm": round(5.25 - 4.25, 3),
            "longueur_main_cm": p.longueur_main,
            "source": "b5_main.SEGMENTS_BUCHHOLZ (Buchholz, Armstrong & Goldstein 1992, Ergonomics 35(3):261-273, "
                      "coefficients de longueur, centre à centre, phalange distale jusqu'au bout du doigt ; ligne du "
                      "pouce : Cao 2021 tableau 2 depuis FR3DV2-27 § 30, « Cao 2021 + mesure photo Tony, pouce collé ») × "
                      "Parametres.longueur_main (18,1831 cm, longueur_main_p1.json) ; facteur du doigt entier = 1 "
                      "pour le pouce et l'index (seul l'auriculaire a 1,078172)",
            "rapport_buchholz": round((B5.SEGMENTS_BUCHHOLZ["pouce"][1] + B5.SEGMENTS_BUCHHOLZ["pouce"][2])
                                      / (B5.SEGMENTS_BUCHHOLZ["index"][2] + B5.SEGMENTS_BUCHHOLZ["index"][3]), 4)}


def longueurs_projetees(pose: dict, p: B5.Parametres) -> dict:
    """P1 + P2 du pouce et P2 + P3 de l'index PROJETÉS sur le plan de la vue de face (u, v), avec ce qui est installé."""
    T = B5.transformations(pose, p, "L")
    cp, ci = B5.centres_pouce(p), B5.centres_doigt("index", p)
    pouce = [PM.uvw(T["pouce_mc"].point(cp["pouce_mcp"])), PM.uvw(T["pouce_p1"].point(cp["pouce_ip"])),
             PM.uvw(T["pouce_p2"].point(cp["bout"]))]
    index = [PM.uvw(T["index_p1"].point(ci["ipp"])), PM.uvw(T["index_p2"].point(ci["ipd"])),
             PM.uvw(T["index_p3"].point(ci["bout"]))]

    def lg(pts, plan):
        return sum(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 + (plan * (b[2] - a[2])) ** 2) ** 0.5
                   for a, b in zip(pts, pts[1:]))
    return {"pouce_p1_p2_projete_face_cm": round(lg(pouce, 0.0), 3), "index_p2_p3_projete_face_cm": round(lg(index, 0.0), 3),
            "pouce_p1_p2_3d_cm": round(lg(pouce, 1.0), 3), "index_p2_p3_3d_cm": round(lg(index, 1.0), 3)}


def _court(x: dict) -> dict:
    return {"paire": x["paire"].replace("FR2_sq_main_", "").replace(".L", ""), "penetration_cm": x["penetration_cm"]}


def penetrations(pose: dict, k: float, p: B5.Parametres, longueur: float = 1.0) -> dict:
    arche = A.configurations()[ME.ARCHE]
    E.installer(k, ME.amplitude_figee(longueur), arche)
    try:
        paires, n = E.interpenetrations(E.pieces_posees(pose, arche, p))
    finally:
        E.desinstaller()
    return {"paires": [_court(x) for x in paires], "paires_controlees": n}


def pose_poing(auriculaire: dict) -> dict:
    return {"doigts": {**{d: dict(PLEIN) for d in ("index", "majeur", "annulaire")}, "auriculaire": dict(auriculaire)}}


def croisement_annulaire_auriculaire(paires: list) -> float:
    """La plus grande pénétration (cm) entre une pièce de l'annulaire et une pièce de l'auriculaire (0 si aucune)."""
    return max([x["penetration_cm"] for x in paires
                if "annulaire_" in x["paire"] and "auriculaire_" in x["paire"]] or [0.0])


def poing(k: float, auriculaire: dict, p: B5.Parametres) -> dict:
    r = penetrations(pose_poing(auriculaire), k, p)
    r["croisement_annulaire_auriculaire_cm"] = croisement_annulaire_auriculaire(r["paires"])
    return r


def recouvrement_plage(s: dict, k: float, p: B5.Parametres) -> dict:
    E.installer(k, ME.amplitude_figee(1.0), A.configurations()[ME.ARCHE])
    try:
        grille = {f"ipp{a:g}_ipd{b:g}": PM.recouvrement_auriculaire(ME.pose_de(s), p, PLEIN["mcp"], a, b)
                  for a in IPP_PLAGE for b in IPD_PLAGE}
    finally:
        E.desinstaller()
    rec = {c: g["recouvrement_cm"] for c, g in grille.items()}
    cmin, cmax = min(rec, key=lambda c: (rec[c], c)), max(rec, key=lambda c: (rec[c], c))
    return {"mcp_deg": PLEIN["mcp"], "ipp_plage_deg": IPP_PLAGE, "ipd_plage_deg": IPD_PLAGE,
            "recouvrement_cm": rec, "superpose_cm": {c: g["superpose_cm"] for c, g in grille.items()},
            "min": {"recouvrement_cm": rec[cmin], "pose": cmin}, "max": {"recouvrement_cm": rec[cmax], "pose": cmax},
            "poses_au_max": sorted(c for c in rec if rec[c] == rec[cmax])}


def tache(arg):
    nom, k, doigt, longueur = arg
    t0 = time.time()
    _, r = ME.tache((k, E.MC1_RETENU_DEG, doigt, longueur))
    p = ME._p(longueur, E.MC1_RETENU_DEG)
    s = {**r, "doigt": doigt}
    pose = ME.pose_de(s)
    E.installer(k, ME.amplitude_figee(longueur), A.configurations()[ME.ARCHE])
    try:
        r["longueurs_projetees"] = longueurs_projetees(pose, p)
    finally:
        E.desinstaller()
    r["interpenetrations"] = [_court(x) for x in r["interpenetrations"]]
    if doigt == "auriculaire":
        aur = MCP_SEULE if nom == "avant" else PLEIN
        r["pose_photos"] = {"auriculaire": aur,
                            **penetrations(PM.pose_photos(pose, aur["mcp"], aur["ipp"], aur["ipd"]), k, p, longueur)}
        if longueur == 1.0:
            r["recouvrement_plage"] = recouvrement_plage(s, k, p)
    if doigt == "index" and longueur == 1.0:
        r["poing"] = {"mcp_seule": poing(k, MCP_SEULE, p), "entier": poing(k, PLEIN, p)}
    r["duree_s"] = round(time.time() - t0, 1)
    return (nom, doigt, longueur), r


def taches() -> list:
    out = []
    for nom, k in modeles().items():
        for x in (LONGUEURS if nom in ("avant", "apres") else (1.0,)):
            out += [(nom, k, d, x) for d in ME.DOIGTS]
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv
    n = int(a[a.index("--processus") + 1]) if "--processus" in a else 8
    t0 = time.time()
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=RACINE, capture_output=True, text=True).stdout.strip()
    out = {"ticket": "FR3DV2-27", "section": "docs/FR3DV2-27-arche-palmaire-methode.md § 24", "commit": sha,
           "nature": "mesure : B5 n'est pas modifié (éventail, MC1, pivot et arche installés dans le processus) ; "
                     "aucune butée, aucun seuil, aucune longueur touchés ; pénétrations rapportées sans correction",
           "longueurs": longueurs(), "photo": EP.resultat(),
           "eventail": {"k_retenu_deg": E.K_RETENU_DEG, "statut": E.STATUT_K_RETENU, "k_avant_deg": E.K_AVANT_DEG,
                        "k_photo_deg": E.K_PHOTO_DEG, "k_jeu_deg": {"A": E.K_CENTRAL_DEG, "B": E.K_BORNE_BASSE_DEG,
                                                                     "ecart_sujets": E.K_ECART_SUJETS_DEG},
                        "modeles": modeles(), "mc1_deg": E.MC1_RETENU_DEG},
           "resultats": {}}
    with Pool(n) as pool:
        for (nom, d, x), r in pool.imap_unordered(tache, taches()):
            out["resultats"].setdefault(nom, {}).setdefault(f"x{x:g}", {})[d] = r
            print(nom, d, x, r["exacte"], r["residu_cm"], [(i["paire"], i["penetration_cm"]) for i in
                                                           r["interpenetrations"]], r["duree_s"], flush=True)
    out["duree_s"] = round(time.time() - t0, 1)
    SORTIE.write_text(json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"écrit {SORTIE} ({out['duree_s']} s)")


if __name__ == "__main__":
    main()

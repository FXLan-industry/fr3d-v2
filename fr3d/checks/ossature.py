"""Ossature montée par chaque scène, symétrie miroir des mesures, ligne de base (FR3DV2-4 étape 8, PR A).

Trois contrôles, en Python pur (sans Blender) :

1. **Ce que la scène a monté** (`ossature.main`, `ossature.droite`) : chaque artefact de scène écrit la main qu'il a
   effectivement montée (relevée sur les noms des éléments, `main_montee`) et la façon dont le côté droit de Dummy 13 est
   posé (`copie` ou `miroir`). Le build compare à `SCENES`, la table de ce que chaque scène DOIT monter aujourd'hui : un
   artefact produit avant le champ (avant 5c91e7a), une scène rejouée avec l'ancienne main, ou pas rejouée du tout
   après un changement de la table, est rouge. Une scène historique est gelée : son artefact est contrôlé par son
   empreinte sha256, pas par une relecture.
2. **Symétrie miroir** (`ecarts_symetrie`) : pour un module dont le côté droit est le miroir exact du gauche, chaque
   mesure gauche est comparée à la droite, feuille par feuille (noms de pièces .L <-> .R compris). Tolérance de calcul :
   `TOLERANCE_SYMETRIE_CM` — un float32 a un pas de 1,5e-5 cm à 160 cm du sol, l'artefact arrondit à 1e-4 cm ; deux
   calculs miroirs exacts peuvent donc différer d'un quantum d'arrondi, jamais de deux. Pas zéro absolu (leçon de B3).
3. **Ligne de base** (`ecarts_ligne_de_base`) : les artefacts tels qu'ils étaient à `LIGNE_DE_BASE` (copies dans
   `fr3d/ligne_de_base/<sha>/`) ; un artefact courant ne s'en écarte que par les chemins déclarés (`AJOUTS` : champs
   nouveaux qui ne mesurent rien ; `DELTAS_DECLARES` : chiffres qui bougent, avec leur valeur avant, après et la cause).
"""
from __future__ import annotations

import fnmatch
import hashlib
import json
import math
from pathlib import Path

DROITE = ("copie", "miroir")
MAINS = ("dummy13", "b5", "aucune")
LIGNE_DE_BASE = "5c91e7a"
DOSSIER_LIGNE_DE_BASE = f"fr3d/ligne_de_base/{LIGNE_DE_BASE}"
# FR3DV2-26 : la ligne de base de mesures_b5.json passe à b1ea430 (scène des mains rejouée avec la CMC en selle, partage
# 27 / 18°). Les écarts 5c91e7a -> b1ea430 sont écrits dans le message de b1ea430 (l'annulaire droit de la PR A, déclaré
# contre 5c91e7a, est désormais DANS la base : DELTAS_DECLARES_5C91E7A, contrôlé entre les deux copies) ; 5c91e7a reste
# la ligne de base des autres artefacts (leur « avant », main de Dummy 13, s'y compare) et reste dans l'historique
# (copies fr3d/ligne_de_base/5c91e7a/, contrôlées). Une base par artefact : `ligne_de_base(chemin)`.
LIGNES_DE_BASE = {"fr3d/articulations/mesures_b5.json": "35fc4fd"}
# FR3DV2-27, CI « build-sans-blender » (clôture) : 35fc4fd = la scène des mains rejouée avec les paramètres de B5 de la
# clôture (butées de CMC 35 / 18, cmc[0] 2,6 -> 2,0, neutre du pouce 37,6 / 23,8 -> 31,7 / 22,3°, orientation axiale
# 19,1 -> 21,0°) ; c3d76d1 devient une base HISTORIQUE (copie toujours contrôlée). Écarts c3d76d1 -> 35fc4fd (message
# de 35fc4fd) : 90 feuilles — les 6 paramètres, la pince, les dégagements MCP / IP du pouce, deux caméras, le poignet B4
# en flexion (main / corps 14,9758 -> 15,4153 cm) et le jeu main–cuisse au repos (5,1487 -> 5,1991 cm) ; aucun angle de
# butée, aucun dégagement des doigts longs, contacts attendus inchangés.
# FR3DV2-27 § 28.7 (artefacts périmés) : c3d76d1 = la scène des mains rejouée après b6c5aeb (abduction de CMC 43°),
# c4d68b8 (paume en trois zones) et c46c06b (MC5 os de B5) ; a8803ad devient une base HISTORIQUE (copie toujours
# contrôlée). Écarts a8803ad -> c3d76d1 (message de c3d76d1) : 135 feuilles — paramètres de B5, exclusions (15 -> 16),
# pince (celle du solveur, abduction de CMC 20 -> 38°), objets et cadres des pièces de paume nouvelles, nom de la paume
# dans une paire du poignet, et la cible « main » de la flexion MCP de l'annulaire (1,1945 -> 1,0167 cm : la joue de la
# MCP 5, désormais sur auriculaire_mc, n'est plus exclue) ; aucun angle de butée, aucun dégagement, aucun contact.
# FR3DV2-27 § 18.1 (partage 25 / 17°, règle stricte sans loi) : a8803ad = la scène des mains rejouée avec l'abduction de
# CMC 25° et l'adduction 17° ; 15adb47 devient une base HISTORIQUE (copie toujours contrôlée). Écarts 15adb47 -> a8803ad
# (message de a8803ad, doc § 18.1) : 30 feuilles, les butées de CMC du pouce (paramètres) et la pose de pince (abduction
# de CMC 22 -> 20°, flexion de CMC 8,413 -> 11,236°, face à face 84,88 -> 87,20°) ; aucune butée de charnière, aucun
# dégagement, aucun contact, aucun jeu.
# FR3DV2-27 § 16.6 (axes de Crisco dans B5, plus de loi de couplage) : 15adb47 = la scène des mains rejouée sur les axes
# de Crisco 2015 ; 0abc217 devient une base HISTORIQUE (copie toujours contrôlée). Écarts 0abc217 -> 15adb47 (message de
# 15adb47, doc § 16.6) : les paramètres de B5 (axes, borne, loi retirée, adduction 18 -> 15) et la pose de pince
# (flexion de CMC 16,123 -> 8,413°, face à face 84,64 -> 84,88°) ; aucune butée, aucun dégagement, aucun jeu.
# FR3DV2-30, jeu minimal 0,03 cm (§ 18) : 0abc217 = la scène des mains rejouée avec les retraits locaux sur la pièce
# mobile (méplats sur P1 / P2, Parametres.retraits_phalanges ; alésage des six charnières à l'échelle) ; b79bae5 devient
# une base HISTORIQUE (copie toujours contrôlée). Écarts b79bae5 -> 0abc217 (message de 0abc217, doc § 18.6) : aucun
# angle de butée ; dégagements en hausse aux charnières touchées, dont le segment voisin de l'IPP de l'auriculaire en
# flexion 0,0081 -> 0,03 cm.
# FR3DV2-30, charnière distale compacte (§§ 16-17) : b79bae5 = la scène des mains rejouée avec la charnière compacte sur
# les quatre IPD et l'IPP de l'auriculaire (Parametres.charnieres_compactes) ; 73a3f24 devient une base HISTORIQUE
# (copie toujours contrôlée). Écarts 73a3f24 -> b79bae5 (message de b79bae5, doc § 17.6) : les 10 butées de flexion de
# la famille LUES 70,688 -> 70,5° et 100,688 -> 100,5° (butées dessinées inchangées), le dégagement au segment voisin
# en baisse à ces charnières (dont 0,0081 cm à l'IPP de l'auriculaire, point surveillé), le reste en hausse.
# FR3DV2-30, mise à l'échelle des charnières (étapes 1 à 5) : 73a3f24 = la scène des mains rejouée sans la réduction
# dans les axes (abandonnée, § 14.8) et avec Parametres.echelles_charnieres (IPP index / majeur / annulaire, IP du pouce,
# MCP annulaire et auriculaire, docs/FR3DV2-30-sections-charnieres.md § 15) ; 3c04730 devient une base HISTORIQUE (copie
# toujours contrôlée). Écarts 3c04730 -> 73a3f24 écrits dans le message de 73a3f24 : jeux en hausse seulement, aucun
# angle de butée.
# FR3DV2-30, point 2 : 3c04730 = la scène des mains rejouée avec la réduction dans les axes des IPP et de l'IP du pouce
# (Parametres.reductions_axes, docs/FR3DV2-30-sections-charnieres.md § 14) ; 6ff8e2f devient une base HISTORIQUE (copie
# toujours contrôlée). Les écarts 6ff8e2f -> 3c04730 sont écrits dans le message de 3c04730 et au § 14.5 (jeux en hausse
# seulement, aucun angle de butée).
# FR3DV2-30 révision 2 : 6ff8e2f = la scène des mains rejouée avec le congé des joues (Parametres.conges_joues,
# docs/FR3DV2-30-sections-charnieres.md § 8.5) ; 72ccf42 devient une base HISTORIQUE (copie toujours contrôlée). Les
# écarts 72ccf42 -> 6ff8e2f sont écrits dans le message de 6ff8e2f (jeux en hausse seulement).
# FR3DV2-29 passe 2 : 72ccf42 = la scène des mains rejouée avec P1 et l'auriculaire (b1ea430 avant) (docs/FR3DV2-29-longueurs-phalanges.md § 10) : la ligne de base de mesures_b5.json passe à la scène
# rejouée avec P1 et la correction de l'auriculaire (longueurs de B5 changées). b1ea430 reste une base HISTORIQUE :
# sa copie est toujours contrôlée (sha256), et c'est entre 5c91e7a et b1ea430 que l'annulaire droit de la PR A est entré
# dans la base (DELTAS_DECLARES_5C91E7A, contrôlé entre ces deux copies, plus contre la base courante).
BASE_ANNULAIRE_5C91E7A = "b1ea430"
BASES_HISTORIQUES = (BASE_ANNULAIRE_5C91E7A, "72ccf42", "6ff8e2f", "3c04730", "73a3f24", "b79bae5", "0abc217",
                     "15adb47", "a8803ad", "c3d76d1")
TOLERANCE_SYMETRIE_CM = 2e-4


def ligne_de_base(chemin: str) -> str:
    """Le SHA de la ligne de base d'un artefact : LIGNES_DE_BASE s'il y figure, LIGNE_DE_BASE sinon."""
    return LIGNES_DE_BASE.get(chemin, LIGNE_DE_BASE)


def dossier_ligne_de_base(chemin: str) -> str:
    """Le dossier (relatif au dépôt) des copies de la ligne de base d'un artefact."""
    return f"fr3d/ligne_de_base/{ligne_de_base(chemin)}"

# Ce que chaque scène monte AUJOURD'HUI. PR B de l'étape 8 : les quatre scènes vivantes qui montaient la main de Dummy 13
# montent B5, côté droit en miroir (docs/FR3DV2-4-etape8-pr-b.md § 1) ; les deux scènes historiques ne bougent pas.
SCENES = {
    "fr3d/articulations/mesures_b3_coude.json": {
        "script": "fr3d/blender/scene_coude.py", "main": "dummy13", "droite": "copie", "statut": "historique"},
    "fr3d/exploration/mesures_longueurs.json": {
        "script": "fr3d/blender/scene_longueurs.py", "main": "dummy13", "droite": "copie", "statut": "historique"},
    "fr3d/articulations/mesures_b2_b4.json": {
        "script": "fr3d/blender/scene_epaule_poignet.py", "main": "b5", "droite": "miroir", "statut": "vivante"},
    "fr3d/articulations/mesures_a1_a4.json": {
        "script": "fr3d/blender/scene_colonne_cou.py", "main": "b5", "droite": "miroir", "statut": "vivante"},
    "fr3d/articulations/mesures_c1_c3.json": {
        "script": "fr3d/blender/scene_jambes.py", "main": "b5", "droite": "miroir", "statut": "vivante"},
    "fr3d/articulations/mesures_c4.json": {
        "script": "fr3d/blender/scene_orteils.py", "main": "b5", "droite": "miroir", "statut": "vivante"},
    "fr3d/articulations/mesures_b5.json": {
        "script": "fr3d/blender/scene_mains.py", "main": "b5", "droite": "miroir", "statut": "vivante"},
}

# --------------------------------------------------------------------------------------------- avant / après (PR B)
# Chaque scène remontée mesure, DANS LE MÊME PASSAGE, trois ossatures qui ne diffèrent que d'une chose à la fois :
#   avant   = main de Dummy 13, côté droit en copie (l'état de la ligne de base 5c91e7a) ;
#   main_b5 = B5 à la place de la main de Dummy 13, côté droit toujours en copie (seule la main change) ;
#   apres   = B5, côté droit en miroir (seul le côté droit change) — l'état publié.
# Un chiffre qui bouge porte donc sa cause, MESURÉE : la main (avant -> main_b5), le miroir (main_b5 -> apres) ; s'il
# bouge aux deux pas, les deux parts dépendent de l'ordre des pas : la cause est « indéterminée », valeurs écrites.
CONFIGURATIONS = (("avant", "dummy13", "copie"), ("main_b5", "b5", "copie"), ("apres", "b5", "miroir"))
CAUSES = {
    "main": "code — B5 remplace la main de Dummy 13 (seule la main change entre « avant » et « main_b5 »)",
    "miroir": "code — le côté droit de Dummy 13 posé en miroir du gauche au lieu d'une copie tournée (la figurine "
              "imprime deux fois la même pièce, non symétrique dans son épaisseur : PR A, § 3)",
    "indéterminée": "le chiffre bouge aux deux pas (main puis miroir) : les deux parts dépendent de l'ordre, la cause "
                    "n'est pas départagée",
}
# Sections mesurées de chaque artefact (celles qui dépendent de l'ossature montée) ; les autres sont calculées une fois.
SECTIONS_MESUREES = {
    "fr3d/articulations/mesures_a1_a4.json": ("repos", "colonne", "cou", "epaule_rotation_interne",
                                              "epaule_rotation_externe", "epaule_membre_tete"),
    "fr3d/articulations/mesures_b2_b4.json": ("repos", "epaule", "poignet", "b3_dans_la_scene"),
    "fr3d/articulations/mesures_c1_c3.json": ("repos", "butees", "poses_fonctionnelles", "degagement"),
    "fr3d/articulations/mesures_c4.json": ("repos", "butees", "poses", "degagement", "sol"),
}
ABSENT = "<absent>"


def normaliser(x):
    """Ce que l'artefact écrira (tuples -> listes, flottants numpy -> float) : les comparaisons portent sur ça."""
    return json.loads(json.dumps(x, ensure_ascii=False, default=float))


def cote_du_chemin(chemin: str) -> str | None:
    parts = chemin.split("/")
    return "L" if "L" in parts else ("R" if "R" in parts else None)


def deltas_avant_apres(par_config: dict) -> dict:
    """par_config : {"avant": sections, "main_b5": sections, "apres": sections} (sections = {nom: sous-arbre}).
    Renvoie {chemin: delta} pour chaque feuille qui diffère entre deux configurations, avec sa cause mesurée."""
    f = {k: dict(_feuilles(normaliser(v))) for k, v in par_config.items()}
    out = {}
    for c in sorted(set().union(*f.values()), key=lambda c: tuple(map(str, c))):
        a, m, p = (f[k].get(c, ABSENT) for k in ("avant", "main_b5", "apres"))
        if a == m == p:
            continue
        cause = "main" if (a != m and m == p) else ("miroir" if (a == m and m != p) else "indéterminée")
        d = {"avant": a, "main_b5": m, "apres": p, "cause": cause, "cote": cote_du_chemin(_chemin(c))}
        num = all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in (a, m, p))
        if num:
            d.update({"part_main": round(m - a, 6), "part_miroir": round(p - m, 6), "total": round(p - a, 6)})
        out[_chemin(c)] = d
    return out


def section_avant_apres(par_config: dict, erreurs_par_config: dict) -> dict:
    deltas = deltas_avant_apres(par_config)
    n = sum(1 for _ in _feuilles(normaliser(par_config["apres"])))
    par_cause = {k: sum(1 for d in deltas.values() if d["cause"] == k) for k in CAUSES}
    return {"configurations": {nom: {"main": m, "droite": d} for nom, m, d in CONFIGURATIONS},
            "protocole": "même passage, mêmes poses, mêmes butées ; une seule chose change d'une configuration à la "
                         "suivante (main, puis côté droit) ; les sections publiées sont celles de « apres »",
            "causes": CAUSES, "feuilles_apres": n, "par_cause": par_cause,
            "erreurs_par_configuration": erreurs_par_config, "deltas": deltas}


def controle_avant_apres(chemin: str, base: dict, art: dict, ajouts=()) -> tuple[list[str], list[str]]:
    """L'avant reproduit la ligne de base (chaque feuille de « avant » qui bouge = la copie 5c91e7a) ; chaque delta est
    cohérent (cause = règle des trois configurations, parts qui se somment) ; l'après est l'artefact publié.
    `ajouts` : motifs des mesures nouvelles depuis la ligne de base (AJOUTS_PAR_ARTEFACT, passe du pied : poses
    talonnées) — absentes de la copie 5c91e7a, leur « avant » ne peut pas s'y comparer ; cause et parts restent
    contrôlées."""
    aa = art.get("avant_apres")
    if aa is None:
        return [], [f"{chemin} : section avant_apres absente (scène non rejouée en PR B)"]
    fb, fa = dict(_feuilles(base)), dict(_feuilles(art))
    lignes, err = [], []
    for s, d in sorted(aa["deltas"].items()):
        c = tuple(int(x) if x.isdigit() else x for x in s.split("/"))
        vb = fb.get(c, ABSENT)
        nouvelle = vb == ABSENT and any(fnmatch.fnmatchcase(s, x) or fnmatch.fnmatchcase(s, x + "/*") for x in ajouts)
        if vb != d["avant"] and not nouvelle:
            err.append(f"{chemin} : {s} : « avant » {d['avant']!r} ≠ ligne de base {vb!r} (l'avant ne reproduit pas)")
        if fa.get(c, ABSENT) != d["apres"]:
            err.append(f"{chemin} : {s} : « apres » {d['apres']!r} ≠ artefact publié {fa.get(c, ABSENT)!r}")
        a, m, p = d["avant"], d["main_b5"], d["apres"]
        attendue = "main" if (a != m and m == p) else ("miroir" if (a == m and m != p) else "indéterminée")
        if d["cause"] != attendue or d["cause"] not in CAUSES:
            err.append(f"{chemin} : {s} : cause « {d['cause']} », la règle donne « {attendue} »")
        if "total" in d and abs(d["part_main"] + d["part_miroir"] - d["total"]) > 2e-6:
            err.append(f"{chemin} : {s} : parts {d['part_main']} + {d['part_miroir']} ≠ {d['total']}")
    pc = {k: sum(1 for d in aa["deltas"].values() if d["cause"] == k) for k in CAUSES}
    lignes.append(f"{chemin} : {aa['feuilles_apres']} feuilles mesurées, {len(aa['deltas'])} qui bougent — main "
                  f"{pc['main']}, miroir {pc['miroir']}, indéterminée {pc['indéterminée']}")
    return lignes, err


def valeur(art: dict, chemin: str):
    x = art
    for k in chemin.split("/"):
        x = x[int(k)] if isinstance(x, list) else x.get(k) if isinstance(x, dict) else None
    return x


def avant_apres_de(art: dict, chemin: str) -> tuple:
    """(avant, après, cause) d'une mesure publiée : la table avant_apres si elle a bougé, sinon inchangée."""
    d = (art.get("avant_apres") or {}).get("deltas", {}).get(chemin)
    if d is None:
        v = valeur(art, chemin)
        return v, v, "inchangé"
    return d["avant"], d["apres"], d["cause"]


# --------------------------------------------------------------------------------------------- asymétrie résiduelle
def _pair_de(arbre: dict, c: tuple):
    """La paire de pièces associée à une feuille numérique (clé sœur « paire », « segment_paire », « piece »,
    « premiere_collision_paire », ou la même feuille sous « paires_les_plus_proches »)."""
    if not c:
        return None
    parent = arbre
    for k in c[:-1]:
        parent = parent.get(k) if isinstance(parent, dict) else None
    if not isinstance(parent, dict):
        return None
    f = str(c[-1])
    if f.startswith("segment") and "segment_paire" in parent:
        return parent["segment_paire"]
    if f.startswith("premiere_collision") and "premiere_collision_paire" in parent:
        return parent["premiere_collision_paire"]
    for k in ("paire", "piece"):
        if k in parent and isinstance(parent[k], str):
            return parent[k]
    if "distances_cm" in c:
        i = c.index("distances_cm")
        x = arbre
        for k in c[:i] + ("paires_les_plus_proches",) + c[i + 1:]:
            x = x.get(k) if isinstance(x, dict) else None
        return x if isinstance(x, str) else None
    return None


def paires_cotes(chemin: str, art: dict) -> list[tuple[str, tuple, tuple]]:
    """(nom, chemin G, chemin D) des sous-arbres comparés gauche / droite dans l'artefact publié ; une pose
    fonctionnelle asymétrique par construction (fente : G devant, D derrière) n'est pas comparée ; les mouvements du
    tronc « _gauche » / « _droite » se comparent entre eux."""
    out = []
    racines = {"fr3d/articulations/mesures_a1_a4.json": ("epaule_rotation_interne", "epaule_rotation_externe",
                                                         "epaule_membre_tete"),
               "fr3d/articulations/mesures_b2_b4.json": ("repos", "epaule", "poignet", "b3_dans_la_scene")}
    for s in racines.get(chemin, ()):
        out.append((s, (s, "L"), (s, "R")))
    if chemin == "fr3d/articulations/mesures_a1_a4.json":
        for s in ("colonne", "cou"):
            for mv in sorted(art.get(s, {})):
                if mv.endswith("_gauche"):
                    out.append((f"{s}/{mv[:-7]}", (s, mv), (s, mv[:-7] + "_droite")))
    if chemin in ("fr3d/articulations/mesures_c1_c3.json", "fr3d/articulations/mesures_c4.json"):
        for s in ("butees", "degagement"):
            for mod in sorted(art.get(s, {})):
                out.append((f"{s}/{mod}", (s, mod, "L"), (s, mod, "R")))
        poses = "poses_fonctionnelles" if chemin.endswith("c1_c3.json") else "poses"
        for nom, r in sorted(art.get(poses, {}).items()):
            j = r.get("jambes", {})
            if normaliser(j.get("L")) == normaliser(j.get("R")):
                out.append((f"{poses}/{nom}", (poses, nom, "par_jambe", "L"), (poses, nom, "par_jambe", "R")))
    return out


def asymetrie_residuelle(chemin: str, art: dict, tolerance: float = TOLERANCE_SYMETRIE_CM) -> list[dict]:
    """Chaque mesure gauche / droite qui diffère encore APRÈS le miroir (au-delà de la tolérance de calcul). Toutes les
    pièces latérales sont alors des miroirs exacts (B5, modules, Dummy 13 en miroir) : un écart ne peut venir que d'une
    pièce CENTRALE de Dummy 13 (torse, bassin, tête), sans miroir possible — cause « modèle » si la paire de l'un des
    deux côtés cite une pièce centrale ; sinon « indéterminée » (rien ne l'explique : à investiguer)."""
    out = []
    for nom, cg, cd in paires_cotes(chemin, art):
        g, d = art, art
        for k in cg:
            g = g.get(k) if isinstance(g, dict) else None
        for k in cd:
            d = d.get(k) if isinstance(d, dict) else None
        if g is None or d is None:
            continue
        for c, a, b in ecarts_symetrie(g, d, tolerance):
            if not (isinstance(a, (int, float)) and isinstance(b, (int, float))) or isinstance(a, bool):
                continue   # noms de paires : ils suivent les nombres (ex aequo compris)
            pg, pd = _pair_de(art, cg + c), _pair_de(art, cd + c)
            centrale = any(n.split(".")[0] in ("D13_chest", "D13_head", "D13_hips")
                           for p in (pg, pd) if p for n in p.split(" / "))
            out.append({"mesure": f"{nom}/{_chemin(c)}", "G": a, "D": b, "ecart": round(abs(a - b), 6),
                        "paire_G": pg, "paire_D": pd,
                        "cause": "modèle" if centrale else "indéterminée",
                        "explication": ("pièce centrale de Dummy 13 dans la paire (torse, bassin ou tête : pas de "
                                        "miroir possible, PR A § 3)") if centrale else
                                       "aucune pièce centrale dans les paires : écart non expliqué"})
    return out

# Raison écrite du gel (docs/FR3DV2-4-etape8-pr-a.md § 5).
HISTORIQUE = ("monte l'avant-bras et la main de Dummy 13 en un bloc rigide, sans B4, et prend le poignet sur le repère "
              "`cuvette` de la main de Dummy 13 : la réparer serait refaire scene_epaule_poignet. Gelée au SHA "
              f"{LIGNE_DE_BASE} ; ce qu'elle possédait encore (angle de port de B3, jeu main–hanche) est mesuré dans "
              "la scène pivot (scene_mains), l'ancre « B5 8 » lit toujours son artefact gelé.")


def main_montee(noms) -> str:
    """La main effectivement montée, d'après les noms des éléments de la scène : B5 (pièces FR2_sq_main_*), Dummy 13
    (D13_hand.*), ou aucune. Les deux à la fois est une erreur de montage."""
    noms = list(noms)
    b5 = any(n.startswith("FR2_sq_main_") for n in noms)
    d13 = any(n.startswith("D13_hand.") for n in noms)
    if b5 and d13:
        raise ValueError("deux mains montées : B5 et Dummy 13")
    return "b5" if b5 else ("dummy13" if d13 else "aucune")


def declaration(noms, droite: str = "copie", statut: str = "vivante") -> dict:
    """Le bloc que la scène ajoute à `ossature` dans son artefact."""
    if droite not in DROITE:
        raise ValueError(f"droite = {droite!r}")
    return {"main": main_montee(noms), "droite": droite, "statut_scene": statut}


def sha256(chemin: Path) -> str:
    """Empreinte du TEXTE de l'artefact, fins de ligne normalisées (\\n) : identique sous Windows (autocrlf) et en CI."""
    return hashlib.sha256(Path(chemin).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


# Empreinte des artefacts des scènes historiques, gelés (relus une dernière fois à l'étape 8 pour y écrire leur
# déclaration et la matrice de leurs caméras : aucun chiffre n'a bougé, contrôle de la ligne de base).
GELES = {
    "fr3d/articulations/mesures_b3_coude.json": "bf2fccb3c07b14c3848ec881d81eb27171cb379f0a6665f70d4a02e20eda6498",
    "fr3d/exploration/mesures_longueurs.json": "334de5601387c9a131898f1bf80bdcefcc484d061733e5dbcaa2b6367a9eb453",
}

# Champs ajoutés par l'étape 8 qui ne mesurent rien de nouveau sur l'ossature : déclaration de l'ossature montée,
# vue et matrice des caméras ; et, dans la scène pivot, ce que les scènes historiques possédaient encore.
AJOUTS = ("ossature/main", "ossature/droite", "ossature/statut_scene", "ossature/historique",
          "cameras/*/vue", "cameras/*/matrice_monde", "b3_scene_pivot",
          "avant_apres")   # PR B : la table des écarts mesurés dans le même passage (elle ne mesure rien d'autre)
# PR B : sections nouvelles d'un artefact (le dégagement étendu de A1, A4, B2, B3, B4 n'existait pas).
AJOUTS_PAR_ARTEFACT = {"fr3d/articulations/mesures_a1_a4.json": ("degagement",),
                       "fr3d/articulations/mesures_b2_b4.json": ("degagement",),
                       # passe du pied : les poses talonnées (4 et 5 cm) et, pour chaque état mesuré, la hauteur de
                       # l'assise du talon et de l'appui de l'avant-pied (deux points du sol liés au pied) — des
                       # mesures nouvelles, aucune ancienne ne change
                       "fr3d/articulations/mesures_c4.json": ("poses/talon_*", "sol/poses/talon_*",
                                                              "*/assise_talon_z", "*/appui_avant_z"),
                       # FR3DV2-30 (empreinte v3) : le jeu minimal devient un champ de Parametres (il était une constante
                       # de module) ; la scène des mains rejouée ne change AUCUNE mesure (une seule feuille de plus,
                       # celle-ci, comparée feuille à feuille à 0abc217 — doc § 20.2) : un champ nouveau, pas une
                       # bascule de la ligne de base
                       "fr3d/articulations/mesures_b5.json": ("parametres/B5/jeu_minimal_cm",)}
# FR3DV2-31 : les scènes qui montent B5 sans en consigner les paramètres écrivent désormais `parametres.B5` (l'empreinte,
# fr3d.checks.empreinte_b5) ; un champ nouveau qui ne mesure rien — les rejouer (FR3DV2-24) ne bascule pas la ligne de
# base. Le motif ne joue que pour une feuille ABSENTE de la ligne de base (ecarts_ligne_de_base).
for _a in ("fr3d/articulations/mesures_a1_a4.json", "fr3d/articulations/mesures_b2_b4.json",
           "fr3d/articulations/mesures_c1_c3.json", "fr3d/articulations/mesures_c4.json"):
    AJOUTS_PAR_ARTEFACT[_a] = AJOUTS_PAR_ARTEFACT.get(_a, ()) + ("parametres/B5",)
del _a
# Passe du pied : le cadre de chaque caméra de scène est calculé sur l'ossature (fr3d.render.cadrage.cadre_scene) et
# porte son bloc `cadre` (règle, points, débord des pièces provisoires) ; un champ nouveau, qui ne mesure rien.
AJOUTS = AJOUTS + ("cameras/*/cadre",)

# Le seul chiffre qui bouge dans la PR A (docs/FR3DV2-4-etape8-pr-a.md § 3) : l'annulaire droit en flexion MCP, mesuré
# contre la cuisse droite de Dummy 13, désormais miroir de la gauche dans la scène des mains.
CAUSE_ANNULAIRE = ("cuisse droite de Dummy 13 posée en copie de la gauche (même pièce, rotation propre), pas en miroir : "
                   "la pièce n'est pas symétrique dans son épaisseur (Hausdorff au miroir 0,3545 cm) ; scene_mains pose "
                   "désormais le côté droit en miroir (droite = « miroir »)")
CAUSE_TALON = ("passe du pied : la pose talonnée à 5 cm (mesure nouvelle, poses/talon_5cm) porte le bout des orteils à "
               "0,4679 cm du sol, plus bas que le bec de flexion à l'extension 61°, pied à plat (0,4714) : le point le "
               "plus bas de TOUTES les poses de la scène change, aucune mesure ancienne ne bouge ; toujours > 0")
# Écarts déclarés, chacun contre la ligne de base DE SON ARTEFACT (`ligne_de_base(chemin)`).
DELTAS_DECLARES = {
    "fr3d/articulations/mesures_c4.json": {
        "sol/point_bas_global/z_cm": (0.4714, 0.4679),
        "sol/point_bas_global/piece": ("FR2_sq_orteils_bec_flexion_laterale.L", "FR2_sq_orteils_bout.L"),
    },
}
# FR3DV2-26 : l'annulaire droit (PR A), déclaré contre 5c91e7a, est dans la ligne de base b1ea430 de mesures_b5.json ;
# il n'est plus un écart à constater. Gardé ici, et contrôlé entre les deux copies (5c91e7a -> b1ea430).
DELTAS_DECLARES_5C91E7A = {
    "fr3d/articulations/mesures_b5.json": {
        "butees/B5_main/R/annulaire_mcp_flexion/distance_cm": (0.2858, 0.3594),
        "butees/B5_main/R/annulaire_mcp_flexion/par_cible/corps/cm": (0.2858, 0.3594),
        "degagement/B5_main/R/annulaire_mcp_flexion/cm": (0.2858, 0.3594),
        "degagement/B5_main/R/annulaire_mcp_flexion/H": (0.00179, 0.00225),
    },
}

# Sections de mesures_b5.json comparées gauche / droite (contrôle de symétrie miroir).
SECTIONS_SYMETRIE_B5 = (("butees_modules_deg", "B5_main"), ("butees", "B5_main"), ("degagement", "B5_main"),
                        ("repos", "jeu_main_cuisse"), ("poignet_b4", "avant_dummy13"), ("poignet_b4", "apres_b5"),
                        ("poing",), ("pince",), ("exclusions",), ("b3_scene_pivot",))


def controle_symetrie_b5(art: dict, tolerance: float = TOLERANCE_SYMETRIE_CM) -> tuple[list[str], list[str]]:
    """(lignes, erreurs) : chaque section de mesures_b5.json, gauche contre droite."""
    lignes, err = [], []
    for nom, g, d in sections_cote(art, SECTIONS_SYMETRIE_B5):
        if g is None:
            err.append(f"{nom} : section absente ou sans côtés L / R")
            continue
        e = ecarts_symetrie(g, d, tolerance)
        # une paire nommée différente à gauche et à droite, à distance égale (comparée à part, ci-dessus), est un
        # EX AEQUO : deux pièces à la même distance, départagées par l'ordre de parcours (fr3d.blender.
        # scene_epaule_poignet.distance) — signalé, pas compté comme asymétrie ; la distance, elle, est contrôlée
        ex_aequo = [(c, a, b) for c, a, b in e if isinstance(a, str) and isinstance(b, str)
                    and any("paire" in str(k) for k in c)]
        e = [x for x in e if x not in ex_aequo]
        n = sum(1 for _ in _feuilles(g))
        lignes.append(f"{nom} : {n} mesures comparées, {len(e)} écart(s) > {tolerance} cm"
                      + (f", {len(ex_aequo)} paire(s) ex aequo" if ex_aequo else ""))
        lignes += [f"    ex aequo {nom}/{_chemin(c)} : G {a} / D {b} (même distance)" for c, a, b in ex_aequo]
        err += [f"{nom}/{_chemin(c)} : G {a} / D {b} (écart {abs(a - b):.4f})"
                if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool)
                else f"{nom}/{_chemin(c)} : G {a!r} / D {b!r}" for c, a, b in e]
    return lignes, err


def controle_ossature(chemin: str, art: dict, attendu: dict) -> list[str]:
    """Le champ `ossature.main` / `ossature.droite` de l'artefact contre ce que la scène doit monter aujourd'hui."""
    oss = (art or {}).get("ossature") or {}
    err = []
    for k in ("main", "droite"):
        if k not in oss:
            err.append(f"{chemin} : champ ossature.{k} absent (artefact produit avant {LIGNE_DE_BASE}, ou scène non "
                       f"rejouée) ; attendu « {attendu[k]} »")
        elif oss[k] != attendu[k]:
            err.append(f"{chemin} : ossature.{k} = « {oss[k]} », la scène doit monter « {attendu[k]} » : relancer "
                       f"{attendu['script']}")
    if oss.get("statut_scene", attendu["statut"]) != attendu["statut"]:
        err.append(f"{chemin} : scène « {oss.get('statut_scene')} », attendue « {attendu['statut']} »")
    return err


# --------------------------------------------------------------------------------------------- 2. symétrie miroir
def miroir_nom(s: str) -> str:
    """Nom de pièce ou paire avec les côtés échangés (.L <-> .R, en fin de mot)."""
    out, i = [], 0
    while i < len(s):
        if s[i] == "." and i + 1 < len(s) and s[i + 1] in "LR" and (i + 2 == len(s) or not s[i + 2].isalnum()):
            out.append("." + ("R" if s[i + 1] == "L" else "L"))
            i += 2
        else:
            out.append(s[i])
            i += 1
    return "".join(out)


def _feuilles(x, chemin=()):
    if isinstance(x, dict):
        for k in sorted(x):
            yield from _feuilles(x[k], chemin + (k,))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from _feuilles(v, chemin + (i,))
    else:
        yield chemin, x


def ecarts_symetrie(gauche, droite, tolerance: float = TOLERANCE_SYMETRIE_CM, ignorer=("sol",)) -> list[tuple]:
    """Compare deux sous-arbres de mesures (côté gauche, côté droit) feuille par feuille : nombres à `tolerance` près,
    chaînes au miroir près (.L <-> .R), même structure. Les clés de `ignorer` (le point bas global de la scène, qui ne
    dépend pas du côté) sont sautées. Renvoie [(chemin, gauche, droite)] des écarts."""
    fg = {c: v for c, v in _feuilles(gauche) if not set(c) & set(ignorer)}
    fd = {c: v for c, v in _feuilles(droite) if not set(c) & set(ignorer)}
    out = []
    for c in sorted(set(fg) | set(fd), key=lambda c: tuple(map(str, c))):
        a, b = fg.get(c, "<absent>"), fd.get(c, "<absent>")
        if isinstance(a, bool) or isinstance(b, bool) or a is None or b is None:
            if a != b:
                out.append((c, a, b))
        elif isinstance(a, (int, float)) and isinstance(b, (int, float)):
            if abs(a - b) > tolerance:
                out.append((c, a, b))
        elif isinstance(a, str) and isinstance(b, str):
            if miroir_nom(a) != b:
                out.append((c, a, b))
        elif a != b:
            out.append((c, a, b))
    return out


def sections_cote(art: dict, sections) -> list[tuple]:
    """[(nom de section, sous-arbre G, sous-arbre D)] : chaque section est un chemin vers un dict {L: …, R: …}."""
    out = []
    for chemin in sections:
        x = art
        for k in chemin:
            x = (x or {}).get(k)
        if isinstance(x, dict) and "L" in x and "R" in x:
            out.append(("/".join(chemin), x["L"], x["R"]))
        else:
            out.append(("/".join(chemin), None, None))
    return out


# --------------------------------------------------------------------------------------------- 3. ligne de base
def lire_json(chemin: Path):
    return json.loads(Path(chemin).read_text(encoding="utf-8"))


def copie_ligne_de_base(chemin: str) -> str:
    """Chemin (relatif au dépôt) de la copie d'un artefact à SA ligne de base : `fr3d/a/b.json` -> `…/fr3d__a__b.json`."""
    return f"{dossier_ligne_de_base(chemin)}/{chemin.replace('/', '__')}"


def sommes_ligne_de_base(racine: Path, sha: str) -> dict:
    """{chemin d'artefact: (sha256, nom de la copie)} lu dans fr3d/ligne_de_base/<sha>/SHA256SUMS ({} s'il manque)."""
    f = Path(racine) / "fr3d/ligne_de_base" / sha / "SHA256SUMS"
    out = {}
    if f.is_file():
        for ligne in f.read_text(encoding="utf-8").splitlines():
            h, nom, chemin, *_ = ligne.split()
            out[chemin] = (h, nom)
    return out


def _chemin(c) -> str:
    return "/".join(map(str, c))


# PR B : le cadrage des planches (échelle orthographique) suit les pièces de Dummy 13 montées — la main de Dummy 13
# retirée (B5 n'est pas une pièce de la figurine), le cadre se resserre. Ce n'est pas une mesure : il change, déclaré
# comme cadrage, compté à part, jamais mêlé aux chiffres.
CADRAGE = ("cameras/*/ortho_scale_cm",)
CAUSE_CADRAGE = ("cadrage des planches : en PR B, la caméra encadrait les pièces de Dummy 13 montées (sans la main de "
                 "Dummy 13, le cadre changeait : cause main) ; depuis la passe du pied, le cadre est calculé sur "
                 "l'ossature seule (fr3d.render.cadrage.cadre_scene : pièces FR2_*, sommet du crâne), jamais sur une "
                 "pièce D13_* — l'échelle suit (docs/FR3DV2-4-passe-pied.md § 4, vue par vue)")


def ecarts_ligne_de_base(avant: dict, apres: dict, ajouts=(), deltas=None, cadrage=()) -> dict:
    """Différences entre l'artefact de la ligne de base et l'artefact courant, feuille par feuille (nombres comparés
    exactement : c'est la même scène, les mêmes arrondis). `ajouts` : préfixes de chemins qui n'existaient pas (champs
    nouveaux, qui ne mesurent rien) ; `deltas` : {chemin: (avant, après)} déclarés. Renvoie {"non_declares": […],
    "declares": […], "ajouts": n}."""
    deltas = deltas or {}
    fa, fp = dict(_feuilles(avant)), dict(_feuilles(apres))
    nd, dec, n_aj, cad = [], [], 0, []
    for c in sorted(set(fa) | set(fp), key=lambda c: tuple(map(str, c))):
        s = _chemin(c)
        a, p = fa.get(c, "<absent>"), fp.get(c, "<absent>")
        if a == p or (isinstance(a, float) and isinstance(p, float) and math.isnan(a) and math.isnan(p)):
            continue
        if a == "<absent>" and any(fnmatch.fnmatchcase(s, x) or fnmatch.fnmatchcase(s, x + "/*") for x in ajouts):
            n_aj += 1
            continue
        if s in deltas and deltas[s] == (a, p):
            dec.append((s, a, p))
            continue
        if any(fnmatch.fnmatchcase(s, x) for x in cadrage) and isinstance(a, float) and isinstance(p, float):
            cad.append((s, a, p))
            continue
        nd.append((s, a, p))
    return {"non_declares": nd, "declares": dec, "ajouts": n_aj, "cadrage": cad}

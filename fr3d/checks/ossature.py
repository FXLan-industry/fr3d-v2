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
TOLERANCE_SYMETRIE_CM = 2e-4

# Ce que chaque scène monte AUJOURD'HUI. La PR B (remontée de B5) change `main` des scènes vivantes : leurs artefacts
# deviennent rouges tant qu'elles ne sont pas rejouées.
SCENES = {
    "fr3d/articulations/mesures_b3_coude.json": {
        "script": "fr3d/blender/scene_coude.py", "main": "dummy13", "droite": "copie", "statut": "historique"},
    "fr3d/exploration/mesures_longueurs.json": {
        "script": "fr3d/blender/scene_longueurs.py", "main": "dummy13", "droite": "copie", "statut": "historique"},
    "fr3d/articulations/mesures_b2_b4.json": {
        "script": "fr3d/blender/scene_epaule_poignet.py", "main": "dummy13", "droite": "copie", "statut": "vivante"},
    "fr3d/articulations/mesures_a1_a4.json": {
        "script": "fr3d/blender/scene_colonne_cou.py", "main": "dummy13", "droite": "copie", "statut": "vivante"},
    "fr3d/articulations/mesures_c1_c3.json": {
        "script": "fr3d/blender/scene_jambes.py", "main": "dummy13", "droite": "copie", "statut": "vivante"},
    "fr3d/articulations/mesures_c4.json": {
        "script": "fr3d/blender/scene_orteils.py", "main": "dummy13", "droite": "copie", "statut": "vivante"},
    "fr3d/articulations/mesures_b5.json": {
        "script": "fr3d/blender/scene_mains.py", "main": "b5", "droite": "miroir", "statut": "vivante"},
}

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
          "cameras/*/vue", "cameras/*/matrice_monde", "b3_scene_pivot")

# Le seul chiffre qui bouge dans la PR A (docs/FR3DV2-4-etape8-pr-a.md § 3) : l'annulaire droit en flexion MCP, mesuré
# contre la cuisse droite de Dummy 13, désormais miroir de la gauche dans la scène des mains.
CAUSE_ANNULAIRE = ("cuisse droite de Dummy 13 posée en copie de la gauche (même pièce, rotation propre), pas en miroir : "
                   "la pièce n'est pas symétrique dans son épaisseur (Hausdorff au miroir 0,3545 cm) ; scene_mains pose "
                   "désormais le côté droit en miroir (droite = « miroir »)")
DELTAS_DECLARES = {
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


def _chemin(c) -> str:
    return "/".join(map(str, c))


def ecarts_ligne_de_base(avant: dict, apres: dict, ajouts=(), deltas=None) -> dict:
    """Différences entre l'artefact de la ligne de base et l'artefact courant, feuille par feuille (nombres comparés
    exactement : c'est la même scène, les mêmes arrondis). `ajouts` : préfixes de chemins qui n'existaient pas (champs
    nouveaux, qui ne mesurent rien) ; `deltas` : {chemin: (avant, après)} déclarés. Renvoie {"non_declares": […],
    "declares": […], "ajouts": n}."""
    deltas = deltas or {}
    fa, fp = dict(_feuilles(avant)), dict(_feuilles(apres))
    nd, dec, n_aj = [], [], 0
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
        nd.append((s, a, p))
    return {"non_declares": nd, "declares": dec, "ajouts": n_aj}

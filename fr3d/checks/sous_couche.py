"""FR3DV2-24, phase 2 — la sous-couche souple aux articulations : la règle exécutable (Python pur).

La méthode est écrite dans docs/FR3DV2-24-sous-couche.md (commitée avant tout chiffre) ; `REGLE_SOUS_COUCHE` en est la
copie exécutable, et un test vérifie que le document dit la même chose. Aucune grandeur n'est écrite ici en dur : elles
sont LUES dans la règle des enveloppes (`fr3d.checks.enveloppes.REGLE`), dans l'artefact de FR3DV2-30
(`sections_charnieres.json`, marge de sous-couche) et dans la table des dégagements (`degagements.json`). Le squelette
est la source de vérité : aucune cote ne vient d'un maillage de style.

Rien ici ne calcule la sous-couche (pas de Blender dans cette passe) : la règle dit OÙ (zones), QUOI (forme), COMMENT
(poids) et ce qui est INTERDIT ; les contraintes nommées de Pepper (13/12/2026) sont relues dans la table.
"""
from __future__ import annotations

import json
from pathlib import Path

from fr3d.checks import degagement as dg
from fr3d.checks import enveloppes as ce

RACINE = Path(__file__).resolve().parents[2]

# ------------------------------------------------------------------------------------------------ règle (doc §§ 1-4)
REGLE_SOUS_COUCHE = {
    # § 1.1 : quatre des zones de compression de la phase 1, reprises par leur nom (pas de nouvelle liste de paires)
    "zones": ("aisselle", "coude", "aine", "genou"),
    "articulation": {"aisselle": "B2", "coude": "B3", "aine": "C1", "genou": "C2"},
    # § 1.2 : étendue = points de peau que la règle des enveloppes retire à cause de J : s_AB < 2 m (seuil_fixe)
    "etendue": "s_AB(x) < 2 m (seuil d'appartenance des enveloppes)",
    # § 2 : surface, anneau, bandes et arête au pas h
    "forme": "surface",
    "topologie": "anneau",
    "bande_en_pas_h": 1,          # b = 1 × h
    "arete_en_pas_h": 1,          # ℓ = 1 × h
    # § 3 : poids
    "poids_bandes": 1.0,
    "poids_zone": "harmonique (Laplacien cotangent), 1 au bord de A, 0 au bord de B",
    "skinning": "quaternions duaux",
    # § 4 : preuve
    "niveaux": (2, 3),
    "mesures": ("M1", "M2", "M3", "M4", "M5", "M6"),
    "auto_intersections_max": 0,
}

ARTEFACT_SECTIONS = "fr3d/articulations/sections_charnieres.json"
ARTEFACT_DEGAGEMENTS = "fr3d/articulations/degagements.json"
PIECE_CUISSE_PROVISOIRE = "D13_thigh"


def marge() -> float:
    """m (contrainte 2) : lue dans la règle des enveloppes, jamais recopiée."""
    return ce.REGLE["marge_fixe_cm"]


def seuil_etendue() -> float:
    """§ 1.2 : X = 2 m, le seuil d'appartenance des enveloppes — le seul sans chevauchement ni trou."""
    return ce.seuil_fixe()


def bande_cm() -> float:
    """§ 2.2 : b = h (bord de zone et bord d'enveloppe connus au nœud près)."""
    return REGLE_SOUS_COUCHE["bande_en_pas_h"] * ce.REGLE["h_cm"]


def arete_cm() -> float:
    """§ 2.3 : ℓ = h (tout ce qui définit la sous-couche est connu au pas h)."""
    return REGLE_SOUS_COUCHE["arete_en_pas_h"] * ce.REGLE["h_cm"]


def seuil_convergence_cm() -> float:
    """§ 4 : le seuil de carte de la phase 1, non touché."""
    return ce.REGLE["seuil_carte_cm"]


def e_min(racine: Path = RACINE) -> float:
    """§ 2.4 : dégagement minimal au rigide = la marge de sous-couche de FR3DV2-30, lue dans son artefact."""
    art = json.loads((racine / ARTEFACT_SECTIONS).read_text(encoding="utf-8"))
    return float(art["revision2"]["marge_cm"])


def jeu_minimal_pour_couvrir(racine: Path = RACINE) -> float:
    """§ 7 : g/2 − m ≥ e_min  ⇔  g ≥ 2 (m + e_min). Arithmétique de constantes, pas une mesure."""
    return round(2.0 * (marge() + e_min(racine)), 10)


def place_par_cote(g_cm: float) -> float:
    """§ 7 : partage « moitié chacune » moins la marge, pour tout ce qui couvre l'ossature d'un côté d'un jeu g."""
    return g_cm / 2.0 - marge()


def sous_couche_possible(g_cm: float, racine: Path = RACINE) -> bool:
    """§ 7 : une sous-couche peut-elle couvrir un côté d'un jeu g ? (contact : g ≤ 0, jamais)."""
    return g_cm > 0 and place_par_cote(g_cm) >= e_min(racine) - 1e-12


# ------------------------------------------------------------------------------------------------ zones (§ 1.1)
def zones_sous_couche() -> dict:
    """{« zone.côté » : (segment A, segment B)} — tirées de `enveloppes.zones_de_compression`, une paire par zone."""
    comp = ce.zones_de_compression()
    out = {}
    for z in REGLE_SOUS_COUCHE["zones"]:
        for c in ce.COTES:
            paires, arts = comp[f"{z}.{c}"]
            if len(paires) != 1 or arts is not None:
                raise ValueError(f"{z}.{c} : une seule paire attendue, tout le chemin balayé ({paires}, {arts})")
            out[f"{z}.{c}"] = tuple(paires[0])
    return out


# ------------------------------------------------------------------------------------------------ contraintes (§ 6)
def _table(racine: Path) -> dict:
    return json.loads((racine / ARTEFACT_DEGAGEMENTS).read_text(encoding="utf-8"))


def vue_rangee(racine: Path = RACINE) -> list[tuple[int, dict]]:
    """(rang, entrée) dans l'ordre de la vue générée (`degagement.vue_triee`), rang à partir de 1."""
    return list(enumerate(dg.vue_triee(_table(racine)), start=1))


def jeux_cuisse_provisoire(racine: Path = RACINE) -> list[dict]:
    """Contrainte 2 bis : les jeux contre la cuisse encore D13, dans l'ordre de la vue, avec leur rang."""
    out = []
    for rang, e in vue_rangee(racine):
        if PIECE_CUISSE_PROVISOIRE in e["paire"]:
            out.append({"rang": rang, "cm": e["cm"], "module": e["module"], "cote": e["cote"],
                        "mouvement": e["mouvement"], "paire": e["paire"], "nature": e.get("nature")})
    return out


def jeux_internes_main(racine: Path = RACINE, sous_cm: float = 0.25) -> list[dict]:
    """Hors périmètre (contrainte 2 bis) : les jeux entre deux pièces de la main, sous `sous_cm`."""
    return [{"rang": r, "cm": e["cm"], "mouvement": e["mouvement"], "paire": e["paire"]}
            for r, e in vue_rangee(racine)
            if e["paire"].count("FR2_sq_main_") == 2 and e["cm"] is not None and e["cm"] < sous_cm]


def contrainte_1(racine: Path = RACINE) -> list[dict]:
    """Contrainte 1 (Pepper, 13/12) : A1 inclinaison, paume_thenar / cuisse — les deux côtés, relus dans la table."""
    return [j for j in jeux_cuisse_provisoire(racine)
            if j["module"] == "A1_lombaire" and "paume_thenar" in j["paire"] and j["mouvement"].startswith("inclinaison")]

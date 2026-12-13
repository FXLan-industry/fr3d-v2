"""FR3DV2-31 — la garde : chaque scène qui monte B5 enregistre les paramètres de B5.

Le défaut, mesuré : `mesures_a1_a4.json` (scene_colonne_cou), `mesures_c1_c3.json` (scene_jambes) et
`mesures_c4.json` (scene_orteils) sont produits par des scènes qui montent B5 — par la voie commune
`scene_colonne_cou.elements_b5` — mais leur bloc `parametres` n'enregistrait que A1 / A4 / jambes (resp. C1…C4,
jambe). Il n'y avait pas de `B5`. Quand les paramètres de B5 changent, ces artefacts devenaient périmés EN SILENCE :
le build sans Blender les lisait comme à jour. `mesures_b2_b4.json` (scene_epaule_poignet) était dans le même cas —
elle monte B5 depuis FR3DV2-27 sans l'enregistrer (inventaire ci-dessous ; la prémisse du ticket « mesures_b2_b4 est
déjà couvert » est fausse, mesurée).

Ce que cette garde fait :

1. l'empreinte `parametres.B5` est écrite par les scènes qui montent B5, EXACTEMENT sous la forme de
   `mesures_b5.json` (`parametres.B5`) : `empreinte_b5()` est la SEULE sérialisation, et
   `fr3d.checks.main.parametres_scene` (mesures_b5.json) l'appelle aussi — pas de seconde forme ;
2. le contrôle (appelé par `build.py`, un appel par artefact) échoue dès que le `B5` enregistré diffère de
   `b5_main.PARAMS` du build ; le message nomme la scène, l'artefact et chaque champ changé (nom, valeur enregistrée
   → valeur du build) ; un artefact qui monte B5 sans empreinte échoue franchement ;
3. les artefacts calculés avant la pose de l'empreinte sont des ÉCHECS ATTENDUS NOMMÉS (`SANS_EMPREINTE_ATTENDU`,
   sur le modèle de `enveloppes.TEMOINS_NON_RECOUPES_ATTENDUS`), chacun avec sa raison et le ticket qui le lève.
   La dérogation ne couvre QUE l'absence d'empreinte : une dérive de B5 échoue franchement, même pour eux.

La liste cesse d'être lue d'elle-même : une entrée n'est consultée que tant que l'artefact n'a pas de
`parametres.B5` ; dès que la scène est rejouée, l'empreinte est présente, le contrôle se fait champ par champ, et plus
aucune ligne « ÉCHEC ATTENDU » n'est écrite. FR3DV2-24 a rejoué les quatre scènes (2026-12-13) et a ensuite VIDÉ la
table à la main : une entrée morte se réveillerait si un artefact reperdait son empreinte (voir la table ci-dessous).

Inventaire (une scène qui monte B5 sans enregistrer ses paramètres est un défaut) :

- `fr3d/blender/scene_mains.py` -> `mesures_b5.json` : déjà couvert par `fr3d.checks.main.parametres_scene` ;
- `fr3d/blender/scene_colonne_cou.py` -> `mesures_a1_a4.json` : ici ;
- `fr3d/blender/scene_jambes.py` -> `mesures_c1_c3.json` : ici ;
- `fr3d/blender/scene_orteils.py` -> `mesures_c4.json` : ici ;
- `fr3d/blender/scene_epaule_poignet.py` -> `mesures_b2_b4.json` : ici (quatrième cas, mesuré) ;
- `fr3d/blender/enveloppes.py` -> `enveloppes.json` : déjà couvert par FR3DV2-30 (empreinte `b5_main.Parametres`
  dans `enveloppes.json`) ;
- `fr3d/blender/scene_coude.py` (mesures_b3_coude), `scene_longueurs.py` : main de Dummy 13 (scènes historiques) ;
  `rendu_*` relisent les artefacts ; toute scène de `fr3d.checks.ossature.SCENES` qui monte B5 est ici ou dans
  `AUTREMENT_COUVERTS` (tests/test_empreinte_b5.py::test_inventaire_recoupe_la_table_des_scenes) ;
- hors de `ossature.SCENES`, NON gardés ici (docs/FR3DV2-24-enveloppes.md § 7.10, complément) : `contact_doigts_cuisse.py`
  et `abduction_degagement_majeur.py` (montent B5, consignent `longueur_main_cm`, recoupés contre mesures_b5.json par
  `main.controle_contacts_attendus`), `planche_ossature.py` et `planche_oppositions_arche.py` (montent B5).

Contrairement aux autres blocs, B5 apparaît UNE seule fois par artefact, à la racine de `parametres` : les scènes de
colonne, de jambe et d'épaule embarquent aussi le bloc `jambes` (C1 à C4) — ce bloc reste celui de
`fr3d.checks.jambe.parametres_jambes`, sans B5, pour que l'empreinte n'existe qu'à un seul endroit.
"""
from __future__ import annotations

import json
from dataclasses import asdict

# Déjà couverts autrement : `mesures_b5.json` (son contrôle compare l'empreinte entière, B5 compris) et
# `enveloppes.json` (empreinte des paramètres de `b5_main.Parametres`, contrôle FR3DV2-30 — pas une scène de
# `fr3d.checks.ossature.SCENES`).
AUTREMENT_COUVERTS = {
    "fr3d/articulations/mesures_b5.json": "scene_mains.py : parametres.B5 déjà écrit (fr3d.checks.main.parametres_scene)",
    "fr3d/articulations/enveloppes.json": "enveloppes.py : empreinte des paramètres de B5, contrôle FR3DV2-30",
}

# Les artefact de scène qui montent B5, et la scène qui les écrit : DÉRIVÉS de la table de ce que chaque scène monte
# (`fr3d.checks.ossature.SCENES`, `main == "b5"`, elle-même contrôlée sur les artefacts par le build). Pas recopiée :
# une scène qui se met à monter B5 entre d'elle-même sous la garde — et échoue franchement si elle n'écrit pas `B5`.
# L'artefact porte aussi son `script` : il est lu en premier, cette table est le repli.
def _scenes() -> dict:
    from fr3d.checks.ossature import SCENES as table
    return {a: s["script"] for a, s in table.items()
            if s["main"] == "b5" and a not in AUTREMENT_COUVERTS}


SCENES = _scenes()

# FR3DV2-24, phase 2, passe Blender de la sous-couche (docs/FR3DV2-24-sous-couche.md § 6, contrainte 4) : la scène est
# celle du balayage des enveloppes (`enveloppes.site_scene`, B5 monté) ; chaque artefact de zone écrit `parametres.B5`
# et entre sous la garde DANS LE COMMIT QUI LE POSE (pas de dérogation : SANS_EMPREINTE_ATTENDU reste vide). Hors de
# `ossature.SCENES` (pas de ligne de base gelée : ce n'est pas une scène de mesure de module) ; contrôlé par build.py.
PASSES_SOUS_COUCHE = {
    "fr3d/articulations/sous_couche_coude.json": "fr3d/blender/sous_couche.py",
    # passe 2 du coude (§ 9.4) : relue des sorties de sous_couche.py (même scène, B5 monté), assemblée sans Blender
    "fr3d/articulations/sous_couche_coude_p2.json": "fr3d/blender/sous_couche_p2.py",
    # passe 3 du coude (§ 9.5) : relue de la repasse de la passe 2 (même scène, B5 monté), assemblée sans Blender
    "fr3d/articulations/sous_couche_coude_p3.json": "fr3d/blender/sous_couche_p3.py",
}

# FR3DV2-31 : échecs attendus NOMMÉS — un artefact calculé avant la pose de l'empreinte n'a pas de `parametres.B5`.
# La dérogation ne couvre que l'ABSENCE d'empreinte ; une dérive de B5 échoue franchement, même ici.
#
# FR3DV2-24 (2026-12-13) : les quatre artefacts dérogés (mesures_a1_a4, mesures_c1_c3, mesures_c4, mesures_b2_b4) ont
# été rejoués et portent leur `parametres.B5` : leurs entrées n'étaient plus lues (une entrée n'est consultée que si
# `B5` manque). Elles sont RETIRÉES à la main, et c'est voulu : laissée en place, une entrée morte se réveillerait si un
# rejeu futur perdait l'empreinte (script revenu en arrière, artefact recopié d'une vieille branche) — l'absence serait
# de nouveau admise en « ÉCHEC ATTENDU » au lieu d'échouer franchement. La table vide est l'état normal ; y ajouter une
# entrée casse tests/test_empreinte_b5.py::TestListeFigeeEtInventaire.
SANS_EMPREINTE_ATTENDU: dict = {}

ABSENT = object()


def empreinte_b5(params=None) -> dict:
    """L'empreinte des paramètres de B5, EXACTEMENT sous la forme de `mesures_b5.json` (`parametres.B5`) :
    `dataclasses.asdict(b5_main.Parametres)` + le bloc `couplage`. Pas d'horodatage, pas d'arrondi propre : une
    empreinte stable, comparée telle quelle. C'est la SEULE sérialisation (`main.parametres_scene` l'appelle)."""
    from fr3d.articulations import b5_main as B5
    p = B5.PARAMS if params is None else params
    out = json.loads(json.dumps(asdict(p)))
    out["couplage"] = {"ipd_ipp": B5.RAPPORT_IPD_IPP, "mcp_ipp": B5.RAPPORT_MCP_IPP,
                       "ip_mcp_pouce": B5.RAPPORT_IP_MCP_POUCE}
    return out


def sans_b5(parametres: dict | None) -> dict:
    """Les paramètres d'un artefact sans l'empreinte B5 : le reste continue d'être comparé comme avant FR3DV2-31."""
    return {k: v for k, v in (parametres or {}).items() if k != "B5"}


def _v(x) -> str:
    return "absent" if x is ABSENT else repr(x)


def ecarts(enregistre, attendu, prefixe: str = "") -> list[str]:
    """Les champs qui diffèrent, nommés par leur chemin pointé : « longueur_main 18.1831 → 18.1832 »."""
    out = []
    if isinstance(enregistre, dict) and isinstance(attendu, dict):
        for k in sorted(set(enregistre) | set(attendu)):
            out += ecarts(enregistre.get(k, ABSENT), attendu.get(k, ABSENT), f"{prefixe}{k}.")
    elif isinstance(enregistre, list) and isinstance(attendu, list):
        for i in range(max(len(enregistre), len(attendu))):
            out += ecarts(enregistre[i] if i < len(enregistre) else ABSENT,
                          attendu[i] if i < len(attendu) else ABSENT, f"{prefixe}{i}.")
    elif enregistre is ABSENT or attendu is ABSENT or enregistre != attendu:
        out.append(f"{prefixe.rstrip('.')} {_v(enregistre)} → {_v(attendu)}")
    return out


def controle_empreinte(art: dict, artefact: str, scene: str | None = None) -> tuple[list[str], list[str]]:
    """`(lignes, erreurs)` : l'empreinte `parametres.B5` de l'artefact contre celle du build.

    - empreinte présente et égale : rien ;
    - empreinte présente et différente : une erreur qui nomme la scène, l'artefact et chaque champ changé (même pour
      un artefact dérogé : la dérogation ne couvre que l'absence) ;
    - empreinte absente : « ÉCHEC ATTENDU » nommé si l'artefact est dans `SANS_EMPREINTE_ATTENDU`, erreur franche
      sinon.
    """
    parametres = art.get("parametres")
    nom_scene = scene or art.get("script") or SCENES.get(artefact, "scène inconnue")
    if not isinstance(parametres, dict) or "B5" not in parametres:
        derogation = SANS_EMPREINTE_ATTENDU.get(artefact)
        if derogation:
            return [f"ÉCHEC ATTENDU — {artefact} ({nom_scene}) : pas d'empreinte B5 (parametres.B5) — "
                    f"{derogation['raison']} ; levée par {derogation['ticket']}"], []
        return [], [f"artefact {artefact} ({nom_scene}) : pas d'empreinte B5 dans parametres, alors que la scène monte "
                    f"B5 — l'artefact ne peut pas dire s'il est à jour ; relancer la scène (FR3DV2-31)"]
    attendue = empreinte_b5()
    if parametres["B5"] == attendue:
        return [], []
    champs = ecarts(parametres["B5"], attendue)
    return [], [f"artefact {artefact} périmé ({nom_scene}) : la scène a été jouée avec d'autres paramètres de B5 que le "
                f"build — paramètres changés, relancer la scène : " + " ; ".join(champs)]


def controle_peremption(art: dict, attendus: dict, artefact: str, message_perime: str,
                        scene: str | None = None) -> tuple[list[str], list[str]]:
    """Le contrôle de péremption d'un artefact de scène, en un appel : tous les champs SAUF l'empreinte B5 (message
    du site, `message_perime`), puis l'empreinte B5 (FR3DV2-31). `(lignes, erreurs)`."""
    lignes, erreurs = controle_empreinte(art, artefact, scene)
    if sans_b5(art.get("parametres")) != sans_b5(attendus):
        erreurs.insert(0, message_perime)
    return lignes, erreurs

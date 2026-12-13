"""FR3DV2-24, phase 1 — enveloppes maximales des coques : règle, cinématique, échantillonnage et contrôles (Python pur).

La méthode est écrite dans docs/FR3DV2-24-enveloppes.md (§§ 1 à 6, écrits avant le balayage) ; `REGLE` en est la copie
exécutable (un test vérifie que les chiffres du document sont ceux-ci). Le balayage lui-même (champs de distance, poses,
enveloppes) est dans fr3d/blender/enveloppes.py ; il appelle la cinématique et l'échantillonnage d'ici, pour que les
contrôles du build (sans Blender) recalculent les poses témoins avec le MÊME code, indépendamment des champs.

Repère : celui de l'os au repos (repère squelette, cm). Une matrice est une liste de 4 listes de 4 flottants.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

# ------------------------------------------------------------------------------------------------ règle (doc §§ 2-4)
REGLE = {
    "h_cm": 0.5,                    # pas de la grille des nœuds (§ 3.3)
    "h_affinage_cm": 0.25,          # raffinement spatial (§ 3.6)
    "portee_cm": 16.0,              # D : boîte des champs de distance autour de chaque site (§ 3.3)
    "tau_cm": 0.3,                  # pénétration tolérée pour l'admissibilité (§ 2.2)
    "pas_initial_deg": 24.0,        # grille : n_0 = ceil(L / 24°) (§ 3.2)
    "dim_max_grille": 3,            # 1 à 3 DDL : grille ; 4 et plus : suite R_d
    "n0_rd": 1024,                  # N_k = 1024 · 2^k
    "niveau_production": 2,         # pas ≤ 6° (grille), 4 096 points (R_d)
    "niveau_max": 3,                # niveau 3 : segment de raffinement, ou segment non convergé
    "bissections": 6,               # projection d'une pose non admissible sur le bord (§ 2.2)
    "crible_cm": 4.0,               # criblage après le niveau 0 (§ 3.2)
    "seuil_volume_relatif": 0.01,   # convergence (§ 3.4) : publié, ne juge plus (révision 4)
    "seuil_carte_cm": 0.25,         # convergence (révision 5) : variation max d'une case de la carte au seuil fixe
    "marge_min_cm": 0.25,           # m_A = max(0,25 ; 2 Δt_A ; Δ_grille) (§ 3.5) — remplacée par la révision 5
    "marge_fixe_cm": 0.175,         # révision 5 (§ 3.7) : m fixe, seuil d'appartenance 2 m = 0,35 cm
    "seuil_champ_p99_cm": 0.25,     # révision 5 : stabilité du champ, 99e centile de |s_k − s_{k−1}|
    "champ_suivi_bas_cm": -1.0,     # révision 5 bis : s lu dans [−1 cm ; plafond] (nœud figé en dessous, § 3.3)
    "ecart_decouplage_max": 0.01,   # révision 5, étape 2 : un segment qui bouge de plus de 1 % en volume arrête la passe
    # FR3DV2-32 : cuisse.L passe de 4 à 5. Motif : le déplacement du pouce de FR3DV2-27 a porté le champ p99 de cuisse.L
    # au dernier pas de 0,2499 à 0,2508 cm, au-dessus du seuil prudent 0,25 cm (un micron de marge avant, rien après) :
    # le témoin B4_poignet/L/pronation n'était plus recoupé. Le p99 est le 99e centile de |s_k − s_{k−1}| AU DERNIER
    # PAS : un niveau de plus le fait descendre. Aucun seuil ne bouge (seuil_champ_p99_cm, seuil_carte_cm, marge_fixe_cm,
    # tau_cm inchangés) ; segment_affinage non plus.
    "borne_superieure": {"cuisse.L": 5},   # segment -> dernier niveau autorisé ; au-delà : statut « borne supérieure »
    # … mais seulement avec une preuve de complétude écrite (correction de Pepper, § 3.7 point 3) : la carte la plus fine
    # MAJORE l'enveloppe, elle n'est pas sûre ; aucune preuve n'existe à ce jour
    "preuves_de_completude": {},
    "reportes": {"main.L": "échantillonnage de surface de la main et des doigts : passe à part"},
    "facteur_convergence": 2.0,
    "segment_affinage": "bras.L",   # § 3.6
    "stations": [round(-0.2 + 0.1 * k, 1) for k in range(15)],   # § 1.3
    "secteurs": 16,
    "corps_du_segment": (0.2, 0.8),  # § 5
    "pas_rayon_cm": 0.05,
    "temoins_par_paire": 8,
}

# FR3DV2-26 (docs/FR3DV2-26-main-doigts.md, §§ 2.1-2.6) : main.L et doigts.L par échantillonnage de surface
REGLE_SURFACE = {
    "segments": ["doigts.L", "main.L"],
    # révision 1 (Pepper, § 2.8) : la silhouette est lue sur son maillage (BVH), au pas des doigts, POUR LES DEUX segments
    "pas_peau_cm": {"main.L": 0.1, "doigts.L": 0.1},
    "pas_radial_cm": 0.05,
    "plafond_cm": 4.5,
    "sur_echantillonnage": 4.0,   # points tirés par case avant d'en garder un
    "graine": 26,
    "bloc_cm": 1.0,               # élagage seulement
    "lecture_silhouette": "maillage (BVH) : parité au point de peau, croisements exacts le long de la normale",
    "volume_arret_relatif": 0.01,  # § 2.5 : un segment qui bouge de plus de 1 % s'arrête et se discute…
    "plancher_volume_fraction_pas": 0.1,   # … sauf sous le plancher absolu surface × δ_s / 10 (§ 2.9, révision 1)
    "artefact_arret": "fr3d/articulations/enveloppes_main_doigts_arret.json",
}


def plancher_volume(surface_cm2: float, pas_peau_cm: float) -> float:
    """§ 2.9 : plancher absolu du juge du volume = surface du segment × un dixième du pas de peau (cm³)."""
    return surface_cm2 * pas_peau_cm * REGLE_SURFACE["plancher_volume_fraction_pas"]


CRITERE_LECTURE = {"desaccords_champ_sur_max": 0, "vote_unanime_min": 0.99}


def critere_lecture(lec: dict) -> bool:
    """§ 2.8 (posé avant les chiffres) : la lecture BVH est assez fine si (a) elle ne contredit jamais le champ à 0,5 cm là
    où celui-ci est sûr (|corps| ≥ h), (b) la longueur libre des conditions fixes ℓ_fixe ne bouge pas de plus d'un pas
    radial δ_r quand δ_r est divisé par deux, (c) le vote de parité au point de peau est unanime sur ≥ 99 % des
    échantillons."""
    try:
        return (lec["desaccords_champ_sur"] <= CRITERE_LECTURE["desaccords_champ_sur_max"]
                and lec["l_fixe_ecart_demi_pas_max_cm"] <= REGLE_SURFACE["pas_radial_cm"] + 1e-9
                and lec["vote_unanime_fraction"] >= CRITERE_LECTURE["vote_unanime_min"])
    except (KeyError, TypeError):
        return False


def volume_converge(pas: dict, plancher_cm3: float) -> bool:
    """§ 2.9 : le volume converge si l'écart passe sous 1 % OU sous le plancher absolu. Ne dispense ni de ℓ ni du champ."""
    return (abs(pas["volume_ecart_relatif"]) <= REGLE_SURFACE["volume_arret_relatif"] + 1e-12
            or abs(pas["volume_ecart_absolu_cm3"]) <= plancher_cm3 + 1e-12)


def converge_surface(pas: dict) -> bool:
    """§ 2.5 : ℓ (max) ≤ 0,25 cm et p99 du champ ≤ 0,25 cm."""
    return (pas["l_variation_max_cm"] <= REGLE["seuil_carte_cm"] + 1e-9
            and pas["champ_p99_cm"] <= REGLE["seuil_champ_p99_cm"] + 1e-9)


def prudence_admise_surface(pas: dict) -> bool:
    return pas["champ_p99_cm"] <= REGLE["seuil_champ_p99_cm"] + 1e-9


ARTEFACT = "fr3d/articulations/enveloppes.json"


# ------------------------------------------------------------------------------------------------ empreinte (FR3DV2-30)
# FR3DV2-30 : enveloppes.json dépend de la géométrie des charnières de B5 (ossature des doigts, pièces de la main), mais
# rien ne disait AVEC QUELS paramètres il avait été calculé. Chaque producteur de l'artefact y écrit l'empreinte des
# paramètres de charnière (`tamponner`) ; le contrôle (`controle_empreinte_charnieres`) la compare à celle du build.
#
# Ce que l'empreinte COUVRE (version 2, FR3DV2-30 étape 1 — GÉNÉRIQUE, plus de liste écrite à la main) : TOUT champ de
# `b5_main.Parametres` qui est un paramètre de charnière, PAR CONSTRUCTION — l'introspection des champs
# (`champs_de_charniere`) retient ceux qui sont déclarés tels à leur définition (`b5_main.champ_de_charniere`) et ceux
# dont la valeur est une structure (dataclass, `Charniere`), parcourue récursivement. Un champ de charnière ajouté
# demain entre dans l'empreinte sans toucher à ce fichier. Une composante par champ, nommée comme lui :
#   - structure : {champ : valeur} de TOUS ses champs déclarés (récursif) ; les propriétés dérivées (j0, j1,
#     distance_pont, angle_bec) n'y sont pas : elles se recalculent des champs ;
#   - table par charnière ou par articulation (paires (nom, valeur)) : dictionnaire trié par nom, SANS les entrées qui
#     valent le neutre déclaré du champ (congé 0, échelle 1 : une entrée neutre et une entrée absente donnent la même
#     charnière) ;
#   - scalaire : sa valeur. Flottants arrondis à 1e-9.
# Aujourd'hui : rayons, charniere, butee_flexion, butee_extension_deg, butee_pouce, conges_joues, echelles_charnieres,
# charniere_compacte, charnieres_compactes, segments, retraits_phalanges, jeu_minimal_cm (reductions_axes en était aussi,
# jusqu'à son retrait, § 14.8). Version 3 (FR3DV2-30, plats et alésage) : la v2 ne voyait ni les méplats des phalanges
# (retraits_phalanges : les phalanges n'étaient pas dans la signature) ni le jeu minimal (une constante de module,
# lue par `rayon_alesage` hors de Parametres) ; les deux sont désormais des champs déclarés, et l'oracle lit les
# méplats sur la phalange construite — d'où `rayons`, qu'il nomme aussi (le méplat est taillé dans ce rayon).
# Chaque composante est hachée à part (SHA-256 du JSON canonique : clés
# triées, séparateurs compacts), pour que le contrôle dise laquelle diffère ; les valeurs sont gardées dans le fichier
# pour qu'il dise aussi quel champ.
#
# Ce qui dit qu'un champ EST un paramètre de charnière, indépendamment de la marque : `champs_hors_empreinte` change
# chaque champ de `Parametres`, un à un, et regarde si la forme d'une charnière dans son propre repère change (les
# pièces que `b5_main.charniere` construit et les méplats des phalanges, rejoués dans un repère fixe :
# `signature_charnieres`) ; si oui, l'empreinte
# doit changer aussi. Le test `test_tout_champ_de_charniere_entre_dans_l_empreinte` exige que la liste soit vide.
#
# Version 4 (FR3DV2-27, méthode § 2.5) : la v3 ne lisait que des CHAMPS ; elle restait verte quand l'os porteur d'une
# pièce changeait, quand la plaque de paume était coupée, quand une pièce était ajoutée ou retirée — tout ce que
# l'arche palmaire fait sans toucher un champ de charnière. Composante `ossature_main`, par construction elle aussi :
# les pièces que B5 construit au repos (`b5_main._pieces_gauche`, côté gauche ; le droit en est le miroir), parcourues
# telles qu'elles sont, {pièce : {"os" : l'os qui la porte, "geometrie" : `Maillage.empreinte()`, forme canonique au
# micron}}. La LISTE des pièces est donc dans l'empreinte (ajout, retrait, renommage), l'OS PORTEUR de chacune, et la
# GÉOMÉTRIE au repos de chacune — la plaque de paume comprise, et tout champ de `Parametres` qui déplace ou change une
# pièce (longueur_main, rayon_mc, paume, pouce…), ainsi que le code qui les construit, par son résultat.
#
# Ce qu'elle NE couvre PAS : la silhouette (couverte par son propre bundle_sha256), les autres modules d'articulation,
# les champs de B5 qui ne changent aucune pièce au repos (amplitudes, cibles de pose : lus par la cinématique, pas par
# la géométrie). Un changement là ne fait pas échouer ce contrôle.
VERSION_EMPREINTE = 4
COMPOSANTE_OSSATURE = "ossature_main"
PRODUCTEUR_VOLUMIQUE = "fr3d/blender/enveloppes.py"
PRODUCTEUR_SURFACIQUE = "fr3d/blender/enveloppes_surface.py"


def _canonique(v):
    if isinstance(v, float):
        return round(v, 9)
    if isinstance(v, dict):
        return {str(k): _canonique(x) for k, x in sorted(v.items())}
    if isinstance(v, (list, tuple)):
        return [_canonique(x) for x in v]
    return v


def _sha(v) -> str:
    import hashlib
    return hashlib.sha256(json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
                          .encode("ascii")).hexdigest()


def _est_table(v) -> bool:
    """Une table par charnière / articulation : des paires (nom, valeur)."""
    return isinstance(v, tuple) and all(isinstance(x, tuple) and len(x) == 2 and isinstance(x[0], str) for x in v)


def _valeur_champ(v, neutre=None):
    import dataclasses
    if dataclasses.is_dataclass(v) and not isinstance(v, type):
        return {f.name: _valeur_champ(getattr(v, f.name), f.metadata.get("neutre")) for f in dataclasses.fields(v)}
    if _est_table(v):   # une table vide est un dictionnaire vide (pas de liste : vide et « tout neutre » coïncident)
        return {str(k): _canonique(x) for k, x in sorted(v) if neutre is None or x != neutre}
    return _canonique(v)


def champs_de_charniere(params) -> list[str]:
    """Les champs de `params` qui forment l'empreinte, par introspection : déclarés paramètres de charnière
    (`b5_main.champ_de_charniere`) ou de valeur structurée (dataclass, parcourue récursivement)."""
    import dataclasses
    from fr3d.articulations import b5_main as B5
    return [f.name for f in dataclasses.fields(params)
            if f.metadata.get(B5.CHAMP_CHARNIERE) or dataclasses.is_dataclass(getattr(params, f.name))]


def ossature_main(params) -> dict:
    """FR3DV2-27 (empreinte v4) : {pièce : {"os", "geometrie"}} de TOUTES les pièces que B5 construit au repos
    (`b5_main._pieces_gauche`), sans liste : une pièce ajoutée, retirée, renommée, portée par un autre os ou de forme
    différente (la plaque de paume coupée) change la composante. Deux pièces de même nom : erreur (l'empreinte ne
    pourrait pas les distinguer)."""
    from fr3d.articulations import b5_main as B5
    out = {}
    for nom, os_, m in B5._pieces_gauche(params):
        if nom in out:
            raise ValueError(f"empreinte : deux pièces de B5 s'appellent « {nom} »")
        out[nom] = {"os": os_, "geometrie": m.empreinte()}
    return dict(sorted(out.items()))


def empreinte_charnieres(params=None, ossature: bool = True) -> dict:
    """L'empreinte des paramètres de charnière de B5 (`params`, par défaut `b5_main.PARAMS`) : le SEUL endroit où elle
    se calcule — le générateur l'écrit, le contrôle la recalcule, avec cette fonction. Même valeurs -> même empreinte.
    Construite par introspection des champs (`champs_de_charniere`), une composante par champ, plus (v4) la composante
    `ossature_main` (les pièces de B5 au repos). `ossature=False` : les composantes des champs seules — ce que juge
    `champs_hors_empreinte` (la géométrie voit tout champ qui change une pièce ; le diagnostic, lui, veut que chaque
    champ de charnière soit NOMMÉ dans sa composante)."""
    import dataclasses
    if params is None:
        from fr3d.articulations import b5_main as B5
        params = B5.PARAMS
    neutres = {f.name: f.metadata.get("neutre") for f in dataclasses.fields(params)}
    comp = {n: _valeur_champ(getattr(params, n), neutres[n]) for n in champs_de_charniere(params)}
    if ossature:
        comp[COMPOSANTE_OSSATURE] = ossature_main(params)
    sha = {k: _sha(v) for k, v in comp.items()}
    return {"version": VERSION_EMPREINTE, "composantes": comp, "sha256": sha, "sha256_total": _sha(sha)}


# --- ce qu'est un paramètre de charnière, indépendamment de la marque (le contrôle de l'empreinte)
LONGUEUR_PHALANGE_CANONIQUE_CM = 10.0   # signature des méplats : longueur fixe (plus longue que toute phalange)


def _sha_maillage(m) -> list:
    return [[[round(c, 9) + 0.0 for c in s] for s in m.sommets], [list(f) for f in m.faces]]


def signature_charnieres(params) -> dict:
    """{charnière : SHA-256 de ses pièces dans son PROPRE repère} : chaque appel de `b5_main.charniere` fait en
    construisant la main est rejoué avec J = 0 et (a, n, k) = la base canonique, mêmes autres arguments ; les sommets
    (arrondis à 1e-9) et les faces sont hachés. Position et orientation de la charnière n'y entrent pas : une longueur
    de phalange ou un repère qui change ne change pas la signature ; une cote, une butée, un congé, une échelle, le jeu
    minimal (l'alésage) oui.

    FR3DV2-30 (empreinte, plats) : la charnière ne s'arrête pas à ses pièces — la phalange mobile y porte des MÉPLATS
    (§ 18, `b5_main._barre_retraits`). Chaque phalange construite AVEC des méplats est rejouée de même dans un repère
    canonique (départ en 0, direction x, axe de flexion z) sur une longueur fixe (LONGUEUR_PHALANGE_CANONIQUE_CM) et
    hachée sous « <charnière>/phalange » (la charnière construite juste avant elle). Ce qui y entre : son rayon, la
    face, la profondeur et la portée de chaque méplat (jeu minimal compris) ; pas sa longueur ni sa position. Une
    phalange sans méplat (barre ronde) n'y entre pas : elle ne porte rien de la charnière."""
    from fr3d.articulations import b5_main as B5
    orig, orig_barre = B5.charniere, B5._barre_retraits
    sig = {}
    derniere = [None]

    def espion(prefixe, J, a, n, k, *args, **kw):
        loc = orig(prefixe, (0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), *args, **kw)
        sig[prefixe] = _sha([[nom, os_, *_sha_maillage(m)] for nom, os_, m in loc])
        derniere[0] = prefixe
        return orig(prefixe, J, a, n, k, *args, **kw)

    def espion_barre(a, b, r, seg, k, retraits):
        if retraits:
            loc = orig_barre((0.0, 0.0, 0.0), (LONGUEUR_PHALANGE_CANONIQUE_CM, 0.0, 0.0), r, seg, (0.0, 0.0, 1.0),
                             retraits)
            sig[f"{derniere[0]}/phalange"] = _sha(_sha_maillage(loc))
        return orig_barre(a, b, r, seg, k, retraits)

    B5.charniere, B5._barre_retraits = espion, espion_barre
    try:
        B5._pieces_gauche(params)
    finally:
        B5.charniere, B5._barre_retraits = orig, orig_barre
    return sig


PAS_SONDE = 0.01


def _remplacer(obj, chemin: tuple, val):
    import dataclasses
    if len(chemin) == 1:
        return dataclasses.replace(obj, **{chemin[0]: val})
    return dataclasses.replace(obj, **{chemin[0]: _remplacer(getattr(obj, chemin[0]), chemin[1:], val)})


def _sondes(v):
    """Valeurs voisines de v pour sonder un champ (plusieurs candidates : la première acceptée par B5 sert)."""
    if isinstance(v, bool):
        return [[not v]]
    if isinstance(v, int):
        return [[v + 2, v - 2]]
    if isinstance(v, float):
        return [[v + PAS_SONDE, v - PAS_SONDE]]
    if _est_table(v):
        if not v:
            # table vide aujourd'hui : on y ajoute une entrée pour une charnière (valeurs candidates)
            return [[(("index_ipp", x),) for x in (0.9, 0.1, 0.5, 2.0)]]
        out = []
        for i, (k, x) in enumerate(v):
            out.append([v[:i] + ((k, y),) + v[i + 1:] for y in _sondes(x)[0]] if isinstance(x, (int, float)) else [])
        return out
    if isinstance(v, tuple) and all(isinstance(x, (int, float)) for x in v):
        return [[v[:i] + (y,) + v[i + 1:] for y in _sondes(x)[0]] for i, x in enumerate(v)]
    # FR3DV2-27 § 16.3 : un champ optionnel absent (None : « pas de source ») est sondé par une valeur ; un n-uplet de
    # nombres et de n-uplets de nombres (axes de Crisco : azimut, élévation, point) l'est feuille par feuille
    if v is None:
        return [[1.0, 10.0]]
    if isinstance(v, tuple) and all(isinstance(x, (int, float, tuple)) for x in v):
        out = []
        for i, x in enumerate(v):
            for cand in _sondes(x):
                out.append([v[:i] + (y,) + v[i + 1:] for y in cand])
        return out
    return [[]]


def _feuilles(obj, prefixe=()):
    import dataclasses
    for f in dataclasses.fields(obj):
        v = getattr(obj, f.name)
        if dataclasses.is_dataclass(v):
            yield from _feuilles(v, prefixe + (f.name,))
        else:
            yield prefixe + (f.name,), v


def champs_hors_empreinte(params=None, empreinte=None) -> tuple[list[str], list[str]]:
    """(hors, non_sondes). Chaque champ de `params` (récursivement dans les structures) est changé, valeur par valeur ;
    si la forme d'une charnière change (`signature_charnieres`) et que l'empreinte (`empreinte`, par défaut
    `empreinte_charnieres` SANS la composante `ossature_main`) ne change pas, le champ est un paramètre de charnière HORS
    de ses composantes : `hors` le nomme (chemin pointé). `non_sondes` : les champs qu'aucune valeur voisine n'a pu
    sonder (B5 les refuse) — dits, pas tus. (Depuis la v4, un tel champ change quand même l'empreinte complète, par la
    géométrie des pièces ; ce contrôle garde le diagnostic : le contrôle doit pouvoir dire QUEL champ a changé.)"""
    if params is None:
        from fr3d.articulations import b5_main as B5
        params = B5.PARAMS
    empreinte = empreinte or (lambda p: empreinte_charnieres(p, ossature=False))
    sig0, emp0 = signature_charnieres(params), empreinte(params)["sha256_total"]
    hors, non_sondes = [], []
    for chemin, v in _feuilles(params):
        nom = ".".join(chemin)
        for candidates in _sondes(v):
            sonde = None
            for c in candidates:
                try:
                    p2 = _remplacer(params, chemin, c)
                    sonde = (signature_charnieres(p2), p2)
                    break
                except (ValueError, ZeroDivisionError, KeyError, IndexError):
                    continue
            if sonde is None:
                if nom not in non_sondes:
                    non_sondes.append(nom)
                continue
            if sonde[0] != sig0 and empreinte(sonde[1])["sha256_total"] == emp0 and nom not in hors:
                hors.append(nom)
    return hors, non_sondes


def tamponner(art: dict, producteur: str, params=None) -> dict:
    """Écrit dans l'artefact l'empreinte des charnières avec laquelle `producteur` l'a calculé (à l'écriture)."""
    art.setdefault("empreintes_charnieres", {})[producteur] = empreinte_charnieres(params)
    return art


def ecarts_ossature(a: dict, b: dict, n_max: int = 8) -> list[str]:
    """Ce qui diffère entre deux `ossature_main` (a : fichier, b : build), par nature : pièces ajoutées au build,
    retirées du build, os porteur changé (fichier -> build), géométrie changée."""
    def liste(noms):
        return ", ".join(noms[:n_max]) + (f" … (+{len(noms) - n_max})" if len(noms) > n_max else "")
    communes = sorted(set(a) & set(b))
    quoi = [("pièces ajoutées au build", sorted(set(b) - set(a))),
            ("pièces absentes du build", sorted(set(a) - set(b))),
            ("os porteur changé", [f"{k} : {a[k].get('os')} -> {b[k].get('os')}" for k in communes
                                   if a[k].get("os") != b[k].get("os")]),
            ("géométrie changée", [k for k in communes if a[k].get("geometrie") != b[k].get("geometrie")])]
    return [f"{COMPOSANTE_OSSATURE} : {t} ({len(n)}) : {liste(n)}" for t, n in quoi if n]


def _ecarts_composante(nom: str, enr: dict, cour: dict) -> list[str]:
    a, b = (enr.get("composantes") or {}).get(nom), cour["composantes"].get(nom)
    if not isinstance(a, dict) or not isinstance(b, dict):
        return [f"{nom} : {a!r} (fichier) ≠ {b!r} (build)"] if a is not None and b is not None else \
            [f"{nom} : composante absente {'du build' if b is None else 'du fichier'}"]
    if nom == COMPOSANTE_OSSATURE:
        return ecarts_ossature(a, b)
    out = []
    for k in sorted(set(a) | set(b)):
        if a.get(k) != b.get(k):
            out.append(f"{nom}.{k} : {a.get(k, 'absent')} (fichier) ≠ {b.get(k, 'absent')} (build)")
    return out


def controle_empreinte_charnieres(art: dict, params=None) -> tuple[list[str], list[str]]:
    """FR3DV2-30 : l'empreinte enregistrée par chaque producteur de l'artefact = celle des paramètres du build courant.
    Le producteur volumique est toujours exigé ; le surfacique seulement s'il a publié des segments."""
    cour = empreinte_charnieres(params)
    lignes = ["empreinte du build (v%d) : " % cour["version"]
              + " ; ".join(f"{k} {v[:12]}" for k, v in sorted(cour["sha256"].items()))]
    err = []
    producteurs = [PRODUCTEUR_VOLUMIQUE] + ([PRODUCTEUR_SURFACIQUE] if art.get("segments_surfaciques") else [])
    enregistrees = art.get("empreintes_charnieres") or {}
    quoi_faire = (f"{ARTEFACT} a été calculé avec d'autres paramètres de charnière (b5_main.Parametres, champs "
                  f"{', '.join(sorted(cour['composantes']))}) : le régénérer")
    for p in producteurs:
        enr = enregistrees.get(p)
        if not isinstance(enr, dict):
            err.append(f"{p} : aucune empreinte des charnières dans le fichier (calculé avant FR3DV2-30, paramètres "
                       f"inconnus) — {quoi_faire}")
            continue
        if enr.get("version") != cour["version"]:
            err.append(f"{p} : empreinte version {enr.get('version')} ≠ {cour['version']} — {quoi_faire}")
            continue
        diff = [k for k in sorted(set(cour["sha256"]) | set(enr.get("sha256") or {}))
                if (enr.get("sha256") or {}).get(k) != cour["sha256"].get(k)]
        for k in diff:
            err.append(f"{p} : composante « {k} » différente ({'; '.join(_ecarts_composante(k, enr, cour)) or 'hash'})"
                       f" — {quoi_faire}")
        if not diff:
            lignes.append(f"{p} : empreinte identique à celle du build")
    return lignes, err


# écart toléré entre cette cinématique (double précision) et les matrices des scènes (mathutils, simple précision :
# ~1e-5 cm par rotation à 100 cm de l'origine, cumulé sur une chaîne)
TOLERANCE_CINEMATIQUE_CM = 1e-3
VUE = "fr3d/articulations/epaisseurs_vue.md"
COTES = ("L", "R")

# ------------------------------------------------------------------------------------------------ sites (doc § 1.1)
SEGMENTS_AXIAUX = ("bassin", "thorax", "cou", "tete")
SEGMENTS_MEMBRE = ("bras", "avant_bras", "main", "cuisse", "tibia", "pied")
ZONES_AXIALES = ("lombaire_1", "lombaire_2", "lombaire_3")
ZONES_MEMBRE = ("radius", "carpe", "doigts", "talus", "orteils")


def sites() -> list[str]:
    out = list(SEGMENTS_AXIAUX) + list(ZONES_AXIALES)
    for c in COTES:
        out += [f"{s}.{c}" for s in SEGMENTS_MEMBRE + ZONES_MEMBRE]
    return sorted(out)


def segments_calcules() -> list[str]:
    """Les segments de coque dont on calcule l'enveloppe : le tronc et le côté gauche (le droit est leur miroir)."""
    return sorted(list(SEGMENTS_AXIAUX) + [f"{s}.L" for s in SEGMENTS_MEMBRE])


def est_segment(site: str) -> bool:
    return site.split(".")[0] in SEGMENTS_AXIAUX + SEGMENTS_MEMBRE


def cote_de(site: str):
    return site.split(".")[1] if "." in site else None


def site_d_element(tronc: str, bras: str, jambe: str, cote, os_b5=None) -> str:
    """Le site d'un élément de scène (scene_colonne_cou.El : niveaux du tronc, du bras, de la jambe)."""
    if bras != "fixe":
        nom = {"humerus": "bras", "avant_bras": "avant_bras", "radius": "radius", "carpe": "carpe",
               "main": "main"}[bras]
        if nom == "main" and os_b5 is not None and os_b5 != "main":
            nom = "doigts"
        return f"{nom}.{cote}"
    if jambe != "fixe":
        nom = {"femur": "cuisse", "tibia": "tibia", "talus": "talus", "pied": "pied", "orteils": "orteils"}[jambe]
        return f"{nom}.{cote}"
    return {"cervicales": "cou"}.get(tronc, tronc)


# ------------------------------------------------------------------------------------------------ matrices 4×4
def identite():
    return [[1.0 if i == j else 0.0 for j in range(4)] for i in range(4)]


def mul(A, B):
    return [[A[i][0] * B[0][j] + A[i][1] * B[1][j] + A[i][2] * B[2][j] + A[i][3] * B[3][j] for j in range(4)]
            for i in range(4)]


def inv_rigide(M):
    R = [[M[j][i] for j in range(3)] for i in range(3)]
    t = [M[0][3], M[1][3], M[2][3]]
    out = [[R[i][0], R[i][1], R[i][2], -(R[i][0] * t[0] + R[i][1] * t[1] + R[i][2] * t[2])] for i in range(3)]
    return out + [[0.0, 0.0, 0.0, 1.0]]


def appliquer(M, p):
    return (M[0][0] * p[0] + M[0][1] * p[1] + M[0][2] * p[2] + M[0][3],
            M[1][0] * p[0] + M[1][1] * p[1] + M[1][2] * p[2] + M[1][3],
            M[2][0] * p[0] + M[2][1] * p[1] + M[2][2] * p[2] + M[2][3])


def rot4(centre, axe, angle_deg):
    """Rotation d'angle_deg (sens direct) autour de l'axe passant par centre — même convention que
    mathutils.Matrix.Rotation (fr3d.blender.scene_epaule_poignet.rot4)."""
    x, y, z = axe
    n = math.sqrt(x * x + y * y + z * z)
    x, y, z = x / n, y / n, z / n
    a = math.radians(angle_deg)
    c, s, C = math.cos(a), math.sin(a), 1.0 - math.cos(a)
    R = [[c + x * x * C, x * y * C - z * s, x * z * C + y * s],
         [y * x * C + z * s, c + y * y * C, y * z * C - x * s],
         [z * x * C - y * s, z * y * C + x * s, c + z * z * C]]
    o = centre
    t = [o[i] - (R[i][0] * o[0] + R[i][1] * o[1] + R[i][2] * o[2]) for i in range(3)]
    return [R[0] + [t[0]], R[1] + [t[1]], R[2] + [t[2]], [0.0, 0.0, 0.0, 1.0]]


# ------------------------------------------------------------------------------------------------ DDL (doc § 2.1)
def _lire(racine: Path, rel: str) -> dict:
    return json.loads((Path(racine) / rel).read_text(encoding="utf-8"))


def _chemin(d: dict, chemin: str):
    for k in chemin.split("/"):
        d = d[k]
    return d


# (articulation, ddl, mouvement +, mouvement −, artefact, chemin de la borne + , chemin de la borne −) ; « {c} » = côté.
# Une borne None vaut 0 (l'abduction d'épaule part du repos : pas d'adduction dans les butées de B2).
_SOURCES = (
    ("A1", "flexion", "flexion", "extension", "fr3d/articulations/mesures_a1_a4.json",
     "butees_rotules_deg/colonne/flexion", "butees_rotules_deg/colonne/extension"),
    ("A1", "inclinaison", "inclinaison_gauche", "inclinaison_droite", "fr3d/articulations/mesures_a1_a4.json",
     "butees_rotules_deg/colonne/inclinaison_gauche", "butees_rotules_deg/colonne/inclinaison_droite"),
    ("A1", "rotation", "rotation_gauche", "rotation_droite", "fr3d/articulations/mesures_a1_a4.json",
     "butees_rotules_deg/colonne/rotation_gauche", "butees_rotules_deg/colonne/rotation_droite"),
    ("A4", "flexion", "flexion", "extension", "fr3d/articulations/mesures_a1_a4.json",
     "butees_rotules_deg/cou/flexion", "butees_rotules_deg/cou/extension"),
    ("A4", "inclinaison", "inclinaison_gauche", "inclinaison_droite", "fr3d/articulations/mesures_a1_a4.json",
     "butees_rotules_deg/cou/inclinaison_gauche", "butees_rotules_deg/cou/inclinaison_droite"),
    ("A4", "rotation", "rotation_gauche", "rotation_droite", "fr3d/articulations/mesures_a1_a4.json",
     "butees_rotules_deg/cou/rotation_gauche", "butees_rotules_deg/cou/rotation_droite"),
    ("B2", "flexion", "flexion", "extension", "fr3d/articulations/mesures_b2_b4.json",
     "butees_modules_deg/B2/{c}/flexion", "butees_modules_deg/B2/{c}/extension"),
    ("B2", "abduction", "abduction", None, "fr3d/articulations/mesures_b2_b4.json",
     "butees_modules_deg/B2/{c}/abduction", None),
    ("B2", "rotation", "rotation_externe", "rotation_interne", "fr3d/articulations/mesures_b2_b4.json",
     "butees_modules_deg/B2/{c}/rotation_externe", "butees_modules_deg/B2/{c}/rotation_interne"),
    ("B3", "flexion", "flexion", "hyperextension", "fr3d/articulations/mesures_b2_b4.json",
     "degagement/B3_coude/{c}/flexion/torse/butee_deg", "degagement/B3_coude/{c}/hyperextension/torse/butee_deg"),
    ("B4", "pronation", "pronation", "supination", "fr3d/articulations/mesures_b2_b4.json",
     "butees_modules_deg/B4/{c}/pronation", "butees_modules_deg/B4/{c}/supination"),
    ("B4", "flexion", "flexion", "extension", "fr3d/articulations/mesures_b2_b4.json",
     "butees_modules_deg/B4/{c}/flexion", "butees_modules_deg/B4/{c}/extension"),
    ("B4", "inclinaison", "inclinaison_radiale", "inclinaison_cubitale", "fr3d/articulations/mesures_b2_b4.json",
     "butees_modules_deg/B4/{c}/inclinaison_radiale", "butees_modules_deg/B4/{c}/inclinaison_cubitale"),
    ("C1", "flexion", "flexion", "extension", "fr3d/articulations/mesures_c1_c3.json",
     "butees_modules_deg/C1_hanche/{c}/flexion", "butees_modules_deg/C1_hanche/{c}/extension"),
    ("C1", "abduction", "abduction", "adduction", "fr3d/articulations/mesures_c1_c3.json",
     "butees_modules_deg/C1_hanche/{c}/abduction", "butees_modules_deg/C1_hanche/{c}/adduction"),
    ("C1", "rotation", "rotation_interne", "rotation_externe", "fr3d/articulations/mesures_c1_c3.json",
     "butees_modules_deg/C1_hanche/{c}/rotation_interne", "butees_modules_deg/C1_hanche/{c}/rotation_externe"),
    ("C2", "flexion", "flexion", "extension", "fr3d/articulations/mesures_c1_c3.json",
     "butees_modules_deg/C2_genou/{c}/flexion", "butees_modules_deg/C2_genou/{c}/extension"),
    ("C3", "talocrurale", "flexion_dorsale", "flexion_plantaire", "fr3d/articulations/mesures_c1_c3.json",
     "butees_modules_deg/C3_cheville/{c}/flexion_dorsale", "butees_modules_deg/C3_cheville/{c}/flexion_plantaire"),
    ("C3", "sous_talienne", "inversion", "eversion", "fr3d/articulations/mesures_c1_c3.json",
     "butees_modules_deg/C3_cheville/{c}/inversion", "butees_modules_deg/C3_cheville/{c}/eversion"),
    ("C4", "extension", "extension", "flexion", "fr3d/articulations/mesures_c4.json",
     "butees_modules_deg/C4_orteils/{c}/extension", "butees_modules_deg/C4_orteils/{c}/flexion"),
)
AXIALES = ("A1", "A4")


def ddl_depuis_artefacts(racine) -> dict:
    """{id: ddl} : chaque DDL signé, borné par les butées LUES dans les artefacts (doc § 2.1). Pour A1 / A4, la borne est
    le total des rotules et `rotules_plus` / `rotules_moins` donnent la répartition."""
    cache, out = {}, {}
    for art, nom, mp, mm, fichier, ch_p, ch_m in _SOURCES:
        if fichier not in cache:
            cache[fichier] = _lire(racine, fichier)
        d = cache[fichier]
        for c in ((None,) if art in AXIALES else COTES):
            cid = art if c is None else f"{art}.{c}"
            vp = _chemin(d, ch_p.format(c=c))
            vm = _chemin(d, ch_m.format(c=c)) if ch_m else 0.0
            e = {"id": f"{cid}.{nom}", "articulation": cid, "nom": nom, "plus": mp, "moins": mm,
                 "source": {"artefact": fichier, "plus": ch_p.format(c=c), "moins": ch_m.format(c=c) if ch_m else None}}
            if isinstance(vp, list):
                e["rotules_plus"], e["rotules_moins"] = list(vp), list(vm)
                e["hi"], e["lo"] = round(math.fsum(vp), 6), -round(math.fsum(vm), 6)
            else:
                e["hi"], e["lo"] = float(vp), -float(vm)
            out[e["id"]] = e
    return out


# ------------------------------------------------------------------------------------------------ cinématique
class Cinematique:
    """L'arbre des sites (racine : bassin) ; chaque lien porte ses DDL et sa matrice locale (doc § 2.1, ordre de
    composition). Les centres et les axes sont ceux des modules d'articulation."""

    def __init__(self, ddls: dict):
        from fr3d.articulations import a1_lombaire as A1
        from fr3d.articulations import a4_cou as A4
        from fr3d.articulations import b2_epaule as B2
        from fr3d.articulations import b3_coude as B3
        from fr3d.articulations import b4_poignet as B4
        from fr3d.articulations import c1_hanche as C1
        from fr3d.articulations import c2_genou as C2
        from fr3d.articulations import c3_cheville as C3
        from fr3d.articulations import c4_orteils as C4
        self.ddls = ddls
        self.liens = {}   # site enfant -> (parent, articulation, [(ddl id, centre, axe +, axe −, part + , part −)])

        def ax(mod, nom, c=None):
            m = [m for m in mod.MOUVEMENTS if m.nom == nom][0]
            return m.axe_gauche if c is None else m.axe(c)

        def axial(mod, art, k, centre):
            out = []
            for nom in ("flexion", "inclinaison", "rotation"):
                d = ddls[f"{art}.{nom}"]
                sp, sm = math.fsum(d["rotules_plus"]), math.fsum(d["rotules_moins"])
                out.append((d["id"], centre, ax(mod, d["plus"]), ax(mod, d["moins"]),
                            d["rotules_plus"][k] / sp if sp else 0.0, d["rotules_moins"][k] / sm if sm else 0.0))
            return out

        for k, li in enumerate(A1.liaisons()):
            enfant = li["os_haut"]
            self.liens[enfant] = (li["os_bas"], "A1", axial(A1, "A1", k, li["centre"]))
        for k, li in enumerate(A4.liaisons()):
            enfant = {"cervicales": "cou"}.get(li["os_haut"], li["os_haut"])
            parent = {"cervicales": "cou"}.get(li["os_bas"], li["os_bas"])
            self.liens[enfant] = (parent, "A4", axial(A4, "A4", k, li["centre"]))
        for c in COTES:
            def un(art, nom, mod, centre):
                d = ddls[f"{art}.{c}.{nom}"]
                return (d["id"], centre, ax(mod, d["plus"], c), ax(mod, d["moins"], c) if d["moins"] else None, 1.0, 1.0)
            b2, w = B2.centre(c), B4.centre(c)
            self.liens[f"bras.{c}"] = ("thorax", f"B2.{c}", [un("B2", n, B2, b2) for n in ("flexion", "abduction",
                                                                                              "rotation")])
            self.liens[f"avant_bras.{c}"] = (f"bras.{c}", f"B3.{c}", [un("B3", "flexion", B3, B3.centre(c))])
            self.liens[f"radius.{c}"] = (f"avant_bras.{c}", f"B4.{c}", [un("B4", "pronation", B4, w)])
            self.liens[f"carpe.{c}"] = (f"radius.{c}", f"B4.{c}", [un("B4", "flexion", B4, w)])
            self.liens[f"main.{c}"] = (f"carpe.{c}", f"B4.{c}", [un("B4", "inclinaison", B4, w)])
            self.liens[f"doigts.{c}"] = (f"main.{c}", None, [])
            self.liens[f"cuisse.{c}"] = ("bassin", f"C1.{c}", [un("C1", n, C1, C1.centre(c)) for n in
                                                               ("flexion", "abduction", "rotation")])
            self.liens[f"tibia.{c}"] = (f"cuisse.{c}", f"C2.{c}", [un("C2", "flexion", C2, C2.centre(c))])
            self.liens[f"talus.{c}"] = (f"tibia.{c}", f"C3.{c}", [un("C3", "talocrurale", C3, C3.centre(c))])
            self.liens[f"pied.{c}"] = (f"talus.{c}", f"C3.{c}", [un("C3", "sous_talienne", C3,
                                                                    C3.centre_sous_talien(c))])
            self.liens[f"orteils.{c}"] = (f"pied.{c}", f"C4.{c}", [un("C4", "extension", C4, C4.centre(c))])
        manquants = set(sites()) - set(self.liens) - {"bassin"}
        if manquants:
            raise ValueError(f"sites sans lien : {sorted(manquants)}")

    def ascendants(self, s: str) -> list[str]:
        out = [s]
        while s != "bassin":
            s = self.liens[s][0]
            out.append(s)
        return out

    def chemin(self, a: str, b: str) -> tuple[list[str], list[str]]:
        """(sites du chemin de a à b, a et b compris ; DDL des liens du chemin, triés)."""
        A, B = self.ascendants(a), self.ascendants(b)
        commun = next(s for s in A if s in B)
        sa, sb = A[:A.index(commun)], B[:B.index(commun)]
        ddl = sorted({d for s in sa + sb for d, *_ in self.liens[s][2]})
        return sa + [commun] + list(reversed(sb)), ddl

    def locale(self, s: str, q: dict):
        M = identite()
        for d, centre, ap, am, fp, fm in self.liens[s][2]:
            v = q.get(d, 0.0)
            if v > 0:
                M = mul(M, rot4(centre, ap, v * fp))
            elif v < 0:
                M = mul(M, rot4(centre, am, -v * fm))
        return M

    def monde(self, s: str, q: dict, cache: dict | None = None):
        cache = {} if cache is None else cache
        if s in cache:
            return cache[s]
        if s == "bassin":
            M = identite()
        else:
            M = mul(self.monde(self.liens[s][0], q, cache), self.locale(s, q))
        cache[s] = M
        return M

    def relative(self, a: str, b: str, q: dict):
        """T_AB(q) : un point du repère de a (os au repos) -> repère de b."""
        cache = {}
        return mul(inv_rigide(self.monde(b, q, cache)), self.monde(a, q, cache))


def leviers(cin: Cinematique, a: str, b: str, ids: list[str], points) -> list[list[float]]:
    """Révision 6 (§ 3.8) : pour chaque point (repère de a au repos), la borne G_j (cm/rad) de |∂p/∂θ_j|, où
    p = T_ab(q) · point et θ_j parcourt les DDL `ids` (les autres au repos).

    Chaque lien est une suite de rotations autour de son centre ; un DDL y tourne de facteur × θ (le plus grand des
    facteurs + et −). La vitesse est au plus facteur × |z − c|, z le point après les rotations en aval ; les rotations
    conservent la distance à leur centre, d'où, en remontant les liens balayés depuis le bout de la chaîne :
    D = |x − c_premier|, puis D += |c_précédent − c|. Côté b, on continue depuis le dernier centre du côté a."""
    A, B = cin.ascendants(a), cin.ascendants(b)
    commun = next(s for s in A if s in B)
    sa, sb = A[:A.index(commun)], B[:B.index(commun)]
    voulus = set(ids)

    def balayes(sites_):
        out = []
        for s in sites_:
            ddl = [(d, centre, max(fp, fm)) for d, centre, _, _, fp, fm in cin.liens[s][2] if d in voulus]
            if ddl:
                out.append((ddl[0][1], [(d, f) for d, _, f in ddl]))
        return out
    chaine = balayes(sa) + balayes(list(reversed(sb)))   # côté a du bout vers la racine, puis côté b vers son bout
    col = {d: n for n, d in enumerate(ids)}
    res = []
    for x in points:
        G = [0.0] * len(ids)
        D, prec = None, None
        for c, ddl in chaine:
            D = math.dist(x, c) if D is None else D + math.dist(prec, c)
            for d, f in ddl:
                G[col[d]] += f * D     # un DDL réparti sur plusieurs rotules (A1, A4) les tourne toutes : on somme
            prec = c
        res.append(G)
    return res


# ------------------------------------------------------------------------------------------------ zones de compression
_BRAS = ("bras", "avant_bras", "radius", "carpe", "main", "doigts")
_TRONC_BAS = ("bassin", "lombaire_1", "lombaire_2", "lombaire_3")


def zones_de_compression() -> dict:
    """Les seules zones où l'on arbitre (doc § 1.2, révision 2) : {zone: (paires de sites, articulations dont les DDL
    sont balayés ou None = toutes celles du chemin)}. Ailleurs, deux segments qui se rencontrent se touchent par leurs
    corps : c'est le corps qui arrête le geste, aucune enveloppe n'est entaillée."""
    def toutes(groupe):
        return [(a, b) for i, a in enumerate(groupe) for b in groupe[i + 1:]]

    def croise(g1, g2):
        return [(a, b) for a in g1 for b in g2]
    z = {"taille": (toutes(("bassin", "lombaire_1", "lombaire_2", "lombaire_3", "thorax")), None),
         "cou": (toutes(("thorax", "cou", "tete")), None)}
    for c in COTES:
        z[f"aisselle.{c}"] = ([("thorax", f"bras.{c}")], None)
        z[f"coude.{c}"] = ([(f"bras.{c}", f"avant_bras.{c}")], None)
        z[f"poignet.{c}"] = (toutes(tuple(f"{s}.{c}" for s in ("avant_bras", "radius", "carpe", "main", "doigts"))), None)
        # pli de l'aine : la cuisse contre le bassin (révision 3 : plus la cuisse contre lombaires et thorax)
        z[f"aine.{c}"] = ([("bassin", f"cuisse.{c}")], None)
        z[f"genou.{c}"] = ([(f"cuisse.{c}", f"tibia.{c}")], None)
        z[f"cheville.{c}"] = (toutes(tuple(f"{s}.{c}" for s in ("tibia", "talus", "pied", "orteils"))), None)
        # bras pendant contre la hanche (contact mesuré à l'étape 4 en inclinant le buste) : bras et jambes au repos,
        # seule la colonne est balayée (révision 3 : plus la hanche)
        z[f"bras_hanche.{c}"] = (croise(tuple(f"{s}.{c}" for s in _BRAS), _TRONC_BAS + (f"cuisse.{c}",)), ("A1",))
    return z


def paires_de_compression() -> dict:
    """{« a / b » (triés) : {"a", "b", "zone", "articulations"}} ; une paire appartient à une seule zone."""
    out = {}
    for zone, (paires, arts) in sorted(zones_de_compression().items()):
        for a, b in paires:
            x, y = sorted((a, b))
            cle = f"{x} / {y}"
            if cle in out:
                raise ValueError(f"{cle} dans deux zones ({out[cle]['zone']}, {zone})")
            out[cle] = {"a": x, "b": y, "zone": zone, "articulations": arts}
    return out


def ddl_de_paire(cin: Cinematique, a: str, b: str, articulations) -> list[str]:
    """Les DDL balayés pour une paire : ceux du chemin, restreints aux `articulations` de sa zone si elle en nomme."""
    ids = cin.chemin(a, b)[1]
    if articulations is None:
        return ids
    return [i for i in ids if cin.ddls[i]["articulation"] in articulations]


def paires_calculees(cin: Cinematique) -> dict:
    """Les paires de compression qui touchent un segment calculé, avec leurs DDL."""
    calc = set(segments_calcules())
    out = {}
    for cle, p in paires_de_compression().items():
        if p["a"] in calc or p["b"] in calc:
            out[cle] = {**p, "ddl": ddl_de_paire(cin, p["a"], p["b"], p["articulations"])}
    return out


# ------------------------------------------------------------------------------------------------ échantillonnage (§ 3.2)
def methode(dim: int) -> str:
    return "grille" if dim <= REGLE["dim_max_grille"] else "rd"


def intervalles(d: dict, k: int) -> int:
    L = d["hi"] - d["lo"]
    return 0 if L <= 0 else math.ceil(L / REGLE["pas_initial_deg"] - 1e-9) * 2 ** k


def _phi(dim: int) -> float:
    x = 2.0
    for _ in range(60):
        x = x - (x ** (dim + 1) - x - 1) / ((dim + 1) * x ** dim - 1)
    return x


def suite_rd(dim: int, n: int) -> list[list[float]]:
    """Les n premiers points de la suite R_d (Roberts) dans [0, 1)^dim : x_i = frac(0,5 + i α), i = 1..n ; préfixes
    emboîtés."""
    g = _phi(dim)
    alpha = [(1.0 / g) ** (j + 1) for j in range(dim)]
    return [[(0.5 + i * a) % 1.0 for a in alpha] for i in range(1, n + 1)]


def poses_paire(ids: list[str], ddls: dict, k: int, q_ref: dict, articulations: dict) -> list[dict]:
    """Les poses du niveau k d'une paire dont le chemin porte les DDL `ids` (doc § 3.2) : repos et pose de référence en
    tête, puis la grille ou la suite R_d (+ extrêmes). `articulations` : {articulation: [ids de ses DDL du chemin]}."""
    poses = [{}, {i: q_ref.get(i, 0.0) for i in ids if q_ref.get(i, 0.0)}]
    if not ids:
        return poses
    if methode(len(ids)) == "grille":
        axes = []
        for i in ids:
            d, n = ddls[i], intervalles(ddls[i], k)
            axes.append([d["lo"] + (d["hi"] - d["lo"]) * j / n for j in range(n + 1)] if n else [d["lo"]])
        grille = [[]]
        for a in axes:
            grille = [g + [v] for g in grille for v in a]
        poses += [dict(zip(ids, g)) for g in grille]
        return poses
    N = REGLE["n0_rd"] * 2 ** k
    for u in suite_rd(len(ids), N):
        poses.append({i: ddls[i]["lo"] + (ddls[i]["hi"] - ddls[i]["lo"]) * x for i, x in zip(ids, u)})
    for i in ids:
        poses += [{i: ddls[i]["lo"]}, {i: ddls[i]["hi"]}]
    for art in sorted(articulations):
        sous = articulations[art]
        for m in range(2 ** len(sous)):
            poses.append({i: (ddls[i]["hi"] if (m >> b) & 1 else ddls[i]["lo"]) for b, i in enumerate(sous)})
    return poses


def cle_pose(q: dict) -> str:
    """Clé d'une pose (DDL nuls omis, valeurs arrondies à 1e-9°) : deux poses égales ont la même clé."""
    return json.dumps({i: round(v, 9) for i, v in sorted(q.items()) if round(v, 9) != 0.0})


def poses_distinctes(ids: list[str], ddls: dict, k: int, q_ref: dict, articulations: dict) -> dict:
    """{clé : pose} des poses du niveau k, chaque pose une fois, dans l'ordre de poses_paire."""
    out = {}
    for q in poses_paire(ids, ddls, k, q_ref, articulations):
        out.setdefault(cle_pose(q), q)
    return out


def poses_nouvelles(ids: list[str], ddls: dict, k: int, q_ref: dict, articulations: dict) -> list[dict]:
    """Les poses du niveau k absentes du niveau k − 1 (niveaux emboîtés) : ce qu'un niveau ajoute. Fonction pure : le
    lanceur et les processus de calcul en tirent la même liste, dans le même ordre."""
    avant = set(poses_distinctes(ids, ddls, k - 1, q_ref, articulations)) if k > 0 else set()
    return [q for c, q in poses_distinctes(ids, ddls, k, q_ref, articulations).items() if c not in avant]


def cardinal_attendu(ids: list[str], ddls: dict, k: int, articulations: dict) -> int:
    if not ids:
        return 2
    if methode(len(ids)) == "grille":
        p = 1
        for i in ids:
            p *= intervalles(ddls[i], k) + 1
        return 2 + p
    return 2 + REGLE["n0_rd"] * 2 ** k + 2 * len(ids) + sum(2 ** len(v) for v in articulations.values())


def pas_max_deg(ids: list[str], ddls: dict, k: int) -> float | None:
    if not ids or methode(len(ids)) != "grille":
        return None
    return max((ddls[i]["hi"] - ddls[i]["lo"]) / intervalles(ddls[i], k) for i in ids if intervalles(ddls[i], k))


def articulations_du_chemin(cin: Cinematique, ids: list[str]) -> dict:
    out = {}
    for i in ids:
        out.setdefault(cin.ddls[i]["articulation"], []).append(i)
    return {a: sorted(v) for a, v in out.items()}


# ------------------------------------------------------------------------------------------------ grille de nœuds, RLE
def rle(noeuds) -> list[int]:
    """Ensemble de nœuds (i, j, k) -> plages [i0, i1, j, k, ...] (i0..i1 inclus), triées par (k, j, i)."""
    out = []
    for i, j, k in sorted(noeuds, key=lambda n: (n[2], n[1], n[0])):
        if out and out[-2] == j and out[-1] == k and out[-3] == i - 1:
            out[-3] = i
        else:
            out += [i, i, j, k]
    return out


def de_rle(plages: list[int]) -> set:
    s = set()
    for n in range(0, len(plages), 4):
        i0, i1, j, k = plages[n:n + 4]
        s.update((i, j, k) for i in range(i0, i1 + 1))
    return s


def noeud(p, h):
    return (round(p[0] / h), round(p[1] / h), round(p[2] / h))


def interieurs(ens: set) -> set:
    """Nœuds dont les six voisins sont dans l'ensemble."""
    v = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))
    return {n for n in ens if all((n[0] + a, n[1] + b, n[2] + c) in ens for a, b, c in v)}


# ------------------------------------------------------------------------------------------------ marge (§§ 3.5, 3.7)
def marge() -> float:
    """Révision 5 (§ 3.7) : la marge est FIXE, la même pour tous les segments ; elle ne dépend plus de la convergence."""
    return REGLE["marge_fixe_cm"]


def seuil_fixe() -> float:
    """Seuil d'appartenance d'un nœud à l'enveloppe : d_B − d_A ≥ 2 m (révision 5)."""
    return round(2 * marge(), 4)


def marge_couplee(delta_t_cm: float, delta_grille_cm: float = 0.0) -> float:
    """La marge d'avant la révision 5 (§ 3.5) : m = max(0,25 ; 2 Δt ; Δ_grille). Gardée pour la comparaison de la passe
    de découplage (§ 3.7, étape 2) seulement ; elle ne fixe plus aucun gabarit."""
    return round(max(REGLE["marge_min_cm"], REGLE["facteur_convergence"] * delta_t_cm, delta_grille_cm), 4)


def variation_carte(a: dict, b: dict) -> float:
    return max(abs(x - y) for x, y in zip(_plat(a["carte"]), _plat(b["carte"])))


def converge(niveaux: list[dict]) -> tuple[bool, float, float]:
    """(critère de la révision 5 tenu entre les deux derniers niveaux, variation relative du volume, variation max de la
    carte).

    Critère (révision 5, docs/FR3DV2-24-enveloppes.md § 3.7) — sur le CHAMP, pas sur un volume qui dépend du seuil :
    variation maximale d'une case de la carte (calculée au seuil fixe) ≤ 0,25 cm ET 99e centile de |s_k − s_{k−1}| sur
    les nœuds suivis ≤ 0,25 cm (`champ_p99_cm`, porté par le dernier niveau). Le volume est publié, il ne juge pas."""
    if len(niveaux) < 2:
        return False, math.inf, math.inf
    a, b = niveaux[-2], niveaux[-1]
    dv = abs(b["volume_cm3"] - a["volume_cm3"]) / max(b["volume_cm3"], 1e-9)
    dt = variation_carte(a, b)
    p99 = b.get("champ_p99_cm")
    ok = dt <= REGLE["seuil_carte_cm"] and p99 is not None and p99 <= REGLE["seuil_champ_p99_cm"]
    return ok, dv, dt


def statut(segment: str, niveaux: list[dict], preuve: dict | None = None, prudence: dict | None = None) -> str | None:
    """Statut d'un segment (révision 5, § 3.7, point 3) : « reporté » (nommé dans la règle avec sa raison), « convergé »,
    « borne supérieure » (critère non tenu au dernier essai autorisé, nommé dans la règle), sinon None (échec)."""
    if segment in REGLE["reportes"]:
        return "reporté"
    if converge(niveaux)[0]:
        return "convergé"
    if preuve is not None and preuve_valide(niveaux, preuve)[0]:
        return "convergé sur preuve"     # révision 6 (§ 3.8)
    if prudence is not None and prudence_valide(niveaux, prudence)[0]:
        # § 3.9 : la grille ne converge pas ; le segment est admis par la prudence, que porte le champ « prudence »
        return STATUT_NON_CONVERGE
    kmax = REGLE["borne_superieure"].get(segment)
    # correction de Pepper (§ 3.7 point 3) : la carte la plus fine majore l'enveloppe ; sans preuve de complétude écrite
    # dans la règle, elle n'est pas sûre et le segment reste non convergé
    if kmax is not None and niveaux and niveaux[-1]["k"] == kmax and REGLE["preuves_de_completude"].get(segment):
        return "borne supérieure"
    return None


def cases_qui_bougent(niveaux: list[dict]) -> list[tuple[float, int]]:
    """Les cases (t, secteur) dont la variation entre les deux derniers niveaux dépasse le seuil de la carte (§ 3.7)."""
    if len(niveaux) < 2:
        return []
    a, b = niveaux[-2]["carte"], niveaux[-1]["carte"]
    return [(t, j) for t, la, lb in zip(REGLE["stations"], a, b) for j, (x, y) in enumerate(zip(la, lb))
            if abs((x or 0.0) - (y or 0.0)) > REGLE["seuil_carte_cm"] + 1e-9]


def preuve_valide(niveaux: list[dict], preuve: dict | None) -> tuple[bool, list[str]]:
    """Révision 6 (§ 3.8) : la preuve couvre exactement les cases qui bougent au dernier niveau, chacune certifiée
    (aucun contre-exemple, e_n − e_bas ≤ 0,25 cm, calcul non vide), et le champ tient (p99)."""
    pb = []
    if not isinstance(preuve, dict) or not preuve:
        return False, ["pas de preuve (révision 6)"]
    if len(niveaux) < 2:
        return False, ["moins de deux niveaux"]
    if preuve.get("niveau") != niveaux[-1]["k"]:
        pb.append(f"preuve au niveau {preuve.get('niveau')} ≠ dernier niveau {niveaux[-1]['k']}")
    p99 = niveaux[-1].get("champ_p99_cm")
    if p99 is None or p99 > REGLE["seuil_champ_p99_cm"]:
        pb.append(f"champ p99 {p99} cm > {REGLE['seuil_champ_p99_cm']}")
    attendues = {(round(t, 1), j) for t, j in cases_qui_bougent(niveaux)}
    cases = preuve.get("cases", [])
    couvertes = {(round(c["t"], 1), c["secteur"]) for c in cases}
    if couvertes != attendues:
        pb.append(f"cases prouvées {sorted(couvertes)} ≠ cases qui bougent {sorted(attendues)}")
    for c in cases:
        if c.get("contre_exemples", 1) != 0:
            pb.append(f"case t={c['t']} secteur {c['secteur']} : {c.get('contre_exemples')} contre-exemple(s)")
        if c.get("e_n_cm") is None or c.get("e_bas_cm") is None or \
                c["e_n_cm"] - c["e_bas_cm"] > REGLE["seuil_carte_cm"] + 1e-9:
            pb.append(f"case t={c['t']} secteur {c['secteur']} : e_n {c.get('e_n_cm')} − e_bas {c.get('e_bas_cm')} "
                      f"> {REGLE['seuil_carte_cm']}")
    if not preuve.get("paires") or any(p.get("cellules_evaluees", 0) <= 0 for p in preuve["paires"].values()):
        pb.append("calcul de la preuve vide")
    if preuve.get("budget_depasse"):
        pb.append("budget dépassé")
    # correction de s_bas (2026-12-08) : une borne non calculée n'est pas une borne ; « non prouvé » refuse le statut
    if preuve.get("version") != 2 or not preuve.get("toutes_paires_finies"):
        pb.append("preuve d'avant la correction de s_bas, ou une paire n'a pas fini sa recherche")
    for p, d in (preuve.get("paires") or {}).items():
        if not d.get("finie"):
            pb.append(f"paire {p} : recherche non finie (budget, ou non évaluée)")
    for c in cases:
        if c.get("noeuds_non_prouves", 1) != 0:
            pb.append(f"case t={c['t']} secteur {c['secteur']} : {c.get('noeuds_non_prouves')} nœud(s) non prouvé(s)")
    return not pb, pb


POCHE_CONTACT = "contact mesuré"
POCHE_PRUDENCE = "non prouvée, retirée par prudence"
POCHE_TABLE = "retirée sur mesure, pose de la table hors balayage"   # § 7.6 : la marge y est MESURÉE, pas inconnue
STATUT_NON_CONVERGE = "non convergé"      # convergence de grille ; l'admission vient alors du champ « prudence »
PRUDENCE_POCHES = "poches retirées"
PRUDENCE_TABLE = "retraits hors balayage"


def prudence_attendue(e: dict) -> str:
    """Le champ « prudence » d'un segment, redonné par ce que l'artefact contient : distinct du statut de convergence."""
    parts = []
    if e.get("prudence"):
        parts.append(PRUDENCE_POCHES)
    if (e.get("poses_hors_balayage") or {}).get("noeuds_retires"):
        parts.append(PRUDENCE_TABLE)
    return " + ".join(parts) or "aucune"


def case_du_noeud(noeud, h: float, axe) -> tuple[float, int] | None:
    """La case (t, secteur) de la carte (§ 1.3, § 5) où tombe un nœud h·(i, j, k), sur l'axe publié de la carte : même
    repère (secteur 0 vers l'avant, sens direct autour de l'axe) que fr3d/blender/enveloppes.carte. None : hors des
    stations (t < −0,25 ou > 1,25) ou sur l'axe."""
    P0, P1 = axe
    u = [b - a for a, b in zip(P0, P1)]
    L = math.sqrt(sum(x * x for x in u))
    u = [x / L for x in u]
    av = (0.0, -1.0, 0.0) if abs(u[1]) < 0.9 else (0.0, 0.0, 1.0)
    d = sum(a * b for a, b in zip(av, u))
    e1 = [a - d * b for a, b in zip(av, u)]
    n1 = math.sqrt(sum(x * x for x in e1))
    e1 = [x / n1 for x in e1]
    e2 = [u[1] * e1[2] - u[2] * e1[1], u[2] * e1[0] - u[0] * e1[2], u[0] * e1[1] - u[1] * e1[0]]
    x = [c * h - p for c, p in zip(noeud, P0)]
    s = sum(a * b for a, b in zip(x, u))
    t = s / L
    if t < REGLE["stations"][0] - 0.05 or t > REGLE["stations"][-1] + 0.05:
        return None
    r = [a - s * b for a, b in zip(x, u)]
    c1, c2 = sum(a * b for a, b in zip(r, e1)), sum(a * b for a, b in zip(r, e2))
    if abs(c1) + abs(c2) < 1e-9:
        return None
    j = round(math.atan2(c2, c1) / (2 * math.pi / REGLE["secteurs"])) % REGLE["secteurs"]
    return round(min(REGLE["stations"], key=lambda st: abs(st - t)), 1), int(j)


def prudence_admise(niveaux: list[dict]) -> bool:
    """La règle prudente (§ 3.9) ne s'applique qu'à un segment dont le CHAMP tient (p99 ≤ 0,25 cm au dernier pas) :
    elle retire les poches de la carte, elle ne répare pas un champ instable."""
    if len(niveaux) < 2 or converge(niveaux)[0]:
        return False
    p99 = niveaux[-1].get("champ_p99_cm")
    return p99 is not None and p99 <= REGLE["seuil_champ_p99_cm"]


def prudence_valide(niveaux: list[dict], prudence: dict | None, gabarit: set | None = None,
                    carte: list | None = None) -> tuple[bool, list[str]]:
    """§ 3.9 : les poches sont exactement les cases qui bougent ; un nœud ne reste dans l'enveloppe que s'il est PROUVÉ
    (valeur prudente calculée et ≥ seuil) ; un nœud non prouvé ou sous le seuil sort, et n'est pas dans le gabarit ;
    l'épaisseur prudente de chaque poche est celle de la carte publiée."""
    pb = []
    if not isinstance(prudence, dict):
        return False, ["pas de dossier de prudence"]
    if not prudence_admise(niveaux):
        pb.append("règle prudente non admise : le champ ne tient pas (p99) ou le segment converge déjà")
    if prudence.get("niveau") != niveaux[-1]["k"]:
        pb.append(f"prudence au niveau {prudence.get('niveau')} ≠ dernier niveau {niveaux[-1]['k']}")
    attendues = {(round(t, 1), j) for t, j in cases_qui_bougent(niveaux)}
    poches = prudence.get("poches", [])
    if {(round(p["t"], 1), p["secteur"]) for p in poches} != attendues:
        pb.append(f"poches ≠ cases qui bougent {sorted(attendues)}")
    seuil = seuil_fixe()
    for p in poches:
        # deux statuts distincts (§ 7.4) : « contact mesuré » si et seulement si la grille du dernier niveau met la case
        # à 0,00 cm ; sinon « non prouvée, retirée par prudence », avec sa raison
        e_n = niveaux[-1]["carte"][REGLE["stations"].index(round(p["t"], 1))][p["secteur"]]
        attendu = POCHE_CONTACT if e_n is not None and e_n <= 1e-9 else POCHE_PRUDENCE
        if p.get("statut_poche") != attendu:
            pb.append(f"poche t={p['t']} s{p['secteur']} : statut « {p.get('statut_poche')} » ≠ « {attendu} » "
                      f"(épaisseur de la grille {e_n} cm)")
        if not p.get("raison"):
            pb.append(f"poche t={p['t']} s{p['secteur']} : statut sans raison")
        for n in p.get("noeuds", []):
            v = n.get("valeur_prudente_cm")
            doit_sortir = v is None or v < seuil - 1e-9
            if doit_sortir and not n.get("sort"):
                pb.append(f"poche t={p['t']} s{p['secteur']} : nœud {n['noeud']} non prouvé ou sous le seuil gardé")
            if gabarit is not None and n.get("sort") and tuple(n["noeud"]) in gabarit:
                pb.append(f"poche t={p['t']} s{p['secteur']} : nœud {n['noeud']} sorti mais encore dans le gabarit")
        if carte is not None:
            e = carte[REGLE["stations"].index(round(p["t"], 1))][p["secteur"]]
            if e != p.get("e_prudente_cm"):
                pb.append(f"poche t={p['t']} s{p['secteur']} : carte {e} ≠ épaisseur prudente {p.get('e_prudente_cm')}")
    return not pb, pb


def converge_origine(niveaux: list[dict]) -> bool:
    """Le critère d'origine (§ 3.4 avant la révision 4 : volume ≤ 1 % ET carte ≤ 0,25 cm) : il choisit toujours les
    segments qui reçoivent le niveau 3."""
    if len(niveaux) < 2:
        return False
    a, b = niveaux[-2], niveaux[-1]
    dv = abs(b["volume_cm3"] - a["volume_cm3"]) / max(b["volume_cm3"], 1e-9)
    return dv <= REGLE["seuil_volume_relatif"] and variation_carte(a, b) <= REGLE["seuil_carte_cm"]


def _plat(carte):
    return [v if v is not None else 0.0 for ligne in carte for v in ligne]


# ------------------------------------------------------------------------------------------------ contrôles (§ 6)
def controle_butees(art: dict, racine) -> tuple[list[str], list[str]]:
    """1. Les bornes de chaque DDL de l'artefact sont celles relues dans les artefacts cités."""
    lignes, err = [], []
    relu = ddl_depuis_artefacts(racine)
    pris = art.get("ddl", {})
    for i in sorted(relu):
        if i not in pris:
            err.append(f"{i} : absent de l'artefact")
            continue
        for b in ("lo", "hi"):
            if abs(pris[i][b] - relu[i][b]) > 1e-9:
                err.append(f"{i} : borne {b} {pris[i][b]} ≠ {relu[i][b]} relue dans {relu[i]['source']['artefact']}")
    lignes.append(f"{len(relu)} DDL relus dans 4 artefacts ; {len(pris)} dans l'artefact d'enveloppes")
    return lignes, err


def controle_non_vide(art: dict) -> tuple[list[str], list[str]]:
    """2. Chaque segment calculé a un gabarit non vide et une carte complète (15 stations × 16 secteurs)."""
    lignes, err = [], []
    segs = art.get("segments", {})
    for s in segments_calcules():
        e = segs.get(s)
        if e is None:
            err.append(f"{s} : absent")
            continue
        n = len(de_rle(e["gabarit"]["plages"]))
        carte = e.get("carte", {}).get("epaisseur_cm", [])
        complet = len(carte) == len(REGLE["stations"]) and all(len(l) == REGLE["secteurs"] for l in carte)
        reporte = s in REGLE["reportes"]
        lignes.append(f"{s} : {n} nœuds ({round(n * art['h_cm'] ** 3, 1)} cm³), carte {'complète' if complet else 'INCOMPLÈTE'}"
                      + (f" — reporté ({REGLE['reportes'][s]})" if reporte else ""))
        if n == 0 and not reporte:   # un segment reporté (révision 5) n'a pas d'enveloppe publiée dans cette passe
            err.append(f"{s} : gabarit vide")
        if n != e["gabarit"]["noeuds"]:
            err.append(f"{s} : {n} nœuds relus ≠ {e['gabarit']['noeuds']} déclarés")
        if not complet:
            err.append(f"{s} : carte incomplète")
    return lignes, err


def _pose_ref(art, cin, s):
    return cin.monde(s, art["pose_reference"]["q"])


def controle_silhouette(art: dict, cin: Cinematique) -> tuple[list[str], list[str]]:
    """3. Chaque nœud du gabarit, porté par la pose de référence, tombe dans la silhouette : sur un nœud de la silhouette
    (segment non déplacé par la pose de référence), ou à côté d'un de ses 8 nœuds voisins sinon (tolérance d'une
    maille, déclarée)."""
    lignes, err = [], []
    h = art["h_cm"]
    sil = de_rle(art["silhouette"]["plages"])
    for s in segments_calcules():
        e = art["segments"].get(s)
        if e is None:
            continue
        M = _pose_ref(art, cin, s)
        fixe = all(abs(M[i][j] - (1.0 if i == j else 0.0)) < 1e-12 for i in range(3) for j in range(4))
        dehors = 0
        for n in de_rle(e["gabarit"]["plages"]):
            p = appliquer(M, (n[0] * h, n[1] * h, n[2] * h))
            if fixe:
                ok = n in sil
            else:
                f = [math.floor(p[a] / h) for a in range(3)]
                ok = any((f[0] + a, f[1] + b, f[2] + c) in sil for a in (0, 1) for b in (0, 1) for c in (0, 1))
            dehors += not ok
        lignes.append(f"{s} : {dehors} nœud(s) hors de la silhouette ({'nœud exact' if fixe else 'à une maille près'})")
        if dehors:
            err.append(f"{s} : {dehors} nœud(s) du gabarit hors de la silhouette")
    return lignes, err


def controle_penetration(art: dict, cin: Cinematique) -> tuple[list[str], list[str]]:
    """4. Aux poses témoins de chaque paire retenue (recalculées ici depuis les DDL) : aucun point d'ossature du voisin,
    aucun nœud de son enveloppe (s'il est calculé), ne tombe sur un nœud intérieur du gabarit."""
    lignes, err = [], []
    h = art["h_cm"]
    gab = {s: de_rle(e["gabarit"]["plages"]) for s, e in art["segments"].items()}
    inter = {s: interieurs(g) for s, g in gab.items()}
    pts = {s: [tuple(p) for p in v] for s, v in art["ossature_points"].items()}
    n_poses = n_pts = 0
    for cle, p in sorted(art["paires"].items()):
        if not p.get("retenue"):
            continue
        a, b = p["a"], p["b"]
        for x, y in ((a, b), (b, a)):
            if x not in inter:
                continue
            voisins = list(pts.get(y, []))
            if y in gab:
                voisins += [(n[0] * h, n[1] * h, n[2] * h) for n in sorted(gab[y])[::max(1, len(gab[y]) // 3000)]]
            for q in p["temoins"]:
                T = cin.relative(y, x, q)
                n_poses += 1
                n_pts += len(voisins)
                dedans = sum(noeud(appliquer(T, v), h) in inter[x] for v in voisins)
                if dedans:
                    err.append(f"{cle} : pose {q} : {dedans} point(s) de {y} dans l'enveloppe de {x}")
    lignes.append(f"{n_poses} poses témoins, {n_pts} points posés : "
                  f"{'aucune pénétration' if not err else f'{len(err)} pénétration(s)'}")
    return lignes, err


def controle_cardinalite(art: dict, cin: Cinematique) -> tuple[list[str], list[str]]:
    """5. Nombre d'échantillons de chaque paire et de chaque niveau = formule (§ 3.2) ; évalués = admissibles + projetés ;
    pas ≤ 6° au niveau retenu (grilles) ; repos admissible."""
    lignes, err = [], []
    ddls = art["ddl"]
    tot = {"grille": 0, "rd": 0}
    regle = paires_calculees(cin)
    if set(art["paires"]) != set(regle):
        err.append(f"paires ≠ zones de compression : en trop {sorted(set(art['paires']) - set(regle))[:3]}, "
                   f"manquantes {sorted(set(regle) - set(art['paires']))[:3]}")
    for cle, p in sorted(art["paires"].items()):
        ids = p["ddl"]
        arts = articulations_du_chemin(cin, ids)
        attendu = regle.get(cle, {}).get("ddl")
        if attendu != ids:
            err.append(f"{cle} : DDL {ids} ≠ DDL de sa zone {attendu}")
        if p.get("methode") != (methode(len(ids)) if ids else "repos"):
            err.append(f"{cle} : méthode {p.get('methode')} ≠ {methode(len(ids))}")
        prec = 0
        for nv in p["niveaux"]:
            k = nv["k"]
            att = cardinal_attendu(ids, ddls, k, arts)
            if nv["echantillons"] != att:
                err.append(f"{cle} niveau {k} : {nv['echantillons']} échantillons ≠ {att}")
            if not prec <= nv["distinctes"] <= nv["echantillons"]:
                err.append(f"{cle} niveau {k} : {nv['distinctes']} poses distinctes hors de [{prec}, "
                           f"{nv['echantillons']}] (emboîtement rompu)")
            if nv["evaluees"] != nv["admissibles"] + nv["projetees"]:
                err.append(f"{cle} niveau {k} : évaluées {nv['evaluees']} ≠ admissibles + projetées")
            if nv["admissibles"] + nv["non_admissibles"] != nv["distinctes"]:
                err.append(f"{cle} niveau {k} : admissibles + non admissibles ≠ poses distinctes")
            prec = nv["distinctes"]
        if not p.get("repos_admissible"):
            err.append(f"{cle} : le repos n'est pas admissible")
        if p.get("retenue"):
            kmax = max(nv["k"] for nv in p["niveaux"])
            if kmax < REGLE["niveau_production"]:
                err.append(f"{cle} : retenue, mais niveau {kmax} < {REGLE['niveau_production']}")
            pm = pas_max_deg(ids, ddls, kmax)
            if pm is not None and pm > REGLE["pas_initial_deg"] / 2 ** REGLE["niveau_production"] + 1e-9:
                err.append(f"{cle} : pas {pm:.3f}° > 6°")
            tot[p["methode"] if p["methode"] in tot else "grille"] += sum(nv["evaluees"] for nv in p["niveaux"])
        elif len(p["niveaux"]) != 1 or p.get("marge_min_criblage_cm", -1) < REGLE["crible_cm"]:
            err.append(f"{cle} : écartée sans criblage valide (marge {p.get('marge_min_criblage_cm')})")
    n_ret = sum(1 for p in art["paires"].values() if p.get("retenue"))
    lignes.append(f"{len(art['paires'])} paires, {n_ret} retenues après criblage ; poses évaluées : grilles "
                  f"{tot['grille']}, R_d {tot['rd']}")
    return lignes, err


def controle_convergence(art: dict) -> tuple[list[str], list[str]]:
    """6. Monotonie (volume entamé croissant d'un niveau au suivant) et statut de la révision 5 (§ 3.7) : « convergé »
    (carte et champ stables entre les deux derniers niveaux), « borne supérieure » (seulement pour un segment nommé dans
    la règle, à son dernier essai autorisé), « reporté » (seulement avec sa raison dans la règle). Le statut écrit dans
    l'artefact est celui que la règle redonne."""
    lignes, err = [], []
    for s in segments_calcules():
        e = art["segments"].get(s)
        if e is None:
            continue
        nv = e["convergence"]["niveaux"]
        for a, b in zip(nv, nv[1:]):
            if b["entame_noeuds"] < a["entame_noeuds"]:
                err.append(f"{s} : volume entamé décroît du niveau {a['k']} au niveau {b['k']} (emboîtement rompu)")
        ok, dv, dt = converge(nv)
        st = statut(s, nv, e.get("preuve_de_completude"), e.get("prudence"))
        # § 7.6 : le statut dit la convergence de grille, le champ « prudence » dit ce qui a été retiré, et pourquoi
        if e.get("prudence_appliquee", "aucune") != prudence_attendue(e):
            err.append(f"{s} : champ prudence « {e.get('prudence_appliquee')} » ≠ « {prudence_attendue(e)} » "
                       f"redonné par l'artefact")
        if st == STATUT_NON_CONVERGE and PRUDENCE_POCHES not in e.get("prudence_appliquee", ""):
            err.append(f"{s} : non convergé sans poches retirées : aucun statut admis")
        if e.get("prudence") is not None:
            okp, pbp = prudence_valide(nv, e["prudence"], de_rle(e["gabarit"]["plages"]),
                                       e.get("carte", {}).get("epaisseur_cm"))
            lignes.append(f"{s} : règle prudente (§ 3.9) : {'valide' if okp else pbp}")
            if not okp:
                err.append(f"{s} : règle prudente non tenue : {pbp[:3]}")
        p99 = nv[-1].get("champ_p99_cm") if nv else None
        if not ok and isinstance(e.get("preuve_de_completude"), dict):
            _, pb = preuve_valide(nv, e["preuve_de_completude"])
            lignes.append(f"{s} : preuve de complétude (révision 6) : {'valide' if not pb else pb}")
        lignes.append(f"{s} : niveaux {[x['k'] for x in nv]}, entamé {[x['entame_noeuds'] for x in nv]} nœuds ; "
                      f"dernier pas : volume {dv:.4%}, carte {dt:.3f} cm, champ p99 {p99} cm -> {st or 'NE CONVERGE PAS'}")
        if st is None:
            err.append(f"{s} : critère de convergence non tenu (carte {dt:.3f} cm, champ p99 {p99} cm)")
        elif e.get("statut") != st:
            err.append(f"{s} : statut « {e.get('statut')} » dans l'artefact ≠ « {st} » redonné par la règle")
        if st == "reporté" and e.get("raison") != REGLE["reportes"][s]:
            err.append(f"{s} : reporté sans la raison de la règle")
        if st == "borne supérieure" and e.get("preuve_de_completude") != REGLE["preuves_de_completude"][s]:
            err.append(f"{s} : borne supérieure sans la preuve de complétude de la règle")
    return lignes, err


def controle_marge(art: dict) -> tuple[list[str], list[str]]:
    """7. La marge appliquée est la marge fixe de la révision 5 (§ 3.7), et le gabarit est extrait au seuil 2 m."""
    lignes, err = [], []
    for s in segments_calcules():
        e = art["segments"].get(s)
        if e is None:
            continue
        m = marge()
        lignes.append(f"{s} : m = {m} cm, fixe (appliquée : {e['marge_cm']}, seuil {e['gabarit']['seuil_cm']} cm)")
        if abs(e["marge_cm"] - m) > 1e-4:
            err.append(f"{s} : marge {e['marge_cm']} ≠ {m}")
        if abs(e["gabarit"]["seuil_cm"] - 2 * e["marge_cm"]) > 1e-4:
            err.append(f"{s} : gabarit extrait au seuil {e['gabarit']['seuil_cm']} ≠ 2 m")
    return lignes, err


def epaisseur_noeuds(gab: set, h: float, p, n, depart_max: float = 1.0, longueur: float = 20.0) -> float | None:
    """Épaisseur du gabarit (nœuds) le long de la normale n depuis p : on avance (pas h / 4) jusqu'au premier nœud du
    gabarit (au plus depart_max), puis on compte jusqu'à en sortir. None : le gabarit n'est pas rencontré."""
    pas = h / 4
    t, debut = 0.0, None
    while t <= longueur:
        x = (p[0] + t * n[0], p[1] + t * n[1], p[2] + t * n[2])
        dedans = noeud(x, h) in gab
        if debut is None:
            if dedans:
                debut = t
            elif t > depart_max:
                return None
        elif not dedans:
            return round(t - debut, 4)
        t += pas
    return None if debut is None else round(t - debut, 4)


def controle_recoupement(art: dict, table: dict) -> tuple[list[str], list[str]]:
    """8. Pour chaque entrée de la table des dégagements dont un témoin est sur un segment calculé : l'épaisseur de son
    enveloppe le long de la normale ≤ moitié du dégagement + tolérance (h / 2 dans Blender, interpolée ; une maille h
    ici, sur les nœuds)."""
    lignes, err = [], []
    h = art["h_cm"]
    gab = {s: de_rle(e["gabarit"]["plages"]) for s, e in art["segments"].items()}
    rec = art.get("recoupement", {}).get("entrees", [])
    vus = 0
    for r in rec:
        if r["segment"] not in gab:
            continue
        vus += 1
        t_noeuds = epaisseur_noeuds(gab[r["segment"]], h, r["point_local"], r["normale_local"])
        lim = r["moitie_cm"]
        if r["epaisseur_cm"] is not None and r["epaisseur_cm"] > lim + h / 2:
            err.append(f"{r['cle']} ({r['segment']}) : enveloppe {r['epaisseur_cm']} cm > moitié du dégagement {lim} "
                       f"+ {h / 2} — l'un des deux est faux")
        if t_noeuds is not None and t_noeuds > lim + h:
            err.append(f"{r['cle']} ({r['segment']}) : enveloppe (nœuds) {t_noeuds} cm > moitié {lim} + {h}")
    lignes.append(f"{vus} témoins de la table des dégagements sur un segment calculé, {len(err)} contradiction(s)")
    # § 7.5, cas 2 : les nœuds retirés par une pose de la table hors balayage ne sont plus dans le gabarit
    for s, e in art.get("segments", {}).items():
        ph = e.get("poses_hors_balayage")
        if not ph:
            continue
        # § 7.6 : un enregistrement par nœud retiré (les entrées qui le retirent, sa case, le statut de la case) et, par
        # entrée, ses nœuds ; les deux vues doivent dire la même chose
        noeuds = ph.get("noeuds_retires", [])
        par_entree = {x["entree"]: {tuple(n) for n in x.get("noeuds", [])} for x in ph.get("entrees", [])}
        axe = e.get("carte", {}).get("axe")
        restes = [n["noeud"] for n in noeuds if tuple(n["noeud"]) in gab.get(s, set())]
        lignes.append(f"{s} : {len(noeuds)} nœud(s) retirés par {len(par_entree)} pose(s) de la table hors balayage "
                      f"(§ 7.6) : " + ", ".join(f"{k.split('/')[0]}/{k.split('/')[1]}/{k.split('/')[2]} -> {len(v)}"
                                               for k, v in par_entree.items()))
        if restes:
            err.append(f"{s} : {len(restes)} nœud(s) retirés par une pose de la table encore dans le gabarit")
        for n in noeuds:
            if not n.get("entrees") or any(tuple(n["noeud"]) not in par_entree.get(x, set()) for x in n["entrees"]):
                err.append(f"{s} : nœud {n['noeud']} : entrées {n.get('entrees')} absentes ou incohérentes avec la "
                           f"liste par entrée")
                break
            if n.get("statut_case") != POCHE_TABLE:
                err.append(f"{s} : nœud {n['noeud']} : statut de case « {n.get('statut_case')} » ≠ « {POCHE_TABLE} »")
                break
            if "case" not in n:
                err.append(f"{s} : nœud {n['noeud']} retiré sans sa case (t, secteur)")
                break
            attendu = case_du_noeud(n["noeud"], h, axe) if axe else None
            ecrit = tuple(n["case"]) if n["case"] is not None else None
            if ecrit != attendu:
                err.append(f"{s} : nœud {n['noeud']} : case écrite {ecrit} ≠ case recalculée {attendu}")
                break
        tous = {tuple(n["noeud"]) for n in noeuds}
        if set().union(*par_entree.values()) != tous if par_entree else tous:
            err.append(f"{s} : l'union des nœuds par entrée ≠ la liste des nœuds retirés")
    for r in art.get("recoupement", {}).get("classement_controle_8", []):
        if r.get("cas") == 0 and r.get("noeuds_retires") != 0:
            err.append(f"{r['entree']} ({r.get('segment')}) : pose admissible ET couverte par le balayage qui entaille "
                       f"l'enveloppe publiée ({r.get('noeuds_retires')} nœud(s), ou décompte absent)")
    attendu = entrees_recoupement(table)
    cles = {(r["cle"], r["role"]) for r in rec}
    manquants = [c for c in attendu if c not in cles]
    # FR3DV2-32 : les témoins NOMMÉS dans TEMOINS_NON_RECOUPES_ATTENDUS sont des échecs attendus (écrits en ligne) ; tout
    # autre manquant reste une erreur ; un témoin attendu qui est recoupé est une erreur : retirer le marqueur (qu'il
    # désigne toujours un témoin de la table versionnée : tests.test_enveloppes, test_marqueur_fr3dv2_32_*).
    for c, raison in TEMOINS_NON_RECOUPES_ATTENDUS.items():
        if c in manquants:
            lignes.append(f"ÉCHEC ATTENDU — témoin non recoupé {c} : {raison}")
        elif c in cles:
            err.append(f"témoin {c} recoupé : succès inattendu d'un échec attendu (FR3DV2-32) — retirer le marqueur")
    manquants = [c for c in manquants if c not in TEMOINS_NON_RECOUPES_ATTENDUS]
    if manquants:
        err.append(f"{len(manquants)} témoin(s) de la table non recoupé(s) : {manquants[:3]}…")
    return lignes, err


# FR3DV2-27 -> FR3DV2-32 « Rejouer les enveloppes après FR3DV2-27 (balayage complet, cache réutilisé) » : SORTIE —
# plus aucun échec attendu déclaré ici. Ce dictionnaire nommait un seul témoin,
# `B4_poignet/L/pronation/FR2_sq_main_pouce_cmc_manchon.L / FR2_sq_hanche_coque_haut.L` : les paramètres du pouce de
# FR3DV2-27 (butées de CMC 35 / 18, neutre 31,7 / 22,3°, orientation axiale 21°, cmc[0] 2,0) avaient porté le champ p99
# de cuisse.L du pas 3 → 4 de 0,2499 à 0,2508 cm, au-dessus du seuil 0,25 de la règle prudente (§ 3.9), et l'artefact
# d'alors ne le recoupait pas. Le balayage complet de FR3DV2-32 (niveaux 4 ET 5, 8 069 tâches, 404 103,7 s de calcul,
# 2026-12-12/13) fait tomber ce p99 à 0,0713 cm au pas 4 → 5 : cuisse.L converge (carte 0,15 cm), l'artefact régénéré
# recoupe le témoin, et le marqueur est retiré (FR3DV2-32, artefact du 2026-12-13). Le mécanisme reste : un dictionnaire
# NON VIDE nomme des témoins admis non recoupés (« ÉCHEC ATTENDU »), et tout autre manquant reste une erreur. Y remettre
# une entrée demande de la justifier ici, avec sa mesure et la condition de sortie.
TEMOINS_NON_RECOUPES_ATTENDUS = {}


def controle_surfacique(art: dict, arret: dict | None = None) -> tuple[list[str], list[str]]:
    """9. FR3DV2-26 (docs/FR3DV2-26-main-doigts.md § 3) : main.L et doigts.L, enveloppes surfaciques. Pas et seuil de la
    règle ; statut de grille redonné par le critère § 2.5 ; poches = échantillons qui bougent, ℓ publié nul, statut
    contact / prudence ; prudence redonnée ; nœuds retirés par la table cohérents avec ℓ ; aucun cas 0 qui retire.
    Un segment absent n'est admis que s'il est dans l'artefact d'arrêt avec un pas dont le volume bouge de plus de 1 %
    (règle d'arrêt § 2.5) : il n'est alors pas publié, et main.L reste « reporté » dans `segments`."""
    lignes, err = [], []
    surf = art.get("segments_surfaciques") or {}
    arretes = (arret or {}).get("arretes", {})
    for s in REGLE_SURFACE["segments"]:
        if s in surf:
            continue
        a = arretes.get(s)
        pl = None
        if a and a.get("surface_cm2") is not None:
            pl = plancher_volume(a["surface_cm2"], a.get("pas_peau_cm", -1))
        ok = (a and pl is not None and abs(a.get("plancher_volume_cm3", -1) - pl) <= 1e-6
              and (any(not volume_converge(p, pl) for p in a.get("pas_qui_arretent", []))
                   or not critere_lecture(a.get("lecture") or {})))
        if not ok:
            err.append(f"{s} : enveloppe surfacique absente, sans arrêt justifié (§ 2.5, plancher § 2.9)")
            continue
        if not a.get("pas_qui_arretent"):
            lignes.append(f"{s} : ARRÊTÉ par le critère de lecture § 2.8 ({a.get('lecture')}) — non publié")
            if s in art.get("segments", {}) and art["segments"][s].get("statut") != "reporté":
                err.append(f"{s} : arrêté en surfacique mais publié en volumique ({art['segments'][s].get('statut')})")
            continue
        p = a["pas_qui_arretent"][0]
        lignes.append(f"{s} : ARRÊTÉ par la règle § 2.5 au pas {p['pas']} (volume {100 * p['volume_ecart_relatif']:+.1f} %, "
                      f"{p['volume_ecart_absolu_cm3']:+.3f} cm³ > plancher {pl:.3f} cm³, "
                      f"ℓ max {p['l_variation_max_cm']} cm, p99 {p['champ_p99_cm']} cm) — non publié, à discuter")
        if s in art.get("segments", {}) and art["segments"][s].get("statut") != "reporté":
            err.append(f"{s} : arrêté en surfacique mais publié en volumique ({art['segments'][s].get('statut')})")
    seuil_t = REGLE["seuil_carte_cm"] + 1e-9
    for s, e in sorted(surf.items()):
        if e.get("pas_peau_cm") != REGLE_SURFACE["pas_peau_cm"].get(s) or e.get("pas_radial_cm") != REGLE_SURFACE["pas_radial_cm"]:
            err.append(f"{s} : pas {e.get('pas_peau_cm')} / {e.get('pas_radial_cm')} ≠ règle")
        if abs(e.get("seuil_cm", -1) - seuil_fixe()) > 1e-9 or abs(e.get("marge_cm", -1) - marge()) > 1e-9:
            err.append(f"{s} : seuil {e.get('seuil_cm')} / marge {e.get('marge_cm')} ≠ seuil fixe {seuil_fixe()} / {marge()}")
        conv = e.get("convergence") or []
        n = e.get("niveau_retenu")
        if len(conv) != 2 or n not in (2, 3):
            err.append(f"{s} : convergence ou niveau retenu absents")
            continue
        n_attendu = 2 if converge_surface(conv[0]) else 3
        dernier = conv[n - 2]
        lec = e.get("lecture") or {}
        if lec.get("silhouette") != REGLE_SURFACE["lecture_silhouette"] or not critere_lecture(lec):
            err.append(f"{s} : lecture de la silhouette non conforme ou critère de finesse non tenu (§ 2.8) : {lec}")
        pl = plancher_volume(e.get("surface_cm2", -1.0), e.get("pas_peau_cm", 0.0))
        if e.get("surface_cm2") is None or abs(e.get("plancher_volume_cm3", -1) - pl) > 1e-6:
            err.append(f"{s} : plancher de volume {e.get('plancher_volume_cm3')} ≠ surface × δ_s / 10 ({pl:.4f}) (§ 2.9)")
        for p in conv[:n_attendu - 1]:
            if not volume_converge(p, pl):
                err.append(f"{s} : publié alors que le volume bouge au pas {p['pas']} ({p['volume_ecart_relatif']:+.3%}, "
                           f"{p.get('volume_ecart_absolu_cm3')} cm³ > plancher {pl:.4f}) — la règle d'arrêt joue (§ 2.5)")
        statut = "convergé" if converge_surface(dernier) else STATUT_NON_CONVERGE
        if n != n_attendu or e.get("statut") != statut:
            err.append(f"{s} : statut « {e.get('statut')} » au niveau {n}, la règle donne « {statut} » au niveau {n_attendu}")
        if statut == STATUT_NON_CONVERGE and not prudence_admise_surface(dernier):
            err.append(f"{s} : non convergé et champ instable (p99 {dernier['champ_p99_cm']}) — aucun statut admis")
        peau = e.get("peau") or {}
        l_pub, l_der = peau.get("l_cm") or [], peau.get("l_dernier_cm") or []
        if len(l_pub) != e.get("echantillons") or len(l_der) != len(l_pub):
            err.append(f"{s} : peau incomplète ({len(l_pub)} / {e.get('echantillons')})")
            continue
        if any(v < 0 or v > REGLE_SURFACE["plafond_cm"] + 1e-9 for v in l_pub):
            err.append(f"{s} : ℓ publié hors de [0 ; plafond]")
        poches = e.get("poches") or []
        if statut == "convergé" and poches:
            err.append(f"{s} : convergé mais {len(poches)} poche(s)")
        if statut != "convergé":
            if dernier.get("echantillons_qui_bougent") != len(poches):
                err.append(f"{s} : {len(poches)} poche(s) ≠ {dernier.get('echantillons_qui_bougent')} échantillons qui bougent")
        for p in poches:
            i = p["echantillon"]
            if abs(p["l_dernier_cm"] - p["l_precedent_cm"]) <= seuil_t:
                err.append(f"{s} : poche {i} ne bouge pas ({p['l_precedent_cm']} -> {p['l_dernier_cm']})")
            if l_pub[i] != 0:
                err.append(f"{s} : poche {i} gardée (ℓ publié {l_pub[i]})")
            attendu = POCHE_CONTACT if p["l_dernier_cm"] == 0 else POCHE_PRUDENCE
            if p.get("statut") != attendu:
                err.append(f"{s} : poche {i} statut « {p.get('statut')} » ≠ « {attendu} »")
        ph = e.get("poses_hors_balayage") or {}
        entrees = ph.get("entrees") or []
        prud = ([PRUDENCE_POCHES] if poches else []) + ([PRUDENCE_TABLE] if any(x["noeuds"] for x in entrees) else [])
        if e.get("prudence_appliquee") != (" + ".join(prud) if prud else "aucune"):
            err.append(f"{s} : prudence « {e.get('prudence_appliquee')} » ≠ « {' + '.join(prud) or 'aucune'} »")
        dr = e["pas_radial_cm"]
        l_av = peau.get("l_avant_table_cm") or l_der
        for x in entrees:
            if x.get("statut") != POCHE_TABLE:
                err.append(f"{s} : {x['entree']} statut « {x.get('statut')} » ≠ « {POCHE_TABLE} »")
            for i, k in x["noeuds"]:
                if k * dr > l_av[i] + 1e-9 or k * dr <= l_pub[i] + 1e-9:
                    err.append(f"{s} : {x['entree']} nœud ({i}, {k}) : rang {k * dr:.2f} cm hors de ]ℓ publié "
                               f"{l_pub[i]} ; ℓ d'avant {l_av[i]}]")
                    break
        for r in e.get("classement_table") or []:
            if r.get("cas") == 0 and r.get("noeuds_retires") != 0:
                err.append(f"{s} : {r['entree']} cas 0 qui retire ({r.get('noeuds_retires')})")
        lignes.append(f"{s} : {e['echantillons']} échantillons (pas {e['pas_peau_cm']} cm), niveau {n}, "
                      f"ℓ max {dernier['l_variation_max_cm']} cm, p99 {dernier['champ_p99_cm']} cm — {e['statut']}, "
                      f"prudence {e['prudence_appliquee']}, {len(poches)} poche(s), "
                      f"{sum(len(x['noeuds']) for x in entrees)} nœud(s) retirés par la table")
    return lignes, err


def os_vers_site(os_: str) -> str | None:
    """FR2_os_humerus.L -> bras.L ; None si l'os n'est pas un site (doigts : site « doigts »)."""
    base, _, c = os_[len("FR2_os_"):].partition(".")
    m = {"humerus": "bras", "avant_bras": "avant_bras", "radius": "radius", "carpe": "carpe", "main": "main",
         "femur": "cuisse", "tibia": "tibia", "talus": "talus", "pied": "pied", "orteils": "orteils",
         "bassin": "bassin", "thorax": "thorax", "cervicales": "cou", "tete": "tete", "lombaire_1": "lombaire_1",
         "lombaire_2": "lombaire_2", "lombaire_3": "lombaire_3", "clavicule": "thorax"}
    nom = m.get(base)
    if nom is None and base.split("_")[0] in ("index", "majeur", "annulaire", "auriculaire", "pouce"):
        nom = "doigts"
    if nom is None:
        return None
    return f"{nom}.{c}" if c and nom not in SEGMENTS_AXIAUX + ZONES_AXIALES else nom


def entrees_recoupement(table: dict) -> list[tuple[str, str]]:
    """Les témoins de la table des dégagements (degagements.json) posés sur un segment calculé : [(clé, rôle)]."""
    out = []
    calc = set(segments_calcules())
    for mod, par_cote in sorted(table["table"].items()):
        for c, par_mv in sorted(par_cote.items()):
            for mv, par_paire in sorted(par_mv.items()):
                for paire, e in sorted(par_paire.items()):
                    temoins = e.get("temoins")
                    if not isinstance(temoins, list):
                        continue   # « à mesurer » (C1–C4, B5 : témoins non mesurés, dette de la PR B)
                    for t in temoins:
                        if os_vers_site(t["os"]) in calc and e.get("cm") is not None:
                            out.append((f"{mod}/{c}/{mv}/{paire}", t["role"]))
    return out


# ------------------------------------------------------------------------------------------------ vue générée
def stats_corps(carte: list) -> tuple[float, float]:
    """(médiane, max) des épaisseurs des cases du corps du segment (t de 0,2 à 0,8) qui rencontrent son ossature."""
    a, b = REGLE["corps_du_segment"]
    v = sorted(x for t, l in zip(REGLE["stations"], carte) if a - 1e-9 <= t <= b + 1e-9 for x in l if x is not None)
    if not v:
        return math.nan, math.nan
    n = len(v)
    return (v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2), v[-1]


def vue_texte(art: dict) -> str:
    L = ["# Carte des épaisseurs disponibles — VUE GÉNÉRÉE, NE PAS ÉDITER", "",
         f"Générée depuis `{ARTEFACT}` par `python -m fr3d.checks.enveloppes --vue` (FR3DV2-24, "
         "docs/FR3DV2-24-enveloppes.md). Épaisseur disponible au-dessus de l'ossature du segment, en cm, marge "
         "déduite ; « · » = rayon hors ossature du segment.", ""]
    L.append("| segment | statut | marge m (cm) | volume (cm³) | corps du segment : médiane / max (cm) | plus serrée, "
             "corps du segment (t 0,2–0,8) | plus serrée, toute la carte | provisoire (D13) |")
    L.append("|---|---|---:|---:|---:|---|---|---|")
    for s in segments_calcules():
        e = art["segments"][s]
        r = e["resume"]
        if e.get("statut") == "reporté":
            L.append(f"| {s} | reporté : {e.get('raison')} | — | — | — | — | — | — |")
            continue
        med, mx = stats_corps(e["carte"]["epaisseur_cm"])

        def f(x):
            return "—" if x is None else (f"**{x['cm']:.2f}** à t = {x['t']}, {x['direction']} ({x['cause']})")
        L.append(f"| {s} | {e.get('statut')} (niveau {e['convergence']['niveaux'][-1]['k']}) ; prudence : "
                 f"{e.get('prudence_appliquee', 'aucune')} | {e['marge_cm']:.3f} | "
                 f"{e['volume_cm3']:.0f} | {med:.2f} / {mx:.2f} | {f(r['corps'])} | "
                 f"{f(r['tout'])} | {', '.join(e['provisoire']) or 'non'} |")
    for s in segments_calcules():
        e = art["segments"][s]
        if e.get("statut") == "reporté":
            continue
        c = e["carte"]
        L += ["", f"## {s}", "", "axe : " + " -> ".join(str(v) for v in c["axe"]) + f" ; longueur {c['longueur_cm']} cm",
              "", "| t \\ secteur | " + " | ".join(c["noms_secteurs"]) + " |",
              "|---|" + "---:|" * len(c["noms_secteurs"])]
        for t, ligne in zip(REGLE["stations"], c["epaisseur_cm"]):
            L.append(f"| {t} | " + " | ".join("·" if v is None else f"{v:.2f}" for v in ligne) + " |")
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--vue", action="store_true", help="régénère la vue depuis l'artefact")
    a = p.parse_args(argv)
    racine = Path(__file__).resolve().parents[2]
    if a.vue:
        art = _lire(racine, ARTEFACT)
        (racine / VUE).write_text(vue_texte(art), encoding="utf-8")
        print(f"{VUE} écrite")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

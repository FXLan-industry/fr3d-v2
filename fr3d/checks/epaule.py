"""Contrôles de l'épaule B2 (FR3DV2-4, étape 3) — un par exigence, tous mesurés sur la géométrie.

1. rotule à trois degrés de liberté : trois rotations indépendantes (axes X, Y, Z) mesurées libres sur au
   moins `ROTATION_MIN_DEG` ; les trois translations bloquées au jeu près (emboîtement : la bille ne sort
   pas de la cuvette ajourée) ;
2. butées propres : chaque mouvement a une butée MESURÉE (pas « libre jusqu'à l'angle maximal »), à
   l'amplitude visée ou au-delà de moins de `TOLERANCE_BUTEE_DEG` ;
3. jeu bille / coque mesuré à 0, mi-course et butée de chaque mouvement : jamais nul, constant à la flèche
   de corde près ;
4. jeu tige / lumière mesuré le long de l'abduction et des rotations, jusqu'à 1° de la butée : jamais nul ;
5. aucun contact à fond de course (scène Blender, ossature entière) : à chaque butée, distance minimale
   membre / torse et membre / tête mesurée et strictement positive ; et la première collision du membre avec
   le corps (balayage au-delà de la butée) arrive APRÈS la butée.
"""
from __future__ import annotations

from fr3d.checks.amplitudes import separer
from fr3d.checks.coude import _jeu_mesure
from fr3d.checks.distances import distance_min
from fr3d.conventions import nom_piece
from fr3d.mesh.maillage import scale
from fr3d.mesh.primitives import fleche_corde

TOLERANCE_BUTEE_DEG = 5.0
ROTATION_MIN_DEG = 10.0
TRANSLATION_TEST_CM = 0.2
CONTACT = -1.0
ARTEFACT = "fr3d/articulations/mesures_b2_b4.json"
H = 160.0


def _piece(module, cote, nom):
    cible = nom_piece("sq", module.FICHE.slug, nom, cote)
    for p in module.pieces(cote):
        if p.nom == cible:
            return p
    raise KeyError(cible)


def _cuvettes(module, cote):
    return [p for p in module.pieces(cote) if "_cuvette_" in p.nom]


# --------------------------------------------------------------------------------- 1
def translations_libres(module, cote: str) -> dict:
    """Translation libre de l'humérus (cuvette, fût) dans les six directions, cm (None = libre au-delà du test)."""
    fixes, mobiles = separer(module, cote)
    F = [p.maillage for p in fixes]
    M = [p.maillage for p in mobiles]
    out = {}
    for nom, d in (("+X", (1.0, 0.0, 0.0)), ("−X", (-1.0, 0.0, 0.0)), ("+Y", (0.0, 1.0, 0.0)),
                   ("−Y", (0.0, -1.0, 0.0)), ("+Z", (0.0, 0.0, 1.0)), ("−Z", (0.0, 0.0, -1.0))):
        out[nom] = _jeu_mesure(F, M, lambda t, d=d: (lambda m: m.translate(scale(d, t))), TRANSLATION_TEST_CM, 0.001)
    return out


def controle_rotule(translations: dict, butees: dict) -> list[str]:
    """`butees` : {mouvement: butée mesurée ou None}."""
    out = []
    for nom, j in sorted(translations.items()):
        if j is None:
            out.append(f"translation {nom} libre au-delà de {TRANSLATION_TEST_CM} cm : la bille n'est pas retenue")
    axes = {"X": ("flexion", "extension"), "Y": ("abduction",), "Z": ("rotation_interne", "rotation_externe")}
    for axe, mvts in axes.items():
        amp = max((butees.get(m) or 0.0) for m in mvts)
        if amp < ROTATION_MIN_DEG:
            out.append(f"rotation autour de {axe} bloquée ({amp}°) : moins de trois degrés de liberté")
    return out


# --------------------------------------------------------------------------------- 2
MARGE_CORPS_DEG = 5.0   # une butée posée avant le corps n'en est pas plus loin que ça (sinon elle bride pour rien)


TOLERANCE_DECLARATION_DEG = 0.05   # butée déclarée / mesurée, limite déclarée / relue (comme controle_scene)
TOLERANCE_ECART_DEG = 1e-3         # écart déclaré / cible − butée déclarées : l'arithmétique tombe juste
NORME_DE_POPULATION = "norme de population"
MOTS_DE_LA_RAISON = (NORME_DE_POPULATION, "exigence fonctionnelle", "corps")


def ecart_justifie(m, limites_corps: dict | None) -> bool:
    """Le CORPS arrête le membre avant l'amplitude visée (information de conception, pas défaut), et la butée est
    juste avant ce contact. Nécessaire, plus suffisant : l'écart doit en outre être DÉCLARÉ (controle_ecarts_declares)."""
    lim = (limites_corps or {}).get(m.mouvement)
    return (lim is not None and lim < m.cible_deg and m.butee_deg is not None
            and lim - MARGE_CORPS_DEG <= m.butee_deg < lim)


def lire_reference(reference: str, artefacts: dict, cote: str):
    """« chemin/artefact.json#/a/{cote}/b » -> la valeur dans l'artefact chargé (`artefacts` : {chemin: dict}).
    Lève KeyError avec un message lisible si l'artefact ou le chemin n'existe pas."""
    if "#/" not in reference:
        raise KeyError(f"référence « {reference} » sans « #/ » : pas un chemin dans un artefact")
    fichier, chemin = reference.split("#/", 1)
    if fichier not in artefacts or artefacts[fichier] is None:
        raise KeyError(f"référence « {reference} » : artefact {fichier} absent")
    v = artefacts[fichier]
    for cle in chemin.format(cote=cote).split("/"):
        if not isinstance(v, dict) or cle not in v:
            raise KeyError(f"référence « {reference} » : « {cle} » introuvable dans {fichier} ({cote})")
        v = v[cle]
    return v


def artefacts_des_references(ecarts, racine) -> dict:
    """{chemin: artefact chargé, ou None s'il n'existe pas} pour chaque artefact cité par une référence."""
    import json
    from pathlib import Path
    out = {}
    for e in ecarts:
        fichier = (e.reference or "").split("#/", 1)[0]
        if fichier and fichier not in out:
            p = Path(racine) / fichier
            out[fichier] = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None
    return out


def controle_ecarts_declares(mesures, ecarts, artefacts: dict, cote: str) -> list[str]:
    """FR3DV2-4, arbitrage technique de Friday du 2026-12-08 sur B2 : une butée sous la cible n'est admise que si l'écart est
    ÉCRIT (fr3d.articulations.base.EcartDeclare) et que la déclaration tient contre les mesures.

    Refusé : un écart mesuré sans déclaration ; une déclaration incomplète (champ vide) ; une déclaration dont la
    cible n'est pas celle du mouvement, dont la butée n'est pas la butée mesurée, dont l'écart ne vaut pas cible −
    butée ; une cible déclarée « exigence fonctionnelle » (elle ne se négocie pas : reprendre la butée) ; une raison
    qui ne dit pas en clair norme de population / exigence fonctionnelle / corps ; une référence qui ne se lit pas
    dans l'artefact, ou qui n'y lit pas la limite déclarée ; un corps qui n'arrête pas le geste avant la cible, ou
    une butée qui n'est pas juste avant le corps (ecart_justifie) ; une déclaration pour une cible atteinte
    (périmée) ou pour un mouvement qui n'est pas mesuré."""
    out = []
    par_mvt = {m.mouvement: m for m in mesures}
    declares = {}
    for e in ecarts:
        if e.mouvement in declares:
            out.append(f"{e.mouvement} : écart déclaré deux fois")
        declares[e.mouvement] = e
    for m in mesures:
        if m.butee_deg is not None and m.butee_deg < m.cible_deg and m.mouvement not in declares:
            out.append(f"{m.mouvement} : butée mesurée {m.butee_deg}° < amplitude visée {m.cible_deg}°, écart NON DÉCLARÉ "
                       f"(cible, butée, écart, raison, référence de la mesure du corps : ECARTS_DECLARES)")
    for nom, e in sorted(declares.items()):
        m = par_mvt.get(nom)
        if m is None:
            out.append(f"{nom} : écart déclaré pour un mouvement qui n'est pas mesuré")
            continue
        vides = [k for k in ("cible_deg", "butee_deg", "ecart_deg", "nature_cible", "raison", "reference",
                             "limite_corps_deg", "decide_par", "nature_decision", "date") if getattr(e, k) in (None, "")]
        if vides:
            out.append(f"{nom} : déclaration d'écart incomplète ({', '.join(vides)} vide)")
            continue
        if m.butee_deg is None or m.butee_deg >= m.cible_deg:
            out.append(f"{nom} : écart déclaré mais la cible est atteinte (butée {m.butee_deg}°) : déclaration périmée")
            continue
        if abs(e.cible_deg - m.cible_deg) > 1e-9:
            out.append(f"{nom} : cible déclarée {e.cible_deg}° ≠ cible du mouvement {m.cible_deg}°")
        if abs(e.butee_deg - m.butee_deg) > TOLERANCE_DECLARATION_DEG:
            out.append(f"{nom} : butée déclarée {e.butee_deg}° ≠ butée mesurée {m.butee_deg}°")
        if abs(e.ecart_deg - (e.cible_deg - e.butee_deg)) > TOLERANCE_ECART_DEG:
            out.append(f"{nom} : écart déclaré {e.ecart_deg}° ≠ cible − butée = {round(e.cible_deg - e.butee_deg, 3)}°")
        if e.nature_cible != NORME_DE_POPULATION:
            out.append(f"{nom} : cible déclarée « {e.nature_cible} » : seul un écart à une {NORME_DE_POPULATION} se "
                       f"déclare, une exigence fonctionnelle se tient (reprendre la butée)")
        manque = [w for w in MOTS_DE_LA_RAISON if w not in e.raison.lower()]
        if manque:
            out.append(f"{nom} : raison qui ne dit pas en clair {', '.join(f'« {w} »' for w in manque)}")
        try:
            lu = lire_reference(e.reference, artefacts, cote)
        except KeyError as x:
            out.append(f"{nom} : {x.args[0]}")
            continue
        if not isinstance(lu, (int, float)) or isinstance(lu, bool):
            out.append(f"{nom} : référence « {e.reference} » ({cote}) : {lu!r} n'est pas une mesure")
            continue
        if abs(lu - e.limite_corps_deg) > TOLERANCE_DECLARATION_DEG:
            out.append(f"{nom} : limite du corps déclarée {e.limite_corps_deg}° ≠ {lu}° lu à « {e.reference} » ({cote})")
        if not ecart_justifie(m, {nom: lu}):
            out.append(f"{nom} : le corps ({lu}° lu à la référence) n'arrête pas le geste juste après la butée "
                       f"{m.butee_deg}° et avant la cible {m.cible_deg}° (marge {MARGE_CORPS_DEG}°)")
    return out


def controle_butees(mesures, ecarts=None, artefacts: dict | None = None, cote: str = "L") -> list[str]:
    """`mesures` : liste de fr3d.checks.amplitudes.Mesure ; `ecarts` : les `EcartDeclare` du module (None : aucun) ;
    `artefacts` : {chemin: artefact chargé} où se lisent leurs références. Une butée sous la visée n'est admise que
    déclarée, et sa déclaration contrôlée (controle_ecarts_declares)."""
    out = []
    for m in mesures:
        if m.butee_deg is None:
            out.append(f"{m.mouvement} : aucune butée jusqu'à {m.angle_max_deg:.0f}° (pas de butée propre)")
        elif m.butee_deg > m.cible_deg + TOLERANCE_BUTEE_DEG:
            out.append(f"{m.mouvement} : butée mesurée {m.butee_deg}° > visée + {TOLERANCE_BUTEE_DEG}°")
    return out + controle_ecarts_declares(mesures, ecarts or (), artefacts or {}, cote)


def mesures_du_module(module, butees_cote: dict):
    from fr3d.checks.amplitudes import Mesure
    return [Mesure(m.nom, m.cible_deg, butees_cote[m.nom], module.ANGLE_MAX_DEG) for m in module.MOUVEMENTS]


def controle_butees_epaule(module, butees_cote: dict, art: dict | None, cote: str) -> list[str]:
    """Le contrôle `B2_epaule 2.` tel que le build le lance : butées mesurées du module, ses écarts déclarés, lus
    contre l'artefact de scène."""
    return controle_butees(mesures_du_module(module, butees_cote), getattr(module, "ECARTS_DECLARES", ()),
                           {ARTEFACT: art}, cote)


# --------------------------------------------------------------------------------- 3 et 4
def jeux(module, cote: str, butees: dict, pas_lumiere_deg: float = 15.0, mouvements=None) -> dict:
    """Jeu bille / coque (0, mi-course, butée) et jeu tige / lumière (le long des mouvements qui font
    bouger la tige dans la coque, jusqu'à 1° de la butée). `mouvements` : sous-ensemble (tests)."""
    c = module.centre(cote)
    bille = _piece(module, cote, "rotule").maillage
    tige = _piece(module, cote, "tige").maillage
    coque = [p.maillage for p in _cuvettes(module, cote)]
    radial, lumiere = [], {}
    for mv in module.MOUVEMENTS:
        if mouvements is not None and mv.nom not in mouvements:
            continue
        b = butees[mv.nom]
        axe = mv.axe(cote)
        for t in sorted({0.0, round(b / 2, 3), b}):
            radial.append(min(distance_min(bille, q.tourne(axe, t, c))[0] for q in coque))
        if mv.nom in ("abduction", "rotation_interne", "rotation_externe"):
            angles = [round(i * pas_lumiere_deg, 3) for i in range(int((b - 1.0) // pas_lumiere_deg) + 1)] + [round(b - 1.0, 3)]
            ds = [min(distance_min(tige, q.tourne(axe, t, c), borne=1.0)[0] for q in coque) for t in sorted(set(angles))]
            lumiere[mv.nom] = {"min_cm": round(min(ds), 5), "angles_deg": sorted(set(angles))}
    return {"radial": {"min_cm": round(min(radial), 5), "max_cm": round(max(radial), 5)}, "lumiere": lumiere}


def tolerance_constance(module) -> float:
    p = module.PARAMS
    return 2 * (fleche_corde(p.rayon_rotule, p.segments) + fleche_corde(p.r_int, int(360 / p.pas_coque_deg))) + 1e-4


def seuil_lumiere(module) -> float:
    """Un jeu tige / lumière plus petit que deux flèches de corde de la tige n'est pas un jeu : c'est un contact
    déguisé par les facettes."""
    p = module.PARAMS
    return 2 * fleche_corde(p.rayon_tige, p.segments // 2)


def controle_jeux(j: dict, tolerance: float, seuil: float = 1e-4) -> list[str]:
    out = []
    r = j["radial"]
    if not r["min_cm"] > 1e-4:
        out.append(f"jeu bille / coque nul ({r['min_cm']} cm)")
    if r["max_cm"] - r["min_cm"] > tolerance:
        out.append(f"jeu bille / coque non constant : {r['min_cm']}..{r['max_cm']} cm (tolérance {tolerance:.4f})")
    for nom, v in sorted(j["lumiere"].items()):
        if not v["min_cm"] > seuil:
            out.append(f"{nom} : jeu tige / lumière nul ({v['min_cm']} cm <= {seuil:.4f} cm, deux flèches de corde)")
    return out


# --------------------------------------------------------------------------------- 5
def controle_scene(scene: dict, butees: dict) -> list[str]:
    """`scene` : section « epaule » de l'artefact ; `butees` : butées mesurées sur le module, par côté."""
    out = []
    for c in ("L", "R"):
        for mv, r in sorted(scene[c].items()):
            for cible in ("torse", "tete"):
                d = r["distances_cm"][cible]
                if d is None or d <= 0.0:
                    out.append(f"{c} {mv} : contact membre / {cible} à la butée ({d})")
            if abs(r["butee_deg"] - butees[c][mv]) > 0.05:
                out.append(f"{c} {mv} : la scène est posée à {r['butee_deg']}° au lieu de la butée mesurée {butees[c][mv]}°")
            col = r["premiere_collision_corps_deg"]
            if col is not None and col <= r["butee_deg"]:
                out.append(f"{c} {mv} : le membre touche le corps à {col}°, avant la butée {r['butee_deg']}°")
    return out


# --------------------------------------------------------------------------------- 5ter
# FR3DV2-4 étape 5, PR B (commit 1). La rotation interne d'épaule se mesurait, dans la scène de l'étape 3, contre la
# taille et l'abdomen de Dummy 13 : 0,0345 cm (avant-bras / abdomen) — contre des pièces qui ne sont plus dans
# l'ossature depuis l'étape 4 (A1 les remplace). Le chiffre ne disait rien du vrai dégagement. Le contrôle exige que
# la scène monte la chaîne actuelle (ces pièces retirées) et que la marge FR3DV2-6 tienne contre elle, paire nommée.
PIECES_HORS_CHAINE = ("D13_waist", "D13_abdomen", "D13_neck")


def marge_requise() -> float:
    from fr3d.checks.colonne import MARGE_EPAULE_TRONC_CM
    return MARGE_EPAULE_TRONC_CM


def controle_rotation_interne_chaine(art: dict) -> list[str]:
    """`art` : l'artefact de la scène de l'étape 3 (mesures_b2_b4.json)."""
    out = []
    retires = set(art.get("ossature", {}).get("retires", []))
    manque = [p for p in PIECES_HORS_CHAINE if p not in retires]
    if manque:
        out.append(f"la scène monte encore {', '.join(manque)} : ce n'est pas la chaîne actuelle (A1, A4)")
    marge = marge_requise()
    for c in ("L", "R"):
        r = art["epaule"][c]["rotation_interne"]
        d, paire = r["distances_cm"]["torse"], r["paires_les_plus_proches"].get("torse")
        if paire is None:
            out.append(f"{c} : paire la plus proche non nommée")
        elif any(p in paire for p in PIECES_HORS_CHAINE):
            out.append(f"{c} : paire {paire} — une pièce hors de la chaîne actuelle")
        if d is None or d < marge:
            out.append(f"{c} : rotation interne {r['butee_deg']}°, membre / tronc {d} cm < {marge} cm (FR3DV2-6)")
    return out


def variante(module, retirer=(), ajouter=(), **changements):
    """Le même module avec d'autres paramètres, des pièces en moins (`retirer` : noms courts) ou en plus
    (`ajouter` : [(nom court, os court, maillage côté gauche)]) — pour les tests « sans le correctif »."""
    import types
    from dataclasses import replace

    from fr3d.articulations.base import Piece
    from fr3d.conventions import nom_os
    p = replace(module.PARAMS, **changements)
    v = types.SimpleNamespace(**{k: getattr(module, k) for k in ("FICHE", "centre", "repere_gauche", "ANGLE_MAX_DEG",
                                                                 "PAS_AMPLITUDE_DEG", "PRECISION_AMPLITUDE_DEG")
                                 if hasattr(module, k)})
    v.PARAMS = p
    v.MOUVEMENTS = module.mouvements(p)

    def pieces(cote):
        out = [q for q in module.pieces(cote, p) if q.nom.split("_", 3)[3][:-2] not in retirer]
        for nom, os_, m in ajouter:
            out.append(Piece(nom_piece("sq", module.FICHE.slug, nom, cote), nom_os(os_, cote),
                             m if cote == "L" else m.miroir_x()))
        return sorted(out, key=lambda q: q.nom)
    v.pieces = pieces
    return v


def parametres_de(module) -> dict:
    from dataclasses import asdict
    return {k: (round(v, 6) if isinstance(v, float) else list(v) if isinstance(v, tuple) else v)
            for k, v in asdict(module.PARAMS).items()}


def parametres_scene() -> dict:
    """Ce que l'artefact de scène consigne pour savoir s'il est périmé : paramètres de B2, B3 et B4, jambes, et
    l'empreinte des paramètres de B5 (la scène monte B5 depuis FR3DV2-27 ; FR3DV2-31). Le bloc `jambes` reste celui de
    fr3d.checks.jambe.parametres_jambes, sans B5 : l'empreinte n'est écrite qu'une fois, à la racine."""
    from fr3d.articulations import b2_epaule, b3_coude, b4_poignet
    from fr3d.checks.empreinte_b5 import empreinte_b5
    from fr3d.checks.jambe import parametres_jambes as jambes   # jambes C1 / C2 / C3 dans la scène (étape 5, PR B)
    return {"B2": parametres_de(b2_epaule), "B3": parametres_de(b3_coude), "B4": parametres_de(b4_poignet),
            "jambes": jambes(), "B5": empreinte_b5()}


def cm_h(v: float | None) -> str:
    if v is None:
        return "à mesurer"
    if v <= CONTACT:
        return "contact"
    return f"{v:.2f} cm ({v / H:.4f} H)"

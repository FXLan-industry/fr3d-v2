"""FR3DV2-27 § 23 : l'ÉVENTAIL des métacarpiens 2-5 (une seule variable k) et MC1 au repos réorienté sur la mesure
osseuse (docs/FR3DV2-27-arche-palmaire-methode.md § 23 ; mesure : docs/FR3DV2-27-mesure-eventail-brown.md).

Éventail — HYP-ÉVENTAIL-1, « hypothèse calée sur Moore et Crisco 2007, moignons proximaux » (jeu de Brown, segments
proximaux imagés de 2-4 cm, pas les os entiers) :
- une seule variable k (°) : MC2 (index) = +k/2, MC3 (majeur) = 0, MC4 (annulaire) = −k/4, MC5 (auriculaire) = −k/2 ;
  + = radial = vers le pouce = v NÉGATIF dans B5 ; rotation autour de w (normale à la paume), dans le plan w = 0 ;
- PIVOT commun sur la colonne de MC3 (décision 1 de Pepper), en long à la BASE de MC3 (centre de CMC de Buchholz,
  `arche_flexion.centre_cmc("majeur")`, hypothèse prudente de la mesure § 6) ;
- k central 41,0° (écart MC2-MC5, estimateur A, écart entre sujets ± 3,7°) ; borne basse 34,4° (estimateur B) ;
- chaque rayon (barre `<d>_mc`, femelles de sa MCP, ses trois phalanges) est TOURNÉ RIGIDEMENT autour du pivot : c'est
  une orientation de REPOS, pas un degré de liberté (aucune butée, aucun seuil touché). La plaque de paume (une pièce,
  os `main`) ne bouge pas : le découpage de la paume est un autre chantier (`wip-fr3dv2-27-paume-trois-zones`).
- Composition : éventail ∘ arche ∘ B5 (+ pivot) — l'arche fléchit le rayon dans son repère de repos, puis l'éventail
  oriente le rayon entier (F ∘ A = (F A F⁻¹) ∘ F : l'arche autour de l'axe éventé).

MC1 au repos : 48° d'écartement (abduction radiale) et 39° d'élévation palmaire (moyennes 6 sujets, estimateur A, § 4.3
de la mesure), passage (x, y, palmaire) -> (u, −v, w) ; sensibilité ± 7° / ± 9° (écarts entre sujets). Les sujets
22985 et 28528 (pouce non tenu en neutre) sont EXCLUS par décision de Pepper — voir `MC1_SANS_EXCLUS` : leurs moyennes à
quatre sujets ne sont pas 48 / 39 (anomalie rapportée au § 23.0).

Installé dans CE processus seulement (comme `arche_flexion`, `pivot_mobile`) ; B5 n'est pas modifié.
"""
from __future__ import annotations

from dataclasses import replace

from fr3d.articulations import b5_main as B5
from fr3d.checks import arche_flexion as A
from fr3d.checks import pivot_mobile as PM
from fr3d.conventions import nom_os
from fr3d.mesh.maillage import dot, sub

STATUT = "hypothèse calée sur Moore et Crisco 2007, moignons proximaux (HYP-ÉVENTAIL-1)"
PROPORTIONS = {"index": 0.5, "majeur": 0.0, "annulaire": -0.25, "auriculaire": -0.5}   # × k, + = vers le pouce (−v)
K_CENTRAL_DEG = 41.0          # écart MC2-MC5, estimateur A (axe principal), moyenne 6 sujets
K_ECART_SUJETS_DEG = 3.7      # écart-type entre sujets (A)
K_BORNE_BASSE_DEG = 34.4      # estimateur B (diaphyse imagée) : borne basse de sensibilité
K_BORNE_HAUTE_DEG = K_CENTRAL_DEG + K_ECART_SUJETS_DEG   # 44,7°
K_BALAYAGE_DEG = (0.0, 5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 34.4, 35.0, 40.0, 41.0, 44.7, 45.0)

MC1_ACTUEL_DEG = (37.6, 23.8)          # B5 : neutre cutané mesuré (FR3DV2-26 § 10.8)
MC1_OSSEUX_DEG = (48.0, 39.0)          # décision 3 de Pepper : (écartement, élévation), mesure osseuse
MC1_SENSIBILITE_DEG = (7.0, 9.0)       # ± écart entre sujets (écartement, élévation)
MC1_SUJETS_EXCLUS = ("22985", "28528")  # pouce non tenu en neutre (asymétrie R/L 24-33° ; élévation 22°)
MC1_SANS_EXCLUS = {"sujets": ("13586", "14931", "33508", "39870"),
                   "ecartement_A": (44.8, 57.7, 50.3, 48.8), "elevation_A": (43.6, 37.4, 44.6, 42.1)}

# LE MODÈLE RETENU : k et MC1 au repos. Avant la mesure (ae07ddd) : le modèle actuel (0, 37,6 / 23,8). Retenu du § 23
# jusqu'à dd315a6, remplacé au § 24.2 (K_AVANT_DEG ci-dessous) — § 23.2 : k = 10° — le plus grand recouvrement de l'auriculaire (0,26 cm, LU À MCP 60°, le seul angle replié où il est
# > 0) avec la pince et l'opposition vers l'auriculaire exactes, aucun angle hors butées (balayage 0-15° au pas de 1°,
# `mesures_eventail.json`) ; à k = 11° l'auriculaire ne touche plus (0,052 cm). À MCP 90° (référence du § 22.4) le
# recouvrement est nul pour tout k de 0 à 45° : critère NON atteint, à trancher (§ 23.7). Hors de la plage mesurée
# (34,4-44,7°) : l'éventail autour de la base de MC3 écarte la tête de MC5 de 1,66 cm à 41°.
K_AVANT_DEG = 10.0            # le k retenu au § 23.2 (dd315a6), colonne « avant » de la planche du § 24.5
# § 24.2 (HYP-ÉVENTAIL-2, « hypothèse ») : k = 31° — la valeur qui concorde avec la photo de Tony ET le jeu : l'écart
# 2-5 des AXES DES DOIGTS sur la photo (panneau 1, `eventail_photo`) vaut 27,5° (ligne médiane) / 30,5° (pulpe -> base) ;
# 31° ± K_ECART_SUJETS_DEG (27,3 / 34,7°) couvre les deux estimateurs photo ET l'estimateur B du jeu (34,4°, diaphyse,
# la corde base -> tête que représente la barre droite `<d>_mc` de B5). L'estimateur A (41°, moignons proximaux de 2-4
# cm) est plus ouvert par géométrie : les bases des métacarpiens se serrent sur la carpe, leurs moignons convergent
# près de la ligne carpo-métacarpienne (≈ 1 largeur de paume sous les MCP), les doigts plus loin (1,3-1,65). Prix :
# l'opposition vers l'auriculaire n'est plus exacte au-delà de k 10° (balayage du § 23, rapporté au § 24.4).
K_PHOTO_DEG = (27.45, 30.51)  # estimateurs 1 et 2 de `eventail_photo` (relus par le test)
K_RETENU_DEG = 31.0
STATUT_K_RETENU = "hypothèse (HYP-ÉVENTAIL-2 : photo de Tony + estimateur B du jeu, § 24.2)"
MC1_RETENU_DEG = MC1_OSSEUX_DEG


def modele_retenu(p: B5.Parametres = B5.PARAMS) -> tuple:
    """(k retenu, paramètres avec MC1 retenu)."""
    return K_RETENU_DEG, parametres_mc1(*MC1_RETENU_DEG, p)


def parametres_mc1(ecartement: float, elevation: float, p: B5.Parametres = B5.PARAMS) -> B5.Parametres:
    """Les mêmes paramètres avec MC1 au repos à (`ecartement`, `elevation`) degrés depuis u (vers −v, vers +w)."""
    return replace(p, pouce_neutre_radial_deg=float(ecartement), pouce_neutre_palmaire_deg=float(elevation))


def pivot(p: B5.Parametres = B5.PARAMS) -> tuple:
    """Pivot de l'éventail (repère squelette) : base de MC3 (u_mcp − L_mc, v du majeur, w = 0)."""
    return A.centre_cmc("majeur", p)


def angle_rayon(doigt: str, k: float) -> float:
    return PROPORTIONS[doigt] * float(k)


def rigide_rayon(doigt: str, k: float, p: B5.Parametres = B5.PARAMS, cote: str = "L") -> B5.Rigide:
    """Rotation du rayon `doigt` autour de +w par le pivot : un angle > 0 amène u vers −v (vers le pouce) — même
    convention que `B5.axe_ecartement` d'un doigt radial (axe +w)."""
    R = B5.rot(pivot(p), B5.repere()["w"], angle_rayon(doigt, k))
    return R.miroir() if cote == "R" else R


_K: list = [0.0]
_SOUS: list = [None]


def _transformations(pose=None, p: B5.Parametres = B5.PARAMS, cote: str = "L") -> dict:
    out = _SOUS[0](pose, p, cote)
    if _K[0]:
        for d in B5.DOIGTS:
            if PROPORTIONS[d]:
                F = rigide_rayon(d, _K[0], p, cote)
                for o in B5.os_du_rayon(d):   # FR3DV2-27 § 28.2 : l'os de MC5 compris
                    out[o] = F.apres(out[o])
    return out


def installer(k: float, amplitude_pivot: float = 0.0, arche: dict | None = None):
    """Dans CE processus : pivot (`pivot_mobile.installer`), arche, puis l'éventail k par-dessus. MC1 passe par les
    paramètres (`parametres_mc1`), pas par l'installation."""
    PM.installer(amplitude_pivot, arche)
    _SOUS[0] = B5.transformations
    _K[0] = float(k)
    B5.transformations = _transformations


def desinstaller():
    _K[0] = 0.0
    _SOUS[0] = None
    PM.desinstaller()


def axes_metacarpiens(p: B5.Parametres = B5.PARAMS) -> dict:
    """Direction (u, v) unitaire de l'axe de chaque métacarpien, LUE sur la géométrie installée : la droite de la base
    de la barre `<d>_mc` (début de barre) au centre de la MCP, emportée par la transformation de p1 au repos (la barre
    suit son rayon : p1 au repos = transformation du rayon). Angle signé (°) par rapport à MC3, + = vers −v."""
    import math
    T = B5.transformations(None, p, "L")
    fin = min(B5.u_mcp(d, p) for d in B5.DOIGTS)
    out = {}
    for d in B5.DOIGTS:
        a = PM.uvw(T[f"{d}_p1"].point(B5.local((fin - 0.3, B5.v_doigt(d, p), 0.0))))
        b = PM.uvw(T[f"{d}_p1"].point(B5.centres_doigt(d, p)["mcp"]))
        n = math.hypot(b[0] - a[0], b[1] - a[1])
        out[d] = ((b[0] - a[0]) / n, (b[1] - a[1]) / n)
    m = out["majeur"]
    return {d: {"direction_uv": [round(x, 6) for x in e],
                "angle_vs_mc3_deg": round(math.degrees(math.atan2(-(m[0] * e[1] - m[1] * e[0]), m[0] * e[0] + m[1] * e[1])), 4)}
            for d, e in out.items()}


def deplacement_mcp(k: float, p: B5.Parametres = B5.PARAMS) -> dict:
    """Déplacement (u, v) en cm du centre de chaque MCP par l'éventail k (rotation autour du pivot)."""
    out = {}
    for d in B5.DOIGTS:
        c = B5.centres_doigt(d, p)["mcp"]
        q = rigide_rayon(d, k, p).point(c)
        r = B5.repere()
        out[d] = [round(dot(sub(q, c), r[x]), 4) for x in ("u", "v")]
    return out


# ------------------------------------------------------------------------------------- pièces posées, interpénétrations
def pieces_posees(pose: dict | None, arche: dict | None, p: B5.Parametres = B5.PARAMS, cote: str = "L") -> list:
    """`pivot_mobile.pieces_posees` (arche et pivot tels qu'installés), puis l'éventail sur les pièces de l'os `main`
    (ou de l'os virtuel d'arche) de chaque rayon tourné : barre et femelles de la MCP, rangées sur `<d>_mc_arche`
    (le nom des os virtuels de l'arche, pour l'index aussi). La plaque de paume ne bouge pas. RÉINSTALLE l'éventail
    après (`arche_flexion.pieces_posees` désinstalle l'arche et remet B5.transformations à l'arche vide)."""
    k, amp = _K[0], PM._AMPLITUDE[0]
    try:
        posees = PM.pieces_posees(pose, arche, p, cote)
    finally:
        installer(k, amp, arche)
    if not k:
        return posees
    # `arche_flexion.pieces_posees` pose les phalanges avec SA transformation (pivot + arche, sans l'éventail) : le
    # rayon entier (phalanges + pièces de l'os `main` du rayon) reçoit ici la rotation de l'éventail, F ∘ A ∘ B5
    out = []
    for nom, o, m in posees:
        brut = nom.split("_sq_main_")[1][:-2] if "_sq_main_" in nom else nom
        d = next((d for d in B5.DOIGTS if PROPORTIONS[d] and A.du_rayon(brut, d)
                  and o in (nom_os("main", cote), nom_os(f"{d}_mc_arche", cote))), None)
        if d is not None:
            out.append((nom, nom_os(f"{d}_mc_arche", cote), rigide_rayon(d, k, p, cote).maillage(m)))
            continue
        d = next((d for d in B5.DOIGTS if PROPORTIONS[d]
                  and o in tuple(nom_os(x, cote) for x in B5.os_du_rayon(d))), None)
        out.append((nom, o, m) if d is None else (nom, o, rigide_rayon(d, k, p, cote).maillage(m)))
    return out


def exclusions(cote: str = "L") -> set:
    """Celles de `pivot_mobile.exclusions`, plus (os virtuel du rayon, p1) pour l'index : ils partagent l'axe de la MCP."""
    return _PM_EXCLUSIONS(cote) | {tuple(sorted((nom_os("index_mc_arche", cote), nom_os("index_p1", cote))))}


_PM_EXCLUSIONS = PM.exclusions


def interpenetrations(posees: list, cote: str = "L") -> tuple[list[dict], int]:
    """`pivot_mobile.interpenetrations` avec les exclusions de l'éventail (même balayage, même profondeur en cm)."""
    PM.exclusions = exclusions
    try:
        return PM.interpenetrations(posees, cote)
    finally:
        PM.exclusions = _PM_EXCLUSIONS

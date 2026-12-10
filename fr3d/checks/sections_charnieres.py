"""FR3DV2-30 — sections des charnières des doigts (docs/FR3DV2-30-sections-charnieres.md, §§ 1 et 2).

Python pur (numpy) : la charnière LUE SUR LES PIÈCES MONTÉES de B5 (repère, tranche, rayon de section h(ξ, θ)), la
géométrie plane commune à la charnière et à la peau (section exacte d'un ensemble de triangles par un plan, rayons
dans le plan), et l'assemblage du tableau (excès = rayon + marge − peau). La peau est lue dans Blender
(`fr3d/blender/sections_charnieres.py`), qui appelle ce module. Rien n'est modifié dans B5.
"""
from __future__ import annotations

import math

import numpy as np

from fr3d.articulations import b5_main as B5

# --- méthode (§§ 1 à 3), fixée avant les chiffres
PAS_PLAN_CM = 0.05               # § 1.3 : plans de la tranche
N_DIRECTIONS = 72                # § 1.5 : pas de 5°
RAYON_MAX_PEAU_CM = 1.5          # § 1.5 / § 1.6 : au-delà, la direction n'a pas de peau locale
RAYON_MAX_CHARNIERE_CM = 2.0     # au-delà, rien de la charnière (elle tient dans un disque de 0,84 cm)
DEMI_FENETRE_AXE_CM = 0.75       # § 1.5 : centroïdes de la branche à ± 0,75 cm pour l'axe local de la peau
DECALAGE_STATION_CM = 0.3        # § 1.4 : sensibilité de la station
BRUIT_PEAU_CM = 0.04             # § 1.3 : bruit de station à station de la peau (FR3DV2-29 § 2.2)
ASYMETRIE_MIROIR_D13_CM = 0.0579  # § 2 : FR3DV2-29 § 14.3
# § 4 (passe 1, historique) : la marge fixée avant les chiffres de la passe 1 et ses alternatives (§ 3.3). Gardées pour
# que l'artefact de la passe 1 se relise à l'identique. La marge des §§ 6 à 8 est `marge_depuis_maillage` (§ 9).
MARGE_PASSE1_CM = 0.21
MARGES_PASSE1_CM = (0.0, 0.10, 0.21, 0.31, 0.35)
# § 10 (point 5, Pepper) : AUCUN seuil d'orientation lu sur une section de peau pour le pouce. Une section presque ronde
# (anisotropie 1,04 à 1,08) ne contient pas d'orientation : son axe principal est le bruit du maillage. La référence est
# l'axe de charnière de B5, contrôlé par la pince (86,83 / 84,64 / 82,56°). Le seuil de 30° de la révision 1 est RETIRÉ
# et NE DOIT PAS ÊTRE RÉINTRODUIT (doc § 10 ; verrou : test_seuil_orientation_pouce_retire). L'angle reste publié pour
# information. Les doigts longs n'ont jamais eu ce seuil (orientation = la radio-cubitale, § 1.5).
SEUIL_ORIENTATION_SECTION_DEG = {"pouce": None}
PAS_ORIENTATION_DEG = 5.0        # § 1.5 : balayage des orientations de la charnière autour de son axe
# § 13 (FR3DV2-30, point 1) : l'axe du métacarpien sous la paume = l'axe de P1 (B5 au repos : même droite), LU SUR LA
# PEAU DE P1 par des sections planes (centroïdes d'aire des plans complets, droite des moindres carrés, itérée), et non
# plus sur les centroïdes des bandes géodésiques des 0,75 premiers cm de la branche (biaisés par la commissure).
PAS_SECTIONS_P1_CM = 0.10        # stations de P1 sur la peau, de l'IPP à la base de la branche
ITERATIONS_AXE_P1 = 4            # plan normal à l'axe courant -> centroïdes -> nouvel axe (convergence publiée)
# P1 est lisible si ses plans complets couvrent au moins la fenêtre de l'ancienne lecture (0,75 cm) ; sinon, dit
ETENDUE_MIN_P1_CM = DEMI_FENETRE_AXE_CM
DEGAGEMENT_IPP_P1_CM = 0.5       # variante publiée : plans à plus de 0,5 cm de l'IPP (la peau y plie)
TYPES_CHARNIERE = ("axe", "joue_c", "joue_r", "pont", "tenon", "bec_flexion", "bec_extension")
CHARNIERES = tuple((d, j) for d in B5.DOIGTS for j in B5.JOINTS) + (("pouce", "mcp"), ("pouce", "ip"))


def marge_depuis_maillage(longueurs_aretes) -> float:
    """§ 9 (point 1, Pepper) — LA règle de la marge, écrite ici seulement : un élément de la peau de la main = la
    médiane des longueurs d'arêtes de la main de peau (§ 6.1), arrondie au centième (la résolution des rayons, § 8.4).
    Elle vient du MAILLAGE, pas de l'anatomie : si le maillage change, la marge suit. Appliquée par le script (qui a le
    maillage, clé `revision2.marge` de l'artefact), relue par le contrôle (`test_marge_du_maillage`) et par la doc (§ 9)."""
    a = np.asarray(longueurs_aretes, float)
    if a.size == 0:
        raise ValueError("aucune arête : pas de marge")
    return round(float(np.median(a)), 2)


CHARNIERES_REDUITES = ("index_ipp", "majeur_ipp", "annulaire_ipp", "auriculaire_ipp", "pouce_ip")   # § 14 (point 2)
# § 14.8 : la réduction dans les axes est une VOIE ABANDONNÉE (décision de Pepper) ; son code est retiré de B5, ses
# chiffres (clé `reduction_axes` de l'artefact, calculée à 3c04730) sont gardés, figés, avec ce statut. La règle
# ci-dessous reste pour relire ces chiffres (test_reduction_figee_relue).
VOIE_ABANDONNEE_14 = {
    "statut": "voie abandonnée (docs/FR3DV2-30-sections-charnieres.md § 14.8) : chiffres de 3c04730 FIGÉS, "
              "non recalculés — le code de la réduction est retiré de B5",
    "pourquoi": ["le coin de joue reste (0,085 à 0,132 cm après réduction, en diagonale) : la réduction ne le règle pas",
                 "le bec bute sur le pont à distance_pont · cos(angle_bec) = 0,5025 cm : au-delà de 0,1275 cm de "
                 "réduction sur e_w la butée disparaîtrait (IPP de l'auriculaire : 0,19 demandés)",
                 "sur e_w, les becs inclinés ne rendent que v · sin φ (IP du pouce : 0,031 retirés sur 0,05)"],
    "remplacee_par": "§ 15 : mise à l'échelle homothétique de la charnière (Parametres.echelles_charnieres)"}


# § 15 (Pepper) : MISE À L'ÉCHELLE HOMOTHÉTIQUE des charnières qui ne tiennent pas, par famille (un commit par famille).
# `lies` : charnières qui reçoivent le facteur d'une autre (auriculaire MCP : provisoire, celui de l'annulaire, § 15.3).
FAMILLES_ECHELLE = {
    "ipp": {"charnieres": ("index_ipp", "majeur_ipp", "annulaire_ipp", "auriculaire_ipp", "pouce_ip")},
    "ipd": {"charnieres": ("index_ipd", "majeur_ipd", "annulaire_ipd", "auriculaire_ipd")},
    "mcp": {"charnieres": ("annulaire_mcp",), "lies": {"annulaire_mcp": ("auriculaire_mcp",)}},
}
PAS_DICHOTOMIE_ECHELLE = 0.001


def echelle_retenue(s_dichotomie: float) -> float:
    """§ 15 — LA règle d'arrondi du facteur d'échelle, écrite ici seulement : le s de la dichotomie (au 0,001), ARRONDI
    AU 0,01 INFÉRIEUR (on garde au moins la marge), la même valeur des deux côtés."""
    if not 0.0 < s_dichotomie <= 1.0:
        raise ValueError(f"échelle {s_dichotomie} hors de ]0 ; 1]")
    return math.floor(round(s_dichotomie * 100.0, 6)) / 100.0


def reduction_depuis_limite_ronde(limites_cm) -> float:
    """§ 14 (point 2, Pepper ; VOIE ABANDONNÉE, § 14.8) — la règle de la réduction dans les axes : la valeur retirée sur `k`
    et sur `e_w` d'une charnière = sa « limite ronde » (§ 8.2 / § 8.5 : l'excès qui resterait si la section était ronde,
    c'est-à-dire ce qui dépasse DANS LES AXES), MAXIMUM DES DEUX CÔTÉS, ARRONDI AU 0,01 cm SUPÉRIEUR (gauche et droite
    restent identiques ; on retire au moins ce qui dépasse). Une limite ≤ 0 ne demande rien : 0. Appliquée par le
    script (clé `reduction_axes.selection` de l'artefact), portée par `b5_main.Parametres.reductions_axes`, relue par
    `test_reductions_retenues`."""
    a = np.asarray(limites_cm, float)
    if a.size == 0 or np.isnan(a).any():
        raise ValueError("limite ronde absente : pas de réduction")
    x = float(a.max())
    if x <= 0.0:
        return 0.0
    return math.ceil(round(x * 100.0, 6)) / 100.0


# § 16 (Pepper) : la CHARNIÈRE COMPACTE (`b5_main.CharniereCompacte`) pour la famille distale — les quatre IPD et
# l'IPP de l'auriculaire, que l'échelle ne sauve pas (§ 15.2, § 15.3). Un seul dessin pour les cinq, le même à gauche et
# à droite. Ses pièces sont au plancher (`b5_main.PLANCHER_EPAISSEUR_CM`) ; ce qui reste à choisir, ce sont les JEUX et
# l'ANGLE DU PONT, par la règle `compacte_retenue`, écrite ici seulement, avant les mesures.
FAMILLE_COMPACTE = ("index_ipd", "majeur_ipd", "annulaire_ipd", "auriculaire_ipd", "auriculaire_ipp")
# les jeux essayés, DANS CET ORDRE : d'abord ceux de B5 (jeu radial 0,03 ; jeu axial 0,05 ; la phalange distale tenue
# au jeu radial du disque des joues), puis, seulement si aucun angle ne fait tenir la famille avec eux, un jeu unique de
# 0,03 cm partout — le plus petit jeu DESSINÉ de B5 (son jeu radial). Rien en dessous : si aucun ne tient, on s'arrête.
JEUX_COMPACTE = (("jeux de B5", {"jeu_radial": 0.03, "jeu_axial": 0.05, "jeu_phalange": 0.03}),
                 ("jeu unique 0,03", {"jeu_radial": 0.03, "jeu_axial": 0.03, "jeu_phalange": 0.03}))
ANGLES_PONT_DEG = tuple(float(x) for x in range(0, 50, 5))   # 0 à 45° au pas de 5°, de −a vers le dos


def compacte_retenue(essais: list[dict]) -> dict | None:
    """§ 16 — LA règle du choix des jeux et de l'angle du pont, écrite ici seulement. `essais` : une entrée par
    (jeux, angle) mesurée, {"jeux": libellé de JEUX_COMPACTE, "angle_pont_deg": β, "exces": {charnière: {"G": E,
    "D": E}}}. Le premier jeu de JEUX_COMPACTE pour lequel au moins un angle fait tenir TOUTE la famille (E ≤ 0 des deux
    côtés, les cinq charnières) ; parmi ces angles, celui dont la plus petite marge (−max E) est la plus grande (à
    égalité, le plus petit angle). None si aucun jeu ne tient : on s'arrête et on présente les chiffres."""
    for lib, _ in JEUX_COMPACTE:
        ok = []
        for x in essais:
            if x["jeux"] != lib:
                continue
            E = max(v for ch in x["exces"].values() for v in ch.values())
            if E <= 0.0:
                ok.append((-E, -x["angle_pont_deg"], x))
        if ok:
            marge, _, x = max(ok, key=lambda t: (t[0], t[1]))
            return {"jeux": lib, "angle_pont_deg": x["angle_pont_deg"], "marge_min_cm": marge}
    return None


def thetas() -> np.ndarray:
    return np.radians(np.arange(N_DIRECTIONS) * 360.0 / N_DIRECTIONS)


def nom_charniere(doigt: str, joint: str) -> str:
    return f"{doigt}_{joint}"


# ------------------------------------------------------------------------------------------------ géométrie plane
def triangles(maillages) -> np.ndarray:
    """(n, 3, 3) : triangles en éventail de maillages (faces convexes planes)."""
    out = []
    for m in maillages:
        out += m.triangles()
    return np.array(out, float).reshape(-1, 3, 3)


def segments_section(T: np.ndarray, O: np.ndarray, n: np.ndarray, indices: bool = False):
    """Section exacte des triangles T (n, 3, 3) par le plan (O, n) : segments (m, 2, 3). Un triangle qui traverse le
    plan donne le segment entre les deux points où le plan coupe ses arêtes (interpolation linéaire, exacte).
    indices=True : rend aussi, pour chaque segment, l'indice de son triangle dans T (§ 6.2)."""
    d = (T - O) @ n                                    # (n, 3)
    signe = np.sign(d)
    signe[signe == 0] = 1.0                            # un sommet sur le plan compte du côté positif (pas de doublon)
    croise = ~(np.all(signe > 0, axis=1) | np.all(signe < 0, axis=1))
    idx_croise = np.nonzero(croise)[0]
    T, d, signe = T[croise], d[croise], signe[croise]
    segs = []
    for (i, j) in ((0, 1), (1, 2), (2, 0)):
        m = signe[:, i] != signe[:, j]
        t = np.where(m, d[:, i] / np.where(m, d[:, i] - d[:, j], 1.0), np.nan)
        segs.append(T[:, i] + t[:, None] * (T[:, j] - T[:, i]))
    P = np.stack(segs, axis=1)                         # (m, 3, 3), une arête non coupée = nan
    ok = ~np.isnan(P[:, :, 0])
    out, idx = [], []
    for k in range(len(P)):
        q = P[k][ok[k]]
        if len(q) >= 2:
            out.append(q[:2])
            idx.append(idx_croise[k])
    S = np.array(out, float).reshape(-1, 2, 3)
    return (S, np.array(idx, int)) if indices else S


def rayons_plan(S: np.ndarray, c: np.ndarray, e1: np.ndarray, e2: np.ndarray, th: np.ndarray, rmax: float,
                premier: bool) -> np.ndarray:
    """Distance de c, le long de cos θ e1 + sin θ e2, aux segments S (m, 2, 3) du plan : la PREMIÈRE intersection
    (peau) ou la PLUS LOINTAINE (bord extérieur de la charnière), à moins de rmax ; nan si aucune."""
    if len(S) == 0:
        return np.full(len(th), np.nan)
    A = np.c_[(S[:, 0] - c) @ e1, (S[:, 0] - c) @ e2]
    B = np.c_[(S[:, 1] - c) @ e1, (S[:, 1] - c) @ e2]
    D = B - A
    out = np.full(len(th), np.nan)
    for i, t in enumerate(th):
        u = np.array([math.cos(t), math.sin(t)])
        # r u = A + s D  ->  [u, -D] [r, s]^T = A
        det = u[0] * (-D[:, 1]) - u[1] * (-D[:, 0])
        ok = np.abs(det) > 1e-14
        r = np.where(ok, (A[:, 0] * (-D[:, 1]) - A[:, 1] * (-D[:, 0])) / np.where(ok, det, 1.0), np.nan)
        s = np.where(ok, (u[0] * A[:, 1] - u[1] * A[:, 0]) / np.where(ok, det, 1.0), np.nan)
        m = ok & (s >= -1e-12) & (s <= 1 + 1e-12) & (r > 1e-9) & (r <= rmax)
        if m.any():
            out[i] = r[m].min() if premier else r[m].max()
    return out


def centroide_polygone(S: np.ndarray, O: np.ndarray, e1: np.ndarray, e2: np.ndarray) -> np.ndarray:
    """§ 1.5 : centroïde d'aire du polygone des extrémités des segments rangées par angle autour de O (3D)."""
    P = S.reshape(-1, 3)
    q = np.c_[(P - O) @ e1, (P - O) @ e2]
    q = q[np.argsort(np.arctan2(q[:, 1], q[:, 0]))]
    s = np.roll(q, -1, axis=0)
    cr = q[:, 0] * s[:, 1] - s[:, 0] * q[:, 1]
    A = cr.sum() / 2.0
    cx = ((q[:, 0] + s[:, 0]) * cr).sum() / (6.0 * A)
    cy = ((q[:, 1] + s[:, 1]) * cr).sum() / (6.0 * A)
    return O + cx * e1 + cy * e2


# ------------------------------------------------------------------------------------------------ la charnière (§ 1.2)
def _gauche(P: np.ndarray, cote: str) -> np.ndarray:
    """Côté droit ramené au côté gauche par le miroir X (B5 droit est le miroir de B5 gauche)."""
    return P * np.array([-1.0, 1.0, 1.0]) if cote == "R" else P


def pieces_montees(cote: str, p=B5.PARAMS) -> dict:
    """{nom court : sommets (repère squelette) et triangles}, pièces de `B5.pieces(côté)` portées par
    `B5.transformations_repos(côté)`, ramenées au côté gauche."""
    T = B5.transformations_repos(p, cote)
    out = {}
    for pc in B5.pieces(cote, p):
        court = pc.nom.split("_sq_main_")[1].rsplit(".", 1)[0]
        m = T[B5.os_de_piece(pc)].maillage(pc.maillage)
        tri = triangles([m])
        out[court] = {"sommets": _gauche(np.array(m.sommets, float), cote),
                      "triangles": _gauche(tri.reshape(-1, 3), cote).reshape(-1, 3, 3)}
    return out


def charniere(pm: dict, doigt: str, joint: str) -> dict:
    """§ 1.2 et § 1.4 : repère, tranche et σ_J d'une charnière, lus sur les pièces montées `pm`."""
    pre = nom_charniere(doigt, joint)
    noms = [f"{pre}_{t}" for t in TYPES_CHARNIERE]
    manquantes = [n for n in noms if n not in pm]
    if manquantes:
        raise ValueError(f"{pre} : pièces absentes {manquantes}")
    ax = pm[f"{pre}_axe"]["sommets"]
    J = ax.mean(0)
    _, _, vt = np.linalg.svd(ax - J)
    k = vt[0] / np.linalg.norm(vt[0])
    # signe de k : celui de l'axe de flexion de B5 (v ; pouce : k du pouce porté par le repos), pour que e_w = k × a
    # soit le côté de la flexion sur toutes les charnières (le vecteur propre n'a pas de signe)
    if doigt == "pouce":
        k_b5 = np.array(B5.transformations_repos(B5.PARAMS, "L")["pouce_mc"].vecteur(B5.repere_pouce()["k"]))
    else:
        k_b5 = np.array(B5.repere()["v"])
    if k @ k_b5 < 0:
        k = -k
    # direction du doigt : du centre de l'axe vers le bout du doigt, rendue orthogonale à k
    bout = pm["pouce_bout" if doigt == "pouce" else f"{doigt}_bout"]["sommets"]
    cb = bout.mean(0)
    rb = float(np.linalg.norm(bout - cb, axis=1).max())
    a = cb - J
    a = a - (a @ k) * k
    a /= np.linalg.norm(a)
    if (cb - J) @ k > 1e-6 * np.linalg.norm(cb - J):
        raise ValueError(f"{pre} : le bout n'est pas dans le plan normal à l'axe")
    e_w = np.cross(k, a)
    T = np.concatenate([pm[n]["triangles"] for n in noms])
    xi = (T.reshape(-1, 3) - J) @ a
    sigma_J = float((cb - J) @ a + rb)
    return {"nom": pre, "doigt": doigt, "joint": joint, "J": J, "k": k, "a": a, "e_w": e_w, "triangles": T,
            "xi_min": float(xi.min()), "xi_max": float(xi.max()), "sigma_J": sigma_J,
            "rayon_bout": rb, "centre_bout": cb}


def plans(ch: dict) -> np.ndarray:
    """§ 1.3 : plans de la tranche [ξ_min ; ξ_max] au pas de 0,05 cm, bords inclus."""
    n = int(math.ceil((ch["xi_max"] - ch["xi_min"]) / PAS_PLAN_CM - 1e-9))
    return np.linspace(ch["xi_min"], ch["xi_max"], n + 1)


def rayons_charniere(ch: dict, xi: np.ndarray, th: np.ndarray | None = None) -> np.ndarray:
    """h(ξ, θ) (len(xi), N_DIRECTIONS) : bord extérieur de la charnière, depuis l'axe du doigt (J + ξ a), dans la
    direction cos θ k + sin θ e_w. Le plan qui touche exactement un bord est pris 1e-9 cm à l'intérieur."""
    th = thetas() if th is None else th
    out = np.empty((len(xi), len(th)))
    for i, x in enumerate(xi):
        x = min(max(x, ch["xi_min"] + 1e-9), ch["xi_max"] - 1e-9)
        O = ch["J"] + x * ch["a"]
        S = segments_section(ch["triangles"], O, ch["a"])
        out[i] = rayons_plan(S, O, ch["k"], ch["e_w"], th, RAYON_MAX_CHARNIERE_CM, premier=False)
    return out


def toutes(cote: str, p=B5.PARAMS) -> list[dict]:
    pm = pieces_montees(cote, p)
    return [charniere(pm, d, j) for d, j in CHARNIERES]


def controle_tranches(chs: list[dict]) -> list[str]:
    """§ 1.3 : deux tranches d'un même doigt ne se chevauchent pas (le long du doigt, depuis le bout)."""
    err = []
    for d in B5.DOIGTS + ("pouce",):
        c = sorted([x for x in chs if x["doigt"] == d], key=lambda x: x["sigma_J"])
        for c1, c2 in zip(c, c[1:]):
            # c1 distale : sa tranche va de σ_J1 − ξ_max1 à σ_J1 − ξ_min1 ; c2 proximale de σ_J2 − ξ_max2 à ...
            if c1["sigma_J"] - c1["xi_min"] > c2["sigma_J"] - c2["xi_max"]:
                err.append(f"tranches de {c1['nom']} et {c2['nom']} chevauchantes")
    return err


# ------------------------------------------------------------------------------------------------ § 2 : assemblage
def tourner(h: np.ndarray, psi_deg: float) -> np.ndarray:
    """h dans le repère de la peau quand la charnière est tournée de ψ autour de son axe (pas de 5°)."""
    k = int(round(psi_deg / (360.0 / N_DIRECTIONS)))
    return np.roll(h, k, axis=1)


def exces(h: np.ndarray, s: np.ndarray, m: float) -> dict:
    """§ 2 : E = max (h + m − s) sur les plans et directions ; rayon et peau au point critique ; E = rayon + m − peau."""
    if np.isnan(s).any():
        raise ValueError("peau absente dans une direction : la charnière n'est pas mesurable (§ 1.6)")
    if np.isnan(h).all():
        raise ValueError("aucune pièce de la charnière dans la tranche")
    # h = nan : rien de la charnière dans cette direction à ce plan (bout d'une joue, bord de la tranche) : rien à
    # loger, la case ne compte pas
    e = np.where(np.isnan(h), -np.inf, h + m - s)
    i, t = np.unravel_index(int(np.argmax(e)), e.shape)
    E = float(e[i, t])
    return {"exces_cm": E, "rayon_cm": float(h[i, t]), "peau_cm": float(s[i, t]), "marge_cm": m, "plan": int(i),
            "direction": int(t), "theta_deg": float(t * 360.0 / N_DIRECTIONS),
            "part_en_exces": float(np.mean(e[np.isfinite(e)] > 0)), "tient": E <= 0.0}


def exces_e(e: np.ndarray, h: np.ndarray, s: np.ndarray) -> dict:
    """Révision 2 (§§ 6.1, 6.2) : excès quand chaque case a déjà son e(ξ, θ) (−inf = rien à respecter dans cette case :
    pas de charnière, ou direction sans peau qui relève d'un autre terme). h et s accompagnent la case critique (s = nan
    si le terme de la case n'est pas « rayon + marge − peau »)."""
    if not np.isfinite(e).any():
        raise ValueError("aucune case mesurée")
    i, t = np.unravel_index(int(np.argmax(e)), e.shape)
    E = float(e[i, t])
    return {"exces_cm": E, "rayon_cm": float(h[i, t]), "peau_cm": float(s[i, t]), "plan": int(i), "direction": int(t),
            "theta_deg": float(t * 360.0 / N_DIRECTIONS), "part_en_exces": float(np.mean(e[np.isfinite(e)] > 0)),
            "tient": E <= 0.0}


# ------------------------------------------------------------------------------------------------ révision 2 : outils
def poser(ch: dict, J2: np.ndarray, a2: np.ndarray, k2: np.ndarray) -> np.ndarray:
    """Triangles de la charnière posés sur la peau (§ 6.1) : J -> J2, a -> a2, k -> k2 (k2 rendu orthogonal à a2),
    e_w -> k2 × a2. Rotation rigide : la charnière n'est pas déformée."""
    a2 = a2 / np.linalg.norm(a2)
    k2 = k2 - (k2 @ a2) * a2
    k2 = k2 / np.linalg.norm(k2)
    A = np.stack([ch["k"], ch["a"], ch["e_w"]])           # lignes : repère B5
    B = np.stack([k2, a2, np.cross(k2, a2)])               # lignes : repère peau
    R = B.T @ A
    return (ch["triangles"] - ch["J"]) @ R.T + J2


def _point_segments_2d(P: np.ndarray, A: np.ndarray, B: np.ndarray) -> np.ndarray:
    """Distance de chaque point P (n, 2) au plus proche des segments [A, B] (m, 2)."""
    D = B - A
    L2 = np.maximum((D * D).sum(1), 1e-30)
    t = np.clip(((P[:, None, :] - A[None]) * D[None]).sum(2) / L2[None], 0.0, 1.0)
    Q = A[None] + t[:, :, None] * D[None]
    return np.sqrt(((P[:, None, :] - Q) ** 2).sum(2)).min(1)


def _croisent_2d(A1, B1, A2, B2) -> bool:
    def orient(p, q, r):
        return (q[..., 0] - p[..., 0]) * (r[..., 1] - p[..., 1]) - (q[..., 1] - p[..., 1]) * (r[..., 0] - p[..., 0])
    o1 = orient(A1[:, None], B1[:, None], A2[None])
    o2 = orient(A1[:, None], B1[:, None], B2[None])
    o3 = orient(A2[None], B2[None], A1[:, None])
    o4 = orient(A2[None], B2[None], B1[:, None])
    return bool(((o1 * o2 < 0) & (o3 * o4 < 0)).any())


def distance_sections(S1: np.ndarray, S2: np.ndarray, O: np.ndarray, e1: np.ndarray, e2: np.ndarray) -> float:
    """§ 6.1, 2 : plus petite distance entre deux ensembles de segments d'un même plan ; 0 s'ils se croisent (les deux
    sections s'interpénètrent) ; inf si l'un est vide. Exacte : sans croisement, le minimum entre deux segments est
    atteint à une extrémité."""
    if len(S1) == 0 or len(S2) == 0:
        return math.inf
    p = lambda S: np.stack([np.c_[(S[:, i] - O) @ e1, (S[:, i] - O) @ e2] for i in (0, 1)], axis=1)  # noqa: E731
    Q1, Q2 = p(S1), p(S2)
    if _croisent_2d(Q1[:, 0], Q1[:, 1], Q2[:, 0], Q2[:, 1]):
        return 0.0
    d1 = _point_segments_2d(Q1.reshape(-1, 2), Q2[:, 0], Q2[:, 1]).min()
    d2 = _point_segments_2d(Q2.reshape(-1, 2), Q1[:, 0], Q1[:, 1]).min()
    return float(min(d1, d2))


def distance_point_section(X: np.ndarray, S: np.ndarray, O: np.ndarray, e1: np.ndarray, e2: np.ndarray) -> float:
    """§ 6.2 : distance d'un point du plan à la plus proche des segments S du même plan."""
    q = np.array([[(X - O) @ e1, (X - O) @ e2]])
    A = np.c_[(S[:, 0] - O) @ e1, (S[:, 0] - O) @ e2]
    B = np.c_[(S[:, 1] - O) @ e1, (S[:, 1] - O) @ e2]
    return float(_point_segments_2d(q, A, B)[0])


def premiers_impacts(S: np.ndarray, c: np.ndarray, e1: np.ndarray, e2: np.ndarray, th: np.ndarray, rmax: float):
    """Comme `rayons_plan(premier=True)`, mais rend aussi l'indice du segment touché (−1 si aucun) : § 6.2, pour savoir
    si la peau touchée est celle du doigt (côté libre) ou de la commissure (côté palmé)."""
    r_out = np.full(len(th), np.nan)
    i_out = np.full(len(th), -1, int)
    if len(S) == 0:
        return r_out, i_out
    A = np.c_[(S[:, 0] - c) @ e1, (S[:, 0] - c) @ e2]
    B = np.c_[(S[:, 1] - c) @ e1, (S[:, 1] - c) @ e2]
    D = B - A
    for i, t in enumerate(th):
        u = np.array([math.cos(t), math.sin(t)])
        det = u[0] * (-D[:, 1]) - u[1] * (-D[:, 0])
        ok = np.abs(det) > 1e-14
        r = np.where(ok, (A[:, 0] * (-D[:, 1]) - A[:, 1] * (-D[:, 0])) / np.where(ok, det, 1.0), np.nan)
        s = np.where(ok, (u[0] * A[:, 1] - u[1] * A[:, 0]) / np.where(ok, det, 1.0), np.nan)
        m = ok & (s >= -1e-12) & (s <= 1 + 1e-12) & (r > 1e-9) & (r <= rmax)
        if m.any():
            j = int(np.nonzero(m)[0][np.argmin(r[m])])
            r_out[i], i_out[i] = r[j], j
    return r_out, i_out


def lieu(theta_deg: float) -> str:
    """θ depuis k (latéral) vers e_w (palmaire) : nom de la direction."""
    t = theta_deg % 360.0
    noms = [(0, "latéral"), (45, "diagonal palmaire"), (90, "palmaire"), (135, "diagonal palmaire"),
            (180, "latéral"), (225, "diagonal dorsal"), (270, "dorsal"), (315, "diagonal dorsal"), (360, "latéral")]
    return min(noms, key=lambda x: abs(x[0] - t))[1]

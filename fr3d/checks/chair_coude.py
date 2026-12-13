"""FR3DV2-24, § 9.5 de docs/FR3DV2-24-sous-couche.md — la chair du coude se croise-t-elle SANS la couche ? (mesure
seule). Partie numpy, sans Blender : partagée par fr3d/blender/chair_coude.py, son lanceur et les tests.

La chair d'un segment (définition de la mesure)
-----------------------------------------------
La chair d'un groupe de sites G, à la pose de référence, est l'ensemble des points x
- DANS la silhouette : s(x) > 0, s = distance signée à la silhouette (positive dedans) ;
- dont l'os le plus proche, parmi TOUS les sites, est un site de G : g_G(x) > 0, avec
  g_G(x) = min_{k ∉ G} d_k(x) − min_{k ∈ G} d_k(x), d_k = distance signée à l'ossature du site k (négative dedans).
C'est la règle « un point de chair appartient à l'os le plus proche » (§ 1.2 de la phase 1), appliquée à tous les
sites. Sans la couche, la chair est RIGIDE avec son os : à la pose q, x va en T_G(q) · T_G(réf)⁻¹ · x.

Le test d'appartenance (nommé)
------------------------------
Un point y (ramené au repère de référence de H) est dans la chair de H si δ_H(y) > 0, avec

    δ_H(y) = min( s(y), g_H(y) / 2 ).

- s est la distance EXACTE à la silhouette (plus proche point, arbre BVH) ; son signe est la parité des rayons
  (vote à 2 sur 3, `enveloppes.point_dedans`), pas la normale du triangle le plus proche (fausse près des arêtes) ;
- g_H / 2 est un MINORANT de la distance à la face intérieure de la chair de H (la surface d_k = d_H qui la sépare
  de la chair voisine) : chaque d_k est 1-lipschitzien, donc g_H l'est à 2, et un point où g_H = γ est à au moins
  γ / 2 de la surface g_H = 0 ; égal quand les deux os les plus proches sont de part et d'autre, sur une même droite.
- δ_H est donc un minorant de la distance de y au bord de la chair de H (le bord est la réunion de la peau et des
  faces intérieures, la distance au bord d'une intersection est le minimum des distances aux bords) ; il est
  1-lipschitzien, ce qui permet un crible sûr sur une grille (`crible`).

Ce qui est croisé
-----------------
Les sommets du BORD de la chair de G : les sommets de peau (silhouette remaillée) et les sommets de face intérieure
(racines de g_G sur les arêtes d'une grille). Un sommet de G est croisé avec la chair de H à la pose q si
δ_H(M·x) > TOL_CM. « À la surface » = sommet de peau ; « en volume » = sommet de face intérieure. La profondeur
publiée est δ_H (minorant). Chair contre os : un sommet de G est croisé avec la pièce P (site de H) s'il est dans P
(parité) à plus de TOL_CM de sa surface (distance exacte à P seule, pièce par pièce).

La tolérance
------------
TOL_CM = 1e-3 cm (10 µm). Les arbres BVH de Blender sont en float32 : à 100 cm de l'origine, un ulp vaut 7,6·10⁻⁶ cm,
la distance d'un point à un triangle est exacte à ≈ 1·10⁻⁵ cm près ; les racines des faces intérieures sont prises par
bissection à 1·10⁻⁵ cm. 10 µm, c'est 100 fois ce bruit, et 21 fois moins qu'e_min (0,21 cm) : deux surfaces
tangentes (la peau de G sur la peau de H, la face intérieure de G sur celle de H, à la pose de référence) ne comptent
pas, une pénétration de 0,01 mm compte.
"""
from __future__ import annotations

import math

import numpy as np

TOL_CM = 1e-3
BISSECTION_CM = 1e-5
PLAFOND_CM = 4.0        # δ plafonné : au-delà de 4 cm, la profondeur n'est pas cherchée (comme PORTEE_M2_CM)
PAS_GRILLE_CM = 0.25    # grille des faces intérieures et du crible


def inv(M: np.ndarray) -> np.ndarray:
    R, t = M[:3, :3], M[:3, 3]
    out = np.eye(4)
    out[:3, :3] = R.T
    out[:3, 3] = -R.T @ t
    return out


def appliquer(M: np.ndarray, P: np.ndarray) -> np.ndarray:
    return P @ M[:3, :3].T + M[:3, 3]


def passage(T_g: np.ndarray, Tref_g: np.ndarray, T_h: np.ndarray, Tref_h: np.ndarray) -> np.ndarray:
    """M : un point de la chair de G (repère monde de référence) -> repère monde de référence de H, à la pose q.
    M = T_H(réf) · T_H(q)⁻¹ · T_G(q) · T_G(réf)⁻¹."""
    return Tref_h @ inv(T_h) @ T_g @ inv(Tref_g)


def delta(s: np.ndarray, d_dans: np.ndarray, d_hors: np.ndarray) -> np.ndarray:
    """δ = min(s, g/2), g = d_hors − d_dans (d_dans : min des d_k du groupe ; d_hors : min des autres), plafonné."""
    return np.minimum(np.minimum(s, (d_hors - d_dans) / 2.0), PLAFOND_CM)


def croises(prof: np.ndarray, tol: float = TOL_CM) -> np.ndarray:
    return prof > tol


def racine_bissection(f, a: np.ndarray, b: np.ndarray, fa: np.ndarray, eps: float = BISSECTION_CM) -> np.ndarray:
    """Racines de f sur les segments [a, b] (f(a) > 0 ≥ f(b) ou l'inverse), vectorisé : bissection jusqu'à eps."""
    a, b = a.copy(), b.copy()
    sa = fa > 0
    n = max(1, int(math.ceil(math.log2(max(np.linalg.norm(b - a, axis=1).max(initial=0.0), eps) / eps))))
    for _ in range(n):
        m = (a + b) / 2
        fm = f(m)
        meme = (fm > 0) == sa
        a[meme] = m[meme]
        b[~meme] = m[~meme]
    return (a + b) / 2


def aretes_de_changement(proprio: np.ndarray, groupe_ids: set) -> np.ndarray:
    """Arêtes (6-voisinage) d'une grille 3D d'étiquettes où l'on passe de « dans G » à « hors de G ».
    -> tableau (n, 2, 3) des indices de nœuds (dedans, dehors)."""
    dans = np.isin(proprio, list(groupe_ids))
    out = []
    for ax in range(3):
        sl0 = [slice(None)] * 3
        sl1 = [slice(None)] * 3
        sl0[ax], sl1[ax] = slice(None, -1), slice(1, None)
        a, b = dans[tuple(sl0)], dans[tuple(sl1)]
        for m, sens in ((a & ~b, 0), (~a & b, 1)):
            idx = np.argwhere(m)
            j = idx.copy()
            j[:, ax] += 1
            out.append(np.stack([idx, j], 1) if sens == 0 else np.stack([j, idx], 1))
    return np.concatenate(out) if out else np.zeros((0, 2, 3), np.int64)


def crible(delta_noeuds: np.ndarray, lo: np.ndarray, h: float, Y: np.ndarray, tol: float = TOL_CM) -> np.ndarray:
    """Les points Y qui PEUVENT être dans la chair (δ > tol) : δ est 1-lipschitzien, donc δ(y) ≤ δ(n) + |y − n| pour
    le nœud n le plus proche ; hors de la grille, le point est hors de la chair (la grille couvre la chair + marge)."""
    nd = np.rint((Y - lo) / h).astype(np.int64)
    dedans_grille = np.all((nd >= 0) & (nd < np.array(delta_noeuds.shape)), axis=1)
    out = np.zeros(len(Y), bool)
    i = np.nonzero(dedans_grille)[0]
    n = nd[i]
    dist = np.linalg.norm(Y[i] - (lo + n * h), axis=1)
    out[i] = delta_noeuds[tuple(n.T)] + dist > tol
    return out


# ------------------------------------------------------------------------------------------------ angles
def premier_passage(angles: list[float], valeurs: list[float], seuil: float) -> dict | None:
    """Premier angle (dans l'ordre donné) où la valeur dépasse `seuil` ; interpolation linéaire entre les deux poses
    qui l'encadrent. -> {angle_interpole, avant, apres, valeur_avant, valeur_apres} ou None."""
    for k in range(1, len(angles)):
        if valeurs[k] > seuil >= valeurs[k - 1]:
            a0, a1, v0, v1 = angles[k - 1], angles[k], valeurs[k - 1], valeurs[k]
            t = (seuil - v0) / (v1 - v0) if v1 != v0 else 0.0
            return {"angle_interpole_deg": round(a0 + t * (a1 - a0), 4), "pose_avant_deg": a0, "pose_apres_deg": a1,
                    "valeur_avant_cm": round(v0, 6), "valeur_apres_cm": round(v1, 6)}
    if valeurs and valeurs[0] > seuil:
        return {"angle_interpole_deg": None, "deja_au_premier_angle": angles[0], "valeur_cm": round(valeurs[0], 6)}
    return None


# ------------------------------------------------------------------------------------------------ cas construit
def cas_construit(theta_deg: float, pas: float = 0.25):
    """Deux « segments » analytiques, pour le test qui doit échouer sans le calcul : une silhouette = cylindre de rayon
    4 cm d'axe x (|x| ≤ 20), deux os = segments [−15, −2] et [2, 15] sur l'axe ; la chair de A est le côté x < 0,
    celle de B le côté x > 0 (face intérieure : le plan x = 0). B tourne de theta autour de l'axe y passant par
    (0, 0, −1) (charnière décentrée, comme le coude). -> (points du bord de A, δ_B de ces points)."""
    def s_cyl(P):
        r = np.hypot(P[:, 1], P[:, 2])
        return np.minimum(4.0 - r, 20.0 - np.abs(P[:, 0]))

    def d_seg(P, x0, x1):
        x = np.clip(P[:, 0], x0, x1)
        return np.linalg.norm(P - np.stack([x, np.zeros_like(x), np.zeros_like(x)], 1), axis=1)

    # bord de A : face intérieure x = 0 (grille) et peau (cylindre r = 4, −20 ≤ x ≤ 0)
    g = np.arange(-4.0, 4.0 + 1e-9, pas)
    Y, Z = np.meshgrid(g, g)
    face = np.stack([np.zeros(Y.size), Y.ravel(), Z.ravel()], 1)
    face = face[np.hypot(face[:, 1], face[:, 2]) < 4.0]
    t = np.arange(0, 2 * math.pi, pas / 4.0)
    xs = np.arange(-20.0, 0.0 + 1e-9, pas)
    T, X = np.meshgrid(t, xs)
    peau = np.stack([X.ravel(), 4 * np.cos(T.ravel()), 4 * np.sin(T.ravel())], 1)
    bord = np.concatenate([face, peau])
    # B tourne de theta : on ramène les points de A dans le repère de B (rotation inverse autour de la charnière)
    th = math.radians(theta_deg)
    c, s_ = math.cos(-th), math.sin(-th)
    R = np.array([[c, 0, s_], [0, 1, 0], [-s_, 0, c]])
    piv = np.array([0.0, 0.0, -1.0])
    Yb = (bord - piv) @ R.T + piv
    db = d_seg(Yb, 2.0, 15.0)
    da = d_seg(Yb, -15.0, -2.0)
    return bord, delta(s_cyl(Yb), db, da)

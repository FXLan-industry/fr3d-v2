"""FR3DV2-39 — pilote coude de la chair déformable (note validée par Pepper le 13/12/2026,
docs/FR3DV2-39-chair-deformable.md, partie 2). Partie numpy, sans Blender : partagée par
fr3d/blender/chair_deformable_coude.py, son lanceur et les tests.

La chair déformée (ce qui est implémenté, et rien de plus)
-----------------------------------------------------------
- La chair du coude U : les points de la silhouette dont l'os le plus proche, parmi TOUS les sites, est bras.L,
  avant_bras.L ou radius.L (la chair de § 9.5, les deux groupes réunis). Les faces de U avec les autres sites (thorax,
  main…) ne changent pas.
- Repère de la bande (point 1) : l'axe de la carte du segment distal (zones_sous_couche.json, `coude.L.attribuee.anneau`,
  dans le repère de avant_bras.L au repos), ses 16 secteurs de 22,5°. Cote λ(x) = (x − c)·a, angle φ(x) autour de a.
- Bornes par secteur : [λ⁻ ; λ⁺] = la bande de la zone qui contient le centre de l'articulation (`bande_du_pli_cm` :
  les autres bandes du secteur sont séparées par une coupure axiale, c'est-à-dire par une enveloppe publiée), coupée
  à mi-chemin du joint suivant de chaque côté. Entre deux centres de secteur, λ⁻ et λ⁺ sont interpolés linéairement en
  angle (point 1, dernier alinéa).
- Loi (point 2) : s = clip((λ − λ⁻(φ)) / (λ⁺(φ) − λ⁻(φ)), 0, 1), w_B = 3s² − 2s³, w_A = 1 − w_B ; calculés une fois au
  repos (fonctions de la position au repos seulement). Déformation : DQS entre M_A = T_bras(q)·T_bras(réf)⁻¹ et
  M_B = T_k(q)·T_k(réf)⁻¹, k = le site de l'avant-bras (avant_bras.L ou radius.L) le plus proche du point au repos.
- Les deux moitiés (point 4) : A = U ∩ {w_B ≤ ½}, B = U ∩ {w_B > ½}.

Antécédent exact (le test d'appartenance de la chair déformée)
-------------------------------------------------------------
Le DQS de deux transformations rigides avec le poids w est une transformation rigide S(w) (le quaternion dual mélangé
est normalisé). Un point posé p est l'image d'un point x de poids w_B(x) = w si et seulement si x = S(w)⁻¹ p et
f(w) = w_B(S(w)⁻¹ p) − w = 0 : l'appartenance de p à l'image d'une moitié se ramène à chercher les racines de f, une
fonction d'UNE variable, sur [0 ; ½] (A) ou ]½ ; 1] (B), puis à vérifier que l'antécédent x est dans U (exact, côté
Blender). Racines : bords exacts (w = 0 : x dans la partie rigide de A, w_B(x) = 0 ; w = 1 : partie rigide de B),
changements de signe sur un échantillonnage régulier de w, puis bissection. Plusieurs racines = un repli.

Profondeur
----------
Pour un point p dans l'image d'une moitié H : la distance de p au bord de Φ(H). Le bord de H au repos est échantillonné
(peau, interface w_B = ½, faces avec les autres sites) et posé par Φ. Avec d_t la distance de p à l'échantillon posé le
plus proche du type t, r_t le rayon de recouvrement de l'échantillon au repos et L le lipschitzien de Φ :
- minorant = min_t (d_t − L·r_t), ramené à ≥ 0 (tout point du bord posé est à moins de L·r_t d'un échantillon posé) ;
- majorant = min_t d_t (un échantillon posé est sur le bord de Φ(H) si Φ est injective sur la moitié — vérifié par
  le signe du jacobien, publié).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from fr3d.checks import sous_couche_passe as sp

RACINE = Path(__file__).resolve().parents[2]
ARTEFACT = RACINE / "fr3d/articulations/chair_deformable_coude.json"
ZONE = "coude.L"
N_SECTEURS = 16
# pli antérieur (point 4) : liste FIGÉE AVANT LA MESURE — les secteurs « avant » du côté de la flexion dont la bande du
# pli fait au moins 10 cm (zones_sous_couche.json, coude.L) : 14, 15, 0, 1, 2, 3
SECTEURS_PLI = (14, 15, 0, 1, 2, 3)
SECTEURS_ETROITS = (12, 11, 10)     # 12 (0,845 cm) et 11 (0,963 cm) : sp.SECTEURS_ETROITS ; 10 : bande du pli 0,607 cm
SEUIL_VOLUME = 0.05
PAS_VOLUME_CM = 0.25


def smoothstep(s: np.ndarray) -> np.ndarray:
    s = np.clip(s, 0.0, 1.0)
    return s * s * (3.0 - 2.0 * s)


# ------------------------------------------------------------------------------------------------ bande
def anneau_publie(racine: Path = RACINE) -> dict:
    z = json.loads((racine / "fr3d/articulations/zones_sous_couche.json").read_text(encoding="utf-8"))
    if z["zones"][ZONE]["lecture_publiee"] != "attribuee":
        raise SystemExit("zones_sous_couche.json : la lecture publiée n'est plus « attribuee »")
    return z["zones"][ZONE]["attribuee"]["anneau"]


def axe_proximal(racine: Path = RACINE) -> list:
    z = json.loads((racine / "fr3d/articulations/zones_sous_couche.json").read_text(encoding="utf-8"))
    return z["zones"]["aisselle.L"]["attribuee"]["anneau"]["axe"]


def bornes_bande(anneau: dict, axe_bras: list) -> dict:
    """λ⁻, λ⁺ par secteur (cm, sur l'axe de la carte du segment distal).

    - étendue : la bande du pli du secteur (zones_sous_couche.anneau.secteurs[k].bande_du_pli_cm) ;
    - plafond distal : la moitié de l'axe de l'avant-bras (L/2) ;
    - plafond proximal : la cote du milieu de l'axe du bras (P_épaule + P_coude)/2 sur l'axe distal.
    Le minimum visé (le rayon du membre) n'est PAS imposé : il est rapporté (`sous_le_rayon`)."""
    P0, u, L, _e1, _e2 = repere(anneau["axe"])
    milieu_bras = (np.array(axe_bras[0], float) + np.array(axe_bras[1], float)) / 2
    plaf_prox = float((milieu_bras - P0) @ u)
    plaf_dist = L / 2
    lo, hi, src = [], [], []
    for sec in anneau["secteurs"]:
        b0, b1 = sec["bande_du_pli_cm"]
        lo.append(max(b0, plaf_prox))
        hi.append(min(b1, plaf_dist))
        src.append([b0, b1])
    return {"lo": np.array(lo), "hi": np.array(hi), "bande_du_pli_cm": src, "plafond_proximal_cm": plaf_prox,
            "plafond_distal_cm": plaf_dist}


def repere(axe):
    from fr3d.checks.zones_sous_couche import repere_axe
    return repere_axe(axe)


def coordonnees(X_distal: np.ndarray, axe) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """(λ, φ, secteur, ρ) de points au repère de l'os distal au repos. φ ∈ [0 ; 2π[, secteur = rint(φ/22,5°) mod 16
    (le même que sp.secteurs et zones_sous_couche.anneau)."""
    P0, u, _L, e1, e2 = repere(axe)
    x = X_distal - P0
    lam = x @ u
    r = x - np.outer(lam, u)
    phi = np.mod(np.arctan2(r @ e2, r @ e1), 2 * math.pi)
    sect = np.rint(phi / (2 * math.pi / N_SECTEURS)).astype(int) % N_SECTEURS
    return lam, phi, sect, np.linalg.norm(r, axis=1)


def interp_angle(phi: np.ndarray, valeurs: np.ndarray) -> np.ndarray:
    """Interpolation linéaire périodique entre les centres des secteurs (k · 22,5°)."""
    d = 2 * math.pi / N_SECTEURS
    t = phi / d
    k0 = np.floor(t).astype(int) % N_SECTEURS
    f = t - np.floor(t)
    return (1 - f) * valeurs[k0] + f * valeurs[(k0 + 1) % N_SECTEURS]


def poids_B(X_distal: np.ndarray, axe, lo: np.ndarray, hi: np.ndarray) -> np.ndarray:
    lam, phi, _, _ = coordonnees(X_distal, axe)
    a, b = interp_angle(phi, lo), interp_angle(phi, hi)
    return smoothstep((lam - a) / (b - a))


def lambda_milieu(phi: np.ndarray, lo: np.ndarray, hi: np.ndarray) -> np.ndarray:
    """La cote de l'interface w_B = ½ (s = ½) à l'angle φ."""
    return (interp_angle(phi, lo) + interp_angle(phi, hi)) / 2


# ------------------------------------------------------------------------------------------------ DQS
def _dq(M):
    return sp.dq_de_matrice(np.asarray(M, float))


def transfos(MA: np.ndarray, MB: np.ndarray, w: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """S(w) = DQS((1 − w) M_A + w M_B), normalisé (le même que sp.dqs) : (R (m, 3, 3), t (m, 3))."""
    ra, da = _dq(MA)
    rb, db = _dq(MB)
    if float(np.dot(ra, rb)) < 0:
        rb, db = -rb, -db
    w = np.asarray(w, float)[:, None]
    br = (1 - w) * ra + w * rb
    bd = (1 - w) * da + w * db
    nr = np.linalg.norm(br, axis=1, keepdims=True)
    br, bd = br / nr, bd / nr
    q0, v = br[:, 0], br[:, 1:]
    dw, dv = bd[:, :1], bd[:, 1:]
    t = 2.0 * (q0[:, None] * dv - dw * v + np.cross(v, dv))
    x, y, z = v[:, 0], v[:, 1], v[:, 2]
    R = np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - q0 * z), 2 * (x * z + q0 * y)], -1),
                  np.stack([2 * (x * y + q0 * z), 1 - 2 * (x * x + z * z), 2 * (y * z - q0 * x)], -1),
                  np.stack([2 * (x * z - q0 * y), 2 * (y * z + q0 * x), 1 - 2 * (x * x + y * y)], -1)], 1)
    return R, t


def deformer(X: np.ndarray, w: np.ndarray, MA: np.ndarray, MB: np.ndarray) -> np.ndarray:
    """Φ(x) = S(w_B(x)) x (DQS, le même que sp.dqs avec les poids (1 − w, w))."""
    return sp.dqs(X, np.stack([1 - w, w], 1), [MA, MB])


def antecedents(P: np.ndarray, MA: np.ndarray, MB: np.ndarray, wfun, moitie: str, n: int = 48,
                iterations: int = 40, tol_bord: float = 1e-12):
    """Les antécédents de chaque point posé P[i] dans la moitié `moitie` ('A' : w ∈ [0 ; ½], 'B' : w ∈ ]½ ; 1]).

    wfun(X) -> w_B(X) (X au repère monde de référence). -> (indices i, poids w, antécédents x), une ligne par racine.
    Racines : bord rigide exact (w = 0 pour A, w = 1 pour B, si w_B(x) y vaut exactement 0 ou 1), puis changements de
    signe de f(w) = w_B(S(w)⁻¹ p) − w entre deux échantillons réguliers, raffinés par bissection."""
    P = np.asarray(P, float)
    m = len(P)
    if moitie == "A":
        ws = np.linspace(0.0, 0.5, n + 1)
    else:
        ws = np.linspace(0.5, 1.0, n + 1)
    R, t = transfos(MA, MB, ws)
    F = np.empty((n + 1, m))
    for k in range(n + 1):
        X = (P - t[k]) @ R[k]          # R⁻¹ (p − t) = Rᵀ (p − t)
        F[k] = wfun(X) - ws[k]
    I, W = [], []
    # bord rigide exact
    kb = 0 if moitie == "A" else n
    bord = np.abs(F[kb]) <= tol_bord
    I.append(np.nonzero(bord)[0])
    W.append(np.full(int(bord.sum()), ws[kb]))
    # changements de signe (f > 0 contre f ≤ 0) entre échantillons consécutifs, hors de l'intervalle qui touche le bord
    # rigide déjà compté
    pos = F > 0
    for k in range(n):
        ch = pos[k] != pos[k + 1]
        if moitie == "A" and k == 0:
            ch &= ~bord
        if moitie == "B" and k == n - 1:
            ch &= ~bord
        idx = np.nonzero(ch)[0]
        if not len(idx):
            continue
        a = np.full(len(idx), ws[k])
        b = np.full(len(idx), ws[k + 1])
        pa = pos[k, idx]
        Pi = P[idx]
        for _ in range(iterations):
            mid = (a + b) / 2
            Rm, tm = transfos(MA, MB, mid)
            X = np.einsum("nij,ni->nj", Rm, Pi - tm)
            fm = wfun(X) - mid
            meme = (fm > 0) == pa
            a = np.where(meme, mid, a)
            b = np.where(meme, b, mid)
        I.append(idx)
        W.append((a + b) / 2)
    I = np.concatenate(I).astype(np.int64) if I else np.zeros(0, np.int64)
    W = np.concatenate(W) if W else np.zeros(0)
    if moitie == "B":
        garde = W > 0.5
        I, W = I[garde], W[garde]
    Rw, tw = transfos(MA, MB, W) if len(W) else (np.zeros((0, 3, 3)), np.zeros((0, 3)))
    X = np.einsum("nij,ni->nj", Rw, P[I] - tw) if len(W) else np.zeros((0, 3))
    return I, W, X


def jacobien(X: np.ndarray, wfun, MA, MB, h: float = 1e-3) -> tuple[np.ndarray, np.ndarray]:
    """(det, σ_max) de DΦ en chaque point (différences centrées, pas h)."""
    J = np.empty((len(X), 3, 3))
    for ax in range(3):
        e = np.zeros(3)
        e[ax] = h
        Xp, Xm = X + e, X - e
        J[:, :, ax] = (deformer(Xp, wfun(Xp), MA, MB) - deformer(Xm, wfun(Xm), MA, MB)) / (2 * h)
    det = np.linalg.det(J)
    smax = np.linalg.norm(J, ord=2, axis=(1, 2))
    return det, smax


# ------------------------------------------------------------------------------------------------ volume
def nombre_d_enroulement_colonnes(hits_t: list, hits_signe: list, z: np.ndarray) -> np.ndarray:
    """Nombre d'enroulement le long d'une colonne : rayon venu de −∞ dans la direction +e ; chaque traversée du
    maillage fermé orienté compte +1 si le rayon y entre (normale · e < 0), −1 s'il en sort. hits_t : abscisses des
    traversées, hits_signe : +1 / −1 ; z : abscisses des nœuds. -> nombre d'enroulement à chaque nœud."""
    if not len(hits_t):
        return np.zeros(len(z), int)
    o = np.argsort(hits_t)
    t = np.asarray(hits_t)[o]
    s = np.asarray(hits_signe)[o]
    c = np.concatenate([[0], np.cumsum(s)])
    return c[np.searchsorted(t, z, side="right")]


def enroulement_generalise(V: np.ndarray, T: np.ndarray, p: np.ndarray) -> float:
    """Nombre d'enroulement généralisé du maillage (V, T) au point p (somme des angles solides / 4π, formule de Van
    Oosterom–Strackee) : ≈ 1 dedans pour un maillage fermé orienté vers l'extérieur, robuste aux petits trous."""
    a, b, c = V[T[:, 0]] - p, V[T[:, 1]] - p, V[T[:, 2]] - p
    la, lb, lc = (np.linalg.norm(v, axis=1) for v in (a, b, c))
    num = np.einsum("ij,ij->i", a, np.cross(b, c))
    den = (la * lb * lc + np.einsum("ij,ij->i", a, b) * lc + np.einsum("ij,ij->i", b, c) * la
           + np.einsum("ij,ij->i", c, a) * lb)
    return float((2 * np.arctan2(num, den)).sum() / (4 * math.pi))


def incertitude_volume(aire_cm2: float, pas: float, v_ref: float) -> float:
    """Point 3 : l'aire de peau de la bande fois h/2, rapportée au volume de référence."""
    return aire_cm2 * pas / 2 / v_ref


def verdict_volume(v: float, v_ref: float, inc: float) -> dict:
    ecart = (v - v_ref) / v_ref
    if inc > SEUIL_VOLUME:
        return {"ecart_relatif": round(ecart, 5), "incertitude_relative": round(inc, 5),
                "verdict": "non mesurable (incertitude > 5 %)"}
    if abs(ecart) + inc <= SEUIL_VOLUME:
        v_ = "tenu"
    elif abs(ecart) - inc > SEUIL_VOLUME:
        v_ = "dépassé"
    else:
        v_ = "indécis (le seuil est dans la fourchette)"
    return {"ecart_relatif": round(ecart, 5), "incertitude_relative": round(inc, 5), "verdict": v_}

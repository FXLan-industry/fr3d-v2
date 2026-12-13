"""FR3DV2-39 A1 — peau continue du coude posée par relaxation ARAP de surface ; secteurs 10, 11, 12 en recouvrement
(décisions de Pepper du 13/12/2026 sur le chiffrage A/B/C : B écarté, C retenu pour 10, 11, 12 seulement). Partie
numpy, sans Blender : partagée par fr3d/blender/chair_deformable_coude_a1.py, son lanceur et les tests.

Ce qui est posé (et rien de plus)
--------------------------------
- La peau : le maillage de peau de U du pilote (remaillage 0,25 cm, `deformable.npz` : peau_X, peau_T), au repos.
- Contraintes dures : les sommets hors de la bande du pilote (w_B = 0 ou 1 : sous une enveloppe publiée) sont posés
  RIGIDEMENT avec leur os (w = 0 : bras.L ; w = 1 : le site k de l'avant-bras le plus proche au repos) ; les sommets de
  la bande (0 < w < 1) sont libres. Os : un sommet libre ne s'enfonce pas dans une pièce d'un site du coude plus
  qu'au repos (projection sur la surface de la pièce). Pont et fût : à part, non corrigés (pas de projection).
- Contact peau / peau : non-pénétration (deux triangles sans sommet commun ne se coupent pas plus qu'au repos),
  imposée par projection des sommets passés derrière le plan du triangle d'en face.
- Secteurs 10, 11, 12 : la peau y est COUPÉE le long de l'interface (triangles de la bande partagés en volet A,
  w moyen ≤ ½, et volet B, > ½ ; les sommets communs aux deux volets sont dédoublés). Le volet B (avant-bras) glisse
  SOUS le volet A (bras) : un sommet du volet B au-dessus de la surface posée du volet A, là où il la recouvre, est
  ramené dessous ; il ne traverse aucun os (même projection que plus haut).

Énergie, solveur, arrêt (voir docs/FR3DV2-39-chair-deformable-a1.md)
---------------------------------------------------------------------------
- Énergie ARAP de surface (Sorkine & Alexa 2007), poids cotangents de la peau au repos, ramenés à ≥ COT_MIN (les angles
  obtus du remaillage donnent des poids négatifs, qui rendent le système indéfini).
- Solveur local / global : rotations par sommet (SVD 3×3), puis système linéaire des sommets libres L_FF x_F = b_F −
  L_FC x_C ; L_FF ne dépend pas de la pose : son inverse dense est calculée une fois (6 227 sommets libres).
- Projections (os, peau / peau, volet sous l'enveloppe voisine) après chaque pas global.
- Continuation : de la référence vers chaque bout du balayage, pas de 1° ; l'état initial d'un angle = la solution de
  l'angle précédent transportée par le DQS incrémental de chaque sommet.
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

from fr3d.checks import chair_deformable as cd

RACINE = Path(__file__).resolve().parents[2]
ARTEFACT_A1 = RACINE / "fr3d/articulations/chair_deformable_coude_a1.json"
SECTEURS_COUPES = (10, 11, 12)          # décision de Pepper (13/12/2026) : C retenu pour 10, 11, 12 seulement
COT_MIN = 1e-3                          # plancher des poids cotangents (fraction de leur médiane)
ITER_MAX = 60                           # itérations local / global par angle
TOL_PAS_CM = 1e-4                       # arrêt : plus grand déplacement d'un sommet libre entre deux itérations
EPS_CONTACT_CM = 1e-4                   # marge des projections
DOSSIER_RESULTATS = "a1_final"          # <sortie>/a1_final : la résolution publiée (les essais rejetés sont ailleurs)


# ------------------------------------------------------------------------------------------------ découpe
def decouper_volets(T: np.ndarray, w: np.ndarray, secteur: np.ndarray, coupes=SECTEURS_COUPES) -> dict:
    """Coupe la peau le long de l'interface dans les secteurs `coupes`.

    Un triangle est « coupé » si le secteur de son premier sommet est dans `coupes` et si au moins un de ses sommets est
    dans la bande (0 < w < 1) ; il va au volet A si son w moyen est ≤ ½, au volet B sinon. Les sommets utilisés à la
    fois par un triangle du volet A et par un triangle du volet B sont dédoublés : la copie B sert aux triangles du
    volet B. -> {T (triangles réindexés), orig (sommet -> sommet d'origine), volet (-1 / 0 = A / 1 = B, par sommet),
    paires (copie A, copie B) par sommet de la ligne de coupe, aretes_coupe (uA, vA, uB, vB), pont (triangles qui
    referment la fente pour le volume), tri_volet (-1 / 0 / 1 par triangle)}."""
    T = np.asarray(T, np.int64)
    n = len(w)
    wt = w[T].mean(1)
    # TOUS les triangles des secteurs coupés sont partagés en côté A / côté B (pas seulement ceux de la bande) : sinon un
    # sommet d'un triangle du volet A resterait cousu à un triangle rigide du côté B hors de la bande, et la coupe ne
    # séparerait pas les deux côtés
    coupe = np.isin(secteur[T[:, 0]], coupes)
    tri_volet = np.full(len(T), -1)
    tri_volet[coupe] = np.where(wt[coupe] <= 0.5, 0, 1)
    usA = np.zeros(n, bool)
    usB = np.zeros(n, bool)
    usA[T[tri_volet == 0].ravel()] = True
    usB[T[tri_volet == 1].ravel()] = True
    ligne = np.nonzero(usA & usB)[0]
    copie = np.full(n, -1)
    copie[ligne] = n + np.arange(len(ligne))
    T2 = T.copy()
    tb = tri_volet == 1
    sub = T2[tb]
    rep = copie[sub]
    sub = np.where(rep >= 0, rep, sub)
    T2[tb] = sub
    orig = np.concatenate([np.arange(n), ligne])
    volet = np.full(len(orig), -1)
    volet[:n][usA] = 0
    volet[:n][usB & ~usA] = 1
    volet[n:] = 1
    # arêtes de la ligne de coupe : arêtes orientées (u -> v) d'un triangle A dont les deux sommets sont sur la ligne
    # et qui appartiennent aussi à un triangle B (orientation inverse)
    ar_B = set()
    for t in T[tb].tolist():
        for i in range(3):
            ar_B.add((t[i], t[(i + 1) % 3]))
    aretes = []
    for t in T[tri_volet == 0].tolist():
        for i in range(3):
            u, v = t[i], t[(i + 1) % 3]
            if copie[u] >= 0 and copie[v] >= 0 and (v, u) in ar_B:
                aretes.append((u, v, int(copie[u]), int(copie[v])))
    aretes = np.array(aretes, np.int64).reshape(-1, 4)
    # fente refermée (volume seulement) : arête A u -> v ; triangles (vA, uA, uB) et (vA, uB, vB)
    pont = np.concatenate([aretes[:, [1, 0, 2]], aretes[:, [1, 2, 3]]]) if len(aretes) else np.zeros((0, 3), np.int64)
    return {"T": T2, "orig": orig, "volet": volet, "paires": np.stack([ligne, copie[ligne]], 1),
            "aretes_coupe": aretes, "pont": pont, "tri_volet": tri_volet}


# ------------------------------------------------------------------------------------------------ ARAP
def libres_de_base(w: np.ndarray, volet: np.ndarray) -> np.ndarray:
    """Sommets libres avant l'ancrage : la bande (0 < w < 1), plus, dans les volets, les sommets rigides de l'AUTRE
    côté (un sommet w = 1 d'un triangle du volet A suit le volet A, pas l'avant-bras ; et inversement)."""
    return ((w > 0) & (w < 1)) | ((volet == 0) & (w >= 1)) | ((volet == 1) & (w <= 0))


def libres_ancres(n: int, T: np.ndarray, libre: np.ndarray) -> tuple[np.ndarray, dict]:
    """Les sommets libres réellement résolus : dans un triangle, et reliés (par des arêtes) à au moins un sommet imposé.
    Les autres (sommets du remaillage hors de tout triangle, îlots libres sans ancre) restent posés par le DQS du
    pilote : sans ancre, l'ARAP n'a pas de solution unique. -> (masque, compte des exclus)."""
    T = np.asarray(T, np.int64)
    dans_tri = np.zeros(n, bool)
    dans_tri[T.ravel()] = True
    parent = np.arange(n)

    def racine(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for a, b in ((0, 1), (1, 2), (2, 0)):
        for i, j in zip(T[:, a].tolist(), T[:, b].tolist()):
            ri, rj = racine(i), racine(j)
            if ri != rj:
                parent[ri] = rj
    rac = np.array([racine(i) for i in range(n)])
    ancre = np.zeros(n, bool)
    fixes = dans_tri & ~libre
    ancre[np.unique(rac[fixes])] = True
    ok = libre & dans_tri & ancre[rac]
    return ok, {"hors_triangles": int((libre & ~dans_tri).sum()), "ilots_sans_ancre": int((libre & dans_tri & ~ok).sum())}


def aretes_cotangentes(V: np.ndarray, T: np.ndarray, cot_min: float = COT_MIN):
    """Arêtes non orientées (i < j) et leurs poids cotangents w_ij = ½ (cot α + cot β), ramenés à ≥ cot_min × médiane.
    -> (E (m, 2), w (m,), nombre de poids ramenés)."""
    I, J, C = [], [], []
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        u = V[T[:, b]] - V[T[:, a]]
        v = V[T[:, c]] - V[T[:, a]]
        cr = np.linalg.norm(np.cross(u, v), axis=1)
        cot = np.einsum("ij,ij->i", u, v) / np.maximum(cr, 1e-15)
        I.append(T[:, b])
        J.append(T[:, c])
        C.append(0.5 * cot)
    I, J, C = np.concatenate(I), np.concatenate(J), np.concatenate(C)
    lo, hi = np.minimum(I, J), np.maximum(I, J)
    cle = lo.astype(np.int64) * (int(V.shape[0]) + 1) + hi
    u_, inv = np.unique(cle, return_inverse=True)
    w = np.bincount(inv, weights=C, minlength=len(u_))
    E = np.stack([u_ // (V.shape[0] + 1), u_ % (V.shape[0] + 1)], 1)
    plancher = cot_min * float(np.median(np.abs(w)))
    ramenes = int((w < plancher).sum())
    return E, np.maximum(w, plancher), ramenes


# ------------------------------------------------------------------------------------------------ bord progressif
# FR3DV2-39, bord rigide lissé (14/12/2026) : au lieu d'une frontière franche (les sommets w = 0 ou 1 rigides, les
# autres libres : la frontière suit les arêtes du remaillage, en dents de scie), les sommets libres proches de la
# limite rigide LISSE λ = λ±(φ) (la courbe de la bande du pilote, pas les arêtes) sont tirés vers la pose rigide de
# l'os de ce côté, avec une raideur qui croît de 0 (à h de la limite) à l'infini (sur la limite). Rien n'est changé
# aux sommets rigides (enveloppes publiées) ; à la référence la cible est la position de repos (porte 1 inchangée).
T_MIN_RAMPE = 0.01          # t = δ/h plancher : κ(0,01) = 9 801 (la raideur reste finie, le système reste défini)
PAS_COURBE_DEG = 0.1        # échantillonnage de la courbe limite λ±(φ)
FENETRE_COURBE_RAD = 0.6    # au plus ± 34° autour du sommet (la limite est à moins de h ≤ 1 cm : très large)


def distance_courbe(lam: np.ndarray, phi: np.ndarray, rho: np.ndarray, bornes: np.ndarray) -> np.ndarray:
    """Distance (cm) de chaque point (λ, φ, ρ) à la courbe λ = interp_angle(φ, bornes) dans la carte locale
    (arc ρ·Δφ, λ) — le rayon ρ est celui du point (approximation de la surface par un cylindre local, dite). La courbe
    est échantillonnée tous les PAS_COURBE_DEG : résolution ρ · 0,05° (0,004 cm à ρ = 5 cm), bien sous h."""
    pj = np.radians(np.arange(0.0, 360.0, PAS_COURBE_DEG))
    lj = cd.interp_angle(pj, np.asarray(bornes, float))
    out = np.full(len(lam), np.inf)
    for a in range(0, len(lam), 512):
        sl = slice(a, a + 512)
        dphi = np.angle(np.exp(1j * (pj[None, :] - phi[sl, None])))
        d2 = (rho[sl, None] * dphi) ** 2 + (lj[None, :] - lam[sl, None]) ** 2
        d2 = np.where(np.abs(dphi) <= FENETRE_COURBE_RAD, d2, np.inf)
        out[sl] = np.sqrt(d2.min(1))
    return out


def kappa_rampe(delta: np.ndarray, h: float) -> np.ndarray:
    """Raideur relative de la rampe : κ(t) = ((1 − t)/t)², t = δ/h ∈ [T_MIN_RAMPE ; 1] ; 0 au-delà de h ; κ(½) = 1
    (autant que les arêtes du sommet), → ∞ sur la limite rigide."""
    t = np.clip(np.asarray(delta, float) / h, T_MIN_RAMPE, None)
    return np.where(t < 1, ((1 - np.minimum(t, 1)) / t) ** 2, 0.0)


def rampe_bord(lam, phi, rho, lo, hi, volet, libre, h: float) -> dict:
    """La rampe de chaque sommet libre : côté (0 : limite λ⁻, le bras ; 1 : limite λ⁺, l'avant-bras), distance δ à la
    limite lisse de ce côté, κ. Côté : le plus proche ; dans un volet (secteurs coupés), TOUJOURS le côté du volet
    (A : λ⁻, B : λ⁺), sinon le volet serait recousu à l'autre os à travers la coupe. -> {cote, delta, kappa}."""
    n = len(lam)
    d_lo, d_hi = np.full(n, np.inf), np.full(n, np.inf)
    F = np.nonzero(libre)[0]
    d_lo[F] = distance_courbe(lam[F], phi[F], rho[F], lo)
    d_hi[F] = distance_courbe(lam[F], phi[F], rho[F], hi)
    cote = np.where(d_hi < d_lo, 1, 0)
    cote = np.where(volet == 0, 0, np.where(volet == 1, 1, cote))
    delta = np.where(cote == 1, d_hi, d_lo)
    kap = np.where(libre, kappa_rampe(np.where(np.isfinite(delta), delta, 1e9), h), 0.0)
    return {"cote": cote, "delta": delta, "kappa": kap}


class ARAP:
    """ARAP de surface à sommets libres `libre` (masque) et sommets imposés (les autres). `kappa` (optionnel, par
    sommet) : terme de position κ_i · D_i · |x_i − y_i|² (D_i = somme des poids des arêtes du sommet, y = cible passée à
    pas_global) — la rampe du bord progressif ; None : ARAP d'A1 à l'identique."""

    def __init__(self, V0: np.ndarray, T: np.ndarray, libre: np.ndarray, cot_min: float = COT_MIN,
                 kappa: np.ndarray | None = None):
        self.V0 = np.asarray(V0, float)
        self.n = len(V0)
        self.libre = np.asarray(libre, bool)
        self.E, self.w, self.ramenes = aretes_cotangentes(self.V0, np.asarray(T), cot_min)
        i, j = self.E[:, 0], self.E[:, 1]
        # sommets dont la rotation compte : libres et leurs voisins
        act = np.zeros(self.n, bool)
        act[self.libre] = True
        touche = self.libre[i] | self.libre[j]
        act[i[touche]] = True
        act[j[touche]] = True
        self.E, self.w = self.E[touche], self.w[touche]
        self.i, self.j = self.E[:, 0], self.E[:, 1]
        self.actifs = np.nonzero(act)[0]
        self.F = np.nonzero(self.libre)[0]
        idx = np.full(self.n, -1)
        idx[self.F] = np.arange(len(self.F))
        self.idx = idx
        nf = len(self.F)
        L = np.zeros((nf, nf))
        fi, fj = idx[self.i], idx[self.j]
        for a, b in ((fi, fj), (fj, fi)):
            m = a >= 0
            np.add.at(L, (a[m], a[m]), self.w[m])
            mm = m & (b >= 0)
            np.add.at(L, (a[mm], b[mm]), -self.w[mm])
        self.k_pos = None
        if kappa is not None:
            self.k_pos = np.asarray(kappa, float)[self.F] * np.diag(L).copy()
            L[np.arange(nf), np.arange(nf)] += self.k_pos
        self.Linv = np.linalg.inv(L)
        self.e0 = self.V0[self.i] - self.V0[self.j]

    def rotations(self, X: np.ndarray) -> np.ndarray:
        e = X[self.i] - X[self.j]
        S = np.zeros((self.n, 3, 3))
        P = self.w[:, None, None] * np.einsum("ma,mb->mab", self.e0, e)
        np.add.at(S, self.i, P)
        np.add.at(S, self.j, P)
        R = np.tile(np.eye(3), (self.n, 1, 1))
        a = self.actifs
        U, _s, Vt = np.linalg.svd(S[a])
        Ra = np.einsum("nji,nkj->nik", Vt, U)          # R = V Uᵀ
        d = np.linalg.det(Ra)
        neg = d < 0
        if neg.any():
            U2 = U[neg].copy()
            U2[:, :, 2] *= -1
            Ra[neg] = np.einsum("nji,nkj->nik", Vt[neg], U2)
        R[a] = Ra
        return R

    def energie(self, X: np.ndarray, R: np.ndarray) -> float:
        e = X[self.i] - X[self.j]
        ri = np.einsum("mab,mb->ma", R[self.i], self.e0)
        rj = np.einsum("mab,mb->ma", R[self.j], self.e0)
        return float((self.w * (((e - ri) ** 2).sum(1) + ((e - rj) ** 2).sum(1))).sum())

    def pas_global(self, X: np.ndarray, R: np.ndarray, cible: np.ndarray | None = None) -> np.ndarray:
        """Solution des sommets libres (les autres sont lus dans X ; `cible` : positions visées par la rampe)."""
        Rm = 0.5 * (R[self.i] + R[self.j])
        r = self.w[:, None] * np.einsum("mab,mb->ma", Rm, self.e0)      # contribution à b_i (+) et b_j (−)
        nf = len(self.F)
        b = np.zeros((nf, 3))
        fi, fj = self.idx[self.i], self.idx[self.j]
        m = fi >= 0
        np.add.at(b, fi[m], r[m])
        m2 = m & (fj < 0)
        np.add.at(b, fi[m2], self.w[m2, None] * X[self.j[m2]])
        m = fj >= 0
        np.add.at(b, fj[m], -r[m])
        m2 = m & (fi < 0)
        np.add.at(b, fj[m2], self.w[m2, None] * X[self.i[m2]])
        if self.k_pos is not None:
            if cible is None:
                raise ValueError("ARAP avec rampe : la cible est obligatoire")
            b += self.k_pos[:, None] * cible[self.F]
        Y = X.copy()
        Y[self.F] = self.Linv @ b
        return Y


# ------------------------------------------------------------------------------------------------ mesures
def det_triangles(X: np.ndarray, V0: np.ndarray, T: np.ndarray, Rexp: np.ndarray) -> np.ndarray:
    """Jacobien signé de chaque triangle : aire posée orientée selon la normale attendue (la normale au repos tournée
    par Rexp, rotation RIGIDE du DQS du triangle — elle ne se retourne jamais), divisée par l'aire au repos. > 0 : le
    triangle ne s'est pas retourné ; ≤ 0 : repli."""
    n0 = np.cross(V0[T[:, 1]] - V0[T[:, 0]], V0[T[:, 2]] - V0[T[:, 0]])
    a0 = np.linalg.norm(n0, axis=1)
    nexp = np.einsum("tab,tb->ta", Rexp, n0 / np.maximum(a0, 1e-15)[:, None])
    n1 = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]])
    return np.einsum("ij,ij->i", n1, nexp) / np.maximum(a0, 1e-15)


def normales_sommets(X: np.ndarray, T: np.ndarray, n: int) -> np.ndarray:
    nt = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]])
    N = np.zeros((n, 3))
    for k in range(3):
        np.add.at(N, T[:, k], nt)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-15)


def glissement(X: np.ndarray, T: np.ndarray, paires: np.ndarray, tri_volet: np.ndarray, m_repos: np.ndarray,
               R_A: np.ndarray) -> dict:
    """Glissement du volet B par rapport au volet A, sur la ligne de coupe. Pour chaque sommet de la ligne (copie A, copie
    B ; confondues au repos) : d = x_B − x_A ; n = normale posée du volet A en x_A ; m = la direction de A vers B dans
    la surface (m_repos, la direction axiale tangente au repos, tournée par R_A, puis rendue tangente à n).
    -> s = d·m (> 0 : la fente s'ouvre, il faut ce recouvrement au repos ; < 0 : B glisse sous A de |s|),
    cisaillement = d·(n × m), normale = d·n (< 0 : B sous A)."""
    a, b = paires[:, 0], paires[:, 1]
    TA = T[tri_volet == 0]
    N = normales_sommets(X, TA, len(X))[a]
    m = np.einsum("ab,nb->na", R_A, m_repos)
    m = m - np.einsum("ij,ij->i", m, N)[:, None] * N
    m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-15)
    d = X[b] - X[a]
    return {"s": np.einsum("ij,ij->i", d, m), "cisaillement": np.einsum("ij,ij->i", d, np.cross(N, m)),
            "normale": np.einsum("ij,ij->i", d, N), "ecart": np.linalg.norm(d, axis=1)}


def transport(X: np.ndarray, w: np.ndarray, M_prec: dict, M: dict, kb: np.ndarray, sites_b) -> np.ndarray:
    """État initial d'un angle : S_q(w) S_prec(w)⁻¹ x pour chaque sommet (DQS de son poids au repos)."""
    Y = X.copy()
    for k, s in enumerate(sites_b):
        mk = kb == k
        if not mk.any():
            continue
        Rp, tp = cd.transfos(M_prec["bras.L"], M_prec[s], w[mk])
        Rq, tq = cd.transfos(M["bras.L"], M[s], w[mk])
        x0 = np.einsum("nji,nj->ni", Rp, X[mk] - tp)
        Y[mk] = np.einsum("nij,nj->ni", Rq, x0) + tq
    return Y


def rotations_dqs(w: np.ndarray, kb: np.ndarray, M: dict, sites_b) -> np.ndarray:
    R = np.empty((len(w), 3, 3))
    for k, s in enumerate(sites_b):
        mk = kb == k
        if mk.any():
            R[mk], _ = cd.transfos(M["bras.L"], M[s], w[mk])
    return R


def angle_rotation_deg(R: np.ndarray) -> float:
    return math.degrees(math.acos(max(-1.0, min(1.0, (float(np.trace(R)) - 1) / 2))))

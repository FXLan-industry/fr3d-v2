"""Primitives fermées et orientées, toutes construites par révolution d'un profil.

Une seule fonction de construction (`revolution`) : un profil (r, z) qui part de
l'axe et revient sur l'axe donne un solide fermé de genre 0. Le sens du profil
est corrigé automatiquement, les normales sont toujours sortantes.
"""
from __future__ import annotations

import math

from fr3d.mesh.maillage import Maillage, Vec, rotation_vers

Profil = list[tuple[float, float]]  # (r, z), r >= 0


def _aire_profil(profil: Profil) -> float:
    s = 0.0
    n = len(profil)
    for k in range(n):
        r1, z1 = profil[k]
        r2, z2 = profil[(k + 1) % n]
        s += r1 * z2 - r2 * z1
    return s / 2.0


def revolution(profil: Profil, segments: int) -> Maillage:
    """Révolution de `profil` autour de +Z.

    Contraintes : le premier et le dernier point sont sur l'axe (r = 0), tous les
    autres ont r > 0. Le profil fermé par l'axe ne doit pas se recouper.
    """
    if segments < 3:
        raise ValueError("au moins 3 segments")
    if len(profil) < 3:
        raise ValueError("profil trop court")
    debut, fin = profil[0], profil[-1]
    if debut[0] != 0.0 or fin[0] != 0.0:
        raise ValueError("le profil doit commencer et finir sur l'axe (r = 0)")
    if any(r <= 0.0 for r, _ in profil[1:-1]):
        raise ValueError("seuls les extrémités du profil peuvent être sur l'axe")
    if _aire_profil(profil) < 0:  # on veut le sens trigonométrique dans le plan (r, z)
        profil = list(reversed(profil))
        debut, fin = profil[0], profil[-1]

    anneaux = profil[1:-1]
    m = len(anneaux)
    sommets: list[Vec] = [(0.0, 0.0, debut[1])]
    for r, z in anneaux:
        for j in range(segments):
            t = 2.0 * math.pi * j / segments
            sommets.append((r * math.cos(t), r * math.sin(t), z))
    sommets.append((0.0, 0.0, fin[1]))
    bas, haut = 0, len(sommets) - 1

    def idx(i: int, j: int) -> int:
        return 1 + i * segments + (j % segments)

    faces: list[tuple[int, ...]] = []
    for j in range(segments):
        faces.append((bas, idx(0, j + 1), idx(0, j)))
    for i in range(m - 1):
        for j in range(segments):
            faces.append((idx(i, j), idx(i, j + 1), idx(i + 1, j + 1), idx(i + 1, j)))
    for j in range(segments):
        faces.append((idx(m - 1, j), idx(m - 1, j + 1), haut))
    return Maillage(tuple(sommets), tuple(faces))


def arc(rayon: float, de_deg: float, a_deg: float, pas: int) -> Profil:
    """Arc de cercle dans le plan (r, z), angle mesuré depuis le pôle bas (-Z)."""
    out = []
    for k in range(pas + 1):
        phi = math.radians(de_deg + (a_deg - de_deg) * k / pas)
        out.append((rayon * math.sin(phi) + 0.0, -rayon * math.cos(phi)))
    return out


def sphere(rayon: float, segments: int = 32, anneaux: int = 16) -> Maillage:
    p = arc(rayon, 0.0, 180.0, anneaux)
    p[0] = (0.0, -rayon)
    p[-1] = (0.0, rayon)
    return revolution(p, segments)


def cylindre(rayon: float, z0: float, z1: float, segments: int = 32) -> Maillage:
    return revolution([(0.0, z0), (rayon, z0), (rayon, z1), (0.0, z1)], segments)


def enveloppe_convexe(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Enveloppe convexe d'un nuage du plan (chaîne monotone d'Andrew), sens trigonométrique, sans point aligné."""
    pts = sorted(set((float(x), float(y)) for x, y in points))
    if len(pts) < 3:
        raise ValueError("au moins trois points distincts")

    def croix(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    bas, haut = [], []
    for p in pts:
        while len(bas) >= 2 and croix(bas[-2], bas[-1], p) <= 0:
            bas.pop()
        bas.append(p)
    for p in reversed(pts):
        while len(haut) >= 2 and croix(haut[-2], haut[-1], p) <= 0:
            haut.pop()
        haut.append(p)
    return bas[:-1] + haut[:-1]


def prisme(polygone: list[tuple[float, float]], z0: float, z1: float) -> Maillage:
    """FR3DV2-30 § 16 : prisme droit d'axe +Z entre z0 et z1 sur un polygone CONVEXE du plan (x, y) — solide fermé de
    genre 0, normales sortantes. Sert aux joues de la charnière compacte (enveloppe du cercle de l'axe et du pont)."""
    if not z0 < z1:
        raise ValueError("il faut z0 < z1")
    n = len(polygone)
    if n < 3:
        raise ValueError("au moins trois sommets")
    aire = sum(polygone[i][0] * polygone[(i + 1) % n][1] - polygone[(i + 1) % n][0] * polygone[i][1]
               for i in range(n)) / 2.0
    if aire < 0:
        polygone = list(reversed(polygone))
    sommets = tuple((x, y, z0) for x, y in polygone) + tuple((x, y, z1) for x, y in polygone)
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return Maillage(sommets, tuple(faces))


def calotte(r_int: float, r_ext: float, couverture_deg: float, segments: int = 32, pas: int = 12) -> Maillage:
    """Coque sphérique creuse, fond au pôle -Z, ouverte vers +Z.

    `couverture_deg` : angle couvert depuis le fond (90 = demi-sphère ; au-delà,
    la lèvre retient la pièce mâle).
    """
    if not 0.0 < r_int < r_ext:
        raise ValueError("il faut 0 < r_int < r_ext")
    if not 0.0 < couverture_deg < 180.0:
        raise ValueError("couverture entre 0 et 180 degrés exclus")
    ext = arc(r_ext, 0.0, couverture_deg, pas)
    inter = list(reversed(arc(r_int, 0.0, couverture_deg, pas)))
    ext[0] = (0.0, -r_ext)
    inter[-1] = (0.0, -r_int)
    return revolution(ext + inter, segments)


def tube(r_int: float, r_ext: float, z0: float, z1: float, segments: int = 32) -> Maillage:
    """Tube (cylindre percé) d'axe +Z entre z0 et z1 : solide fermé de genre 1, normales sortantes.

    C'est la seule primitive qui ne touche pas l'axe : le profil (r, z) est un rectangle fermé
    révolutionné, l'alésage est la face intérieure. Sert aux alésages des charnières.
    """
    if not 0.0 < r_int < r_ext:
        raise ValueError("il faut 0 < r_int < r_ext")
    if not z0 < z1:
        raise ValueError("il faut z0 < z1")
    if segments < 3:
        raise ValueError("au moins 3 segments")
    # profil parcouru dans le sens trigonométrique du plan (r, z) : normales sortantes
    profil = [(r_int, z0), (r_ext, z0), (r_ext, z1), (r_int, z1)]
    n = len(profil)
    sommets: list[Vec] = []
    for r, z in profil:
        for j in range(segments):
            t = 2.0 * math.pi * j / segments
            sommets.append((r * math.cos(t), r * math.sin(t), z))

    def idx(i: int, j: int) -> int:
        return (i % n) * segments + (j % segments)

    faces = [(idx(i, j), idx(i, j + 1), idx(i + 1, j + 1), idx(i + 1, j)) for i in range(n) for j in range(segments)]
    return Maillage(tuple(sommets), tuple(faces))


def _grille_fermee(points, n_i: int, n_j: int, periodique_j: bool) -> Maillage:
    """Solide fermé à partir de deux nappes paramétrées (extérieure, intérieure).

    `points(nappe, i, j)` donne le sommet (i < n_i rangées, j < n_j colonnes) de la nappe 0 (extérieure,
    normales vers l'extérieur du solide) ou 1 (intérieure). Les bords i = 0 et i = n_i - 1 sont fermés par
    des parois ; les bords j aussi, sauf si `periodique_j` (la colonne n_j rejoint la colonne 0).
    Le sens des faces est corrigé en fin de construction par le signe du volume.
    """
    sommets: list[Vec] = []
    for nappe in (0, 1):
        for i in range(n_i):
            for j in range(n_j):
                sommets.append(points(nappe, i, j))

    def idx(nappe: int, i: int, j: int) -> int:
        return nappe * n_i * n_j + i * n_j + (j % n_j)

    faces: list[tuple[int, ...]] = []
    nj = n_j if periodique_j else n_j - 1
    for i in range(n_i - 1):
        for j in range(nj):
            faces.append((idx(0, i, j), idx(0, i + 1, j), idx(0, i + 1, j + 1), idx(0, i, j + 1)))
            faces.append((idx(1, i, j), idx(1, i, j + 1), idx(1, i + 1, j + 1), idx(1, i + 1, j)))
    for j in range(nj):  # parois des rangées extrêmes
        faces.append((idx(0, 0, j), idx(0, 0, j + 1), idx(1, 0, j + 1), idx(1, 0, j)))
        faces.append((idx(0, n_i - 1, j), idx(1, n_i - 1, j), idx(1, n_i - 1, j + 1), idx(0, n_i - 1, j + 1)))
    if not periodique_j:
        for i in range(n_i - 1):
            faces.append((idx(0, i, 0), idx(1, i, 0), idx(1, i + 1, 0), idx(0, i + 1, 0)))
            faces.append((idx(0, i, n_j - 1), idx(0, i + 1, n_j - 1), idx(1, i + 1, n_j - 1), idx(1, i, n_j - 1)))
    m = Maillage(tuple(sommets), tuple(faces))
    if m.volume() < 0:
        m = Maillage(m.sommets, tuple(tuple(reversed(f)) for f in m.faces))
    return m


def _pas(etendue_deg: float, pas_deg: float) -> int:
    return max(1, int(math.ceil(etendue_deg / pas_deg - 1e-9)))


def secteur_coque(r_int: float, r_ext: float, th0_deg: float, th1_deg: float, ps0_deg: float, ps1_deg: float,
                  pas_deg: float = 3.0) -> Maillage:
    """Secteur de coque sphérique, solide fermé : r_int <= r <= r_ext, colatitude θ (depuis +Z) entre th0 et
    th1, azimut ψ (depuis +X vers +Y) entre ps0 et ps1. Les quatre bords sont des surfaces exactes : deux
    cônes de sommet le centre (θ constant) et deux demi-plans passant par l'axe Z (ψ constant).
    Si ps1 - ps0 = 360, le secteur fait le tour (aucune paroi en ψ). Les pôles sont exclus (0 < θ < 180).
    """
    if not 0.0 < r_int < r_ext:
        raise ValueError("il faut 0 < r_int < r_ext")
    if not 0.0 < th0_deg < th1_deg < 180.0:
        raise ValueError("il faut 0 < th0 < th1 < 180 (pôles exclus)")
    tour = abs((ps1_deg - ps0_deg) - 360.0) < 1e-9
    if not (0.0 < ps1_deg - ps0_deg < 360.0 or tour):
        raise ValueError("il faut 0 < ps1 - ps0 <= 360")
    n_i = _pas(th1_deg - th0_deg, pas_deg) + 1
    n_j = _pas(ps1_deg - ps0_deg, pas_deg) + (0 if tour else 1)

    def points(nappe, i, j):
        r = r_ext if nappe == 0 else r_int
        th = math.radians(th0_deg + (th1_deg - th0_deg) * i / (n_i - 1))
        ps = math.radians(ps0_deg + (ps1_deg - ps0_deg) * j / (n_j if tour else n_j - 1))
        return (r * math.sin(th) * math.cos(ps), r * math.sin(th) * math.sin(ps), r * math.cos(th))
    return _grille_fermee(points, n_i, n_j, tour)


def secteur_anneau(r_int: float, r_ext: float, z0: float, z1: float, ps0_deg: float, ps1_deg: float,
                   pas_deg: float = 3.0) -> Maillage:
    """Secteur de tube d'axe +Z, solide fermé : r_int <= r <= r_ext, z0 <= z <= z1, azimut entre ps0 et ps1
    (depuis +X vers +Y). Les faces d'extrémité en azimut sont des demi-plans passant par l'axe."""
    if not 0.0 < r_int < r_ext or not z0 < z1:
        raise ValueError("il faut 0 < r_int < r_ext et z0 < z1")
    if not 0.0 < ps1_deg - ps0_deg < 360.0:
        raise ValueError("il faut 0 < ps1 - ps0 < 360")
    n_j = _pas(ps1_deg - ps0_deg, pas_deg) + 1

    # rangées : 0 = bas, 1 = haut ; nappes : extérieure / intérieure
    def points(nappe, i, j):
        r = r_ext if nappe == 0 else r_int
        ps = math.radians(ps0_deg + (ps1_deg - ps0_deg) * j / (n_j - 1))
        return (r * math.cos(ps), r * math.sin(ps), z0 if i == 0 else z1)
    return _grille_fermee(points, 2, n_j, False)


def oriente(m: Maillage, axe: Vec, origine: Vec) -> Maillage:
    """Amène l'axe local +Z de `m` sur `axe`, puis place l'origine locale en `origine`."""
    return m.transforme(rotation_vers((0.0, 0.0, 1.0), axe)).translate(origine)


def dans_repere(m: Maillage, ex: Vec, ey: Vec, ez: Vec, origine: Vec) -> Maillage:
    """Pose `m` dans le repère orthonormé direct (ex, ey, ez) d'origine `origine` : le local (x, y, z) va en
    origine + x ex + y ey + z ez. Sert aux secteurs, dont l'azimut zéro (+X local) doit être placé."""
    det = (ex[0] * (ey[1] * ez[2] - ey[2] * ez[1]) - ex[1] * (ey[0] * ez[2] - ey[2] * ez[0])
           + ex[2] * (ey[0] * ez[1] - ey[1] * ez[0]))
    if abs(det - 1.0) > 1e-9:
        raise ValueError(f"repère non orthonormé direct (det {det})")
    M = ((ex[0], ey[0], ez[0]), (ex[1], ey[1], ez[1]), (ex[2], ey[2], ez[2]))
    return m.transforme(M).translate(origine)


def fleche_corde(rayon: float, segments: int) -> float:
    """Écart maximal entre un cercle et son polygone inscrit (sagitta)."""
    return rayon * (1.0 - math.cos(math.pi / segments))

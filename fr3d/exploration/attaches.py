"""Attaches à boucle de la figurine : les détecter par la géométrie, en Python pur.

Trois pièces d'ossature de Dummy 13 portent une petite boucle en trou de serrure au bout d'une
tige : le sommet de `frame-head`, le bas de `frame-ankle-2x`, le dos du clip
`frame-knee-and-elbow-4x`. Ce ne sont pas des membrures : ce sont les pattes par lesquelles les
**coques** se clipsent sur l'ossature (guide d'assemblage v1.0, docs §4.4), et elles servent aussi
d'accroche à l'impression. Sans coques, elles n'ont plus de fonction : elles partent.

On ne les désigne ni par leur nom ni par un indice de sommet. Le critère est géométrique, écrit une
fois, ici, et appliqué à toutes les pièces :

1. **Trou traversant.** La pièce est projetée le long de chacun de ses trois axes et pixellisée au
   pas `PAS` ; un trou est une région vide entièrement entourée de matière. Seuls les petits trous
   comptent (aire entre `AIRE_TROU_MIN` et `AIRE_TROU_MAX`).
2. **Anneau au bout.** Pour chaque direction du plan de projection, le trou est une boucle si la
   paroi qui le sépare du bout de la pièce est mince (au plus `PAROI_MAX`).
3. **Tige.** Depuis le bas du trou, on descend rangée par rangée en suivant la bande de matière
   reliée à la boucle : sa largeur au départ est celle de la tige ; le **pied de tige** est la
   première rangée où la bande s'élargit de plus de `ELARGISSEMENT`. Si la bande ne s'élargit jamais
   à au moins 1,5 fois la tige dans les `PROFONDEUR` suivants, il n'y a pas de corps : ce n'est pas
   une attache.
4. **Coupe au ras du corps, en 3D.** Où commence le corps : si la bande se rétrécit sous la paroi
   de la boucle (tige plus étroite que l'anneau), au pied de cette tige ; sinon (trou de serrure dont
   la fente descend jusqu'au corps — c'est le cas des trois pièces de Dummy 13), au sommet le plus
   avancé juste sous le trou. On y ajoute les sommets du corps qui remontent à côté, dans une fenêtre
   de `FENETRE` : ceux qui, dans le balayage depuis le bout, apparaissent sans être reliés à la
   boucle (bosse, lobe). Le plan de coupe passe juste au-dessus (`MARGE_COUPE`) du plus avancé
   d'entre eux : on coupe la tige, jamais le corps.
5. **Attache** si la partie retirée (sommets au-delà du plan reliés à la boucle) pèse au plus
   `VOLUME_MAX` de la pièce ; un petit trou au bout qui échoue à 3, 4 ou 5 est **inclassable** :
   `AttacheInclassable` est levée et la scène n'est pas construite. Un trou qui n'est pas au bout
   (fenêtre dans le corps) est une partie de la pièce.

Unités : celles des sommets fournis (le projet travaille en cm ; les seuils sont en cm de figurine).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

PAS = 0.01               # cm de figurine (0,1 mm) : pas de pixellisation
AIRE_TROU_MIN = 0.003    # cm² (0,3 mm²)
AIRE_TROU_MAX = 0.04     # cm² (4 mm²)
PAROI_MAX = 0.15         # cm (1,5 mm) : paroi entre le trou et le bout de la pièce
ELARGISSEMENT = 0.015    # cm (0,15 mm) : la bande s'élargit -> pied de tige
PROFONDEUR = 0.3         # cm (3 mm) : profondeur où l'on cherche le corps sous la tige
FENETRE = 0.2            # cm (2 mm) autour de l'empreinte de la tige
MARGE_COUPE = 0.0025     # cm (0,025 mm)
MARGE_EMPREINTE = 0.005  # cm
VOLUME_MAX = 0.25        # fraction du volume de la pièce (la boucle de tête en pèse 0,15 : pièces minuscules)
SOUDURE = 1e-5           # cm : deux sommets plus proches sont le même (STL non soudé)
NOMS_AXES = "XYZ"


class AttacheInclassable(ValueError):
    """Un petit trou au bout d'une pièce n'est ni une attache ni une partie de la pièce."""


@dataclass(frozen=True)
class Attache:
    direction: str            # "+Y"... (repère de la pièce)
    normale: tuple            # vecteur unitaire de la direction
    coupe: float              # niveau du plan de coupe le long de la direction
    sommets: frozenset        # clés (cle()) des sommets retirés
    depassement: float        # du plan de coupe au bout de l'attache
    volume: float
    fraction_volume: float
    largeur_tige: float
    aire_trou: float

    def resume(self) -> dict:
        return {"direction": self.direction, "coupe": round(self.coupe, 5), "sommets_retires": len(self.sommets),
                "depassement_cm": round(self.depassement, 4), "fraction_volume": round(self.fraction_volume, 5),
                "largeur_tige_cm": round(self.largeur_tige, 4), "aire_trou_cm2": round(self.aire_trou, 5)}


def cle(p, pas: float = SOUDURE) -> tuple:
    return tuple(round(c / pas) for c in p)


def souder(sommets, triangles, pas: float = SOUDURE):
    """Fusionne les sommets confondus ; renvoie (sommets uniques, triangles réindexés, clés)."""
    index, uniques, cles, remap = {}, [], [], []
    for p in sommets:
        k = cle(p, pas)
        if k not in index:
            index[k] = len(uniques)
            uniques.append(tuple(float(c) for c in p))
            cles.append(k)
        remap.append(index[k])
    tris = []
    for t in triangles:
        a, b, c = (remap[i] for i in t)
        if a != b and b != c and a != c:
            tris.append((a, b, c))
    return uniques, tris, cles


def volume(sommets, triangles, origine=(0.0, 0.0, 0.0)) -> float:
    o = origine
    v = []
    for a, b, c in triangles:
        p, q, r = ([sommets[i][k] - o[k] for k in range(3)] for i in (a, b, c))
        v.append(p[0] * (q[1] * r[2] - q[2] * r[1]) - p[1] * (q[0] * r[2] - q[2] * r[0])
                 + p[2] * (q[0] * r[1] - q[1] * r[0]))
    return math.fsum(v) / 6.0


# ------------------------------------------------------------------------------------ projection 2D
class Image2D:
    """Projection pixellisée d'une pièce le long d'un axe : plein[i][j], i selon u, j selon v."""

    def __init__(self, sommets, triangles, axe: int, pas: float = PAS):
        self.u, self.v = [k for k in range(3) if k != axe]
        P = [(p[self.u], p[self.v]) for p in sommets]
        self.o = (min(p[0] for p in P) - 2 * pas, min(p[1] for p in P) - 2 * pas)
        self.pas = pas
        self.nu = int((max(p[0] for p in P) - self.o[0]) / pas) + 3
        self.nv = int((max(p[1] for p in P) - self.o[1]) / pas) + 3
        self.plein = [bytearray(self.nv) for _ in range(self.nu)]
        for t in triangles:
            self._remplir(*(P[i] for i in t))

    def centre(self, i, j):
        return self.o[0] + (i + 0.5) * self.pas, self.o[1] + (j + 0.5) * self.pas

    def _remplir(self, a, b, c):
        d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-14:
            return
        i0 = max(0, int((min(a[0], b[0], c[0]) - self.o[0]) / self.pas))
        i1 = min(self.nu - 1, int((max(a[0], b[0], c[0]) - self.o[0]) / self.pas) + 1)
        j0 = max(0, int((min(a[1], b[1], c[1]) - self.o[1]) / self.pas))
        j1 = min(self.nv - 1, int((max(a[1], b[1], c[1]) - self.o[1]) / self.pas) + 1)
        for i in range(i0, i1 + 1):
            x = self.o[0] + (i + 0.5) * self.pas
            col = self.plein[i]
            for j in range(j0, j1 + 1):
                y = self.o[1] + (j + 0.5) * self.pas
                w0 = (b[0] - x) * (c[1] - y) - (b[1] - y) * (c[0] - x)
                w1 = (c[0] - x) * (a[1] - y) - (c[1] - y) * (a[0] - x)
                w2 = (a[0] - x) * (b[1] - y) - (a[1] - y) * (b[0] - x)
                if (w0 >= 0 and w1 >= 0 and w2 >= 0) or (w0 <= 0 and w1 <= 0 and w2 <= 0):
                    col[j] = 1

    def trous(self):
        """Régions vides entièrement entourées de matière : listes de pixels (i, j)."""
        vu = [bytearray(self.nv) for _ in range(self.nu)]
        out = []
        for i0 in range(self.nu):
            for j0 in range(self.nv):
                if self.plein[i0][j0] or vu[i0][j0]:
                    continue
                pile, region, bord = [(i0, j0)], [], False
                vu[i0][j0] = 1
                while pile:
                    i, j = pile.pop()
                    region.append((i, j))
                    if i in (0, self.nu - 1) or j in (0, self.nv - 1):
                        bord = True
                    for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                        if 0 <= a < self.nu and 0 <= b < self.nv and not self.plein[a][b] and not vu[a][b]:
                            vu[a][b] = 1
                            pile.append((a, b))
                if not bord:
                    out.append(region)
        return out


def _bande(img, k_axe, sens, rang, debut, fin):
    """Pixels pleins de la rangée `rang` (perpendiculaire à l'axe k_axe du plan), reliés à [debut, fin]."""
    n_autre = img.nv if k_axe == 0 else img.nu

    def plein(r, q):
        return img.plein[r][q] if k_axe == 0 else img.plein[q][r]
    if not (0 <= rang < (img.nu if k_axe == 0 else img.nv)):
        return None
    cases = [q for q in range(max(0, debut), min(n_autre, fin + 1)) if plein(rang, q)]
    if not cases:
        return None
    a, b = min(cases), max(cases)
    while a - 1 >= 0 and plein(rang, a - 1):
        a -= 1
    while b + 1 < n_autre and plein(rang, b + 1):
        b += 1
    return a, b


def detecter(sommets, triangles) -> tuple[list[Attache], list[dict]]:
    """Attaches d'une pièce (sommets en cm, triangles d'indices). Renvoie (attaches, trous gardés).

    Lève AttacheInclassable si un petit trou au bout d'une pièce n'est ni l'un ni l'autre.
    """
    S, T, cles = souder(sommets, triangles)
    v_piece = abs(volume(S, T))
    vois = [set() for _ in S]
    for a, b, c in T:
        vois[a].update((b, c))
        vois[b].update((a, c))
        vois[c].update((a, b))
    attaches, gardes, inclassables = [], [], []
    for axe in range(3):
        img = Image2D(S, T, axe)
        for trou in img.trous():
            aire = len(trou) * img.pas ** 2
            if not AIRE_TROU_MIN <= aire <= AIRE_TROU_MAX:
                continue
            for k_axe, sens in ((0, 1), (0, -1), (1, 1), (1, -1)):
                r = _analyser(S, T, cles, vois, v_piece, img, axe, trou, aire, k_axe, sens)
                if r is None:
                    continue
                genre, x = r
                {"attache": attaches, "garde": gardes, "inclassable": inclassables}[genre].append(x)
    if inclassables:
        raise AttacheInclassable(f"{len(inclassables)} trou(s) ni attache ni partie de la pièce : {inclassables}")
    for i, a in enumerate(attaches):
        for b in attaches[:i]:
            if a.sommets & b.sommets:
                raise AttacheInclassable(f"attache vue deux fois ({a.direction}, {b.direction}) : critère ambigu")
    return sorted(attaches, key=lambda a: (a.direction, a.coupe)), gardes


def _nes_separes(S, vois, s, graine):
    """Balayage depuis le bout : True pour chaque sommet qui, à son apparition, ne touche pas le morceau
    de la graine (il naît ailleurs : c'est le corps de la pièce qui remonte)."""
    ordre = sorted(range(len(S)), key=lambda i: (-s[i], S[i]))
    parent = list(range(len(S)))
    actif = [False] * len(S)

    def f(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    separes = [False] * len(S)
    i = 0
    while i < len(ordre):
        niveau = s[ordre[i]]
        groupe = []
        while i < len(ordre) and s[ordre[i]] == niveau:
            groupe.append(ordre[i])
            i += 1
        r_graine = f(graine) if actif[graine] else None
        for v in groupe:
            separes[v] = r_graine is None or all(f(w) != r_graine for w in vois[v] if actif[w])
        for v in groupe:
            actif[v] = True
        for v in groupe:
            for w in vois[v]:
                if actif[w]:
                    a, b = f(v), f(w)
                    if a != b:
                        parent[b] = a
    return separes


def _analyser(S, T, cles, vois, v_piece, img, axe, trou, aire, k_axe, sens):
    """Un trou, une direction du plan : None (le trou n'est pas au bout de ce côté) ou (genre, objet)."""
    k3 = (img.u, img.v)[k_axe]               # axe 3D de la direction
    d = tuple(sens if k == k3 else 0 for k in range(3))
    nom = ("+" if sens > 0 else "-") + NOMS_AXES[k3]
    rangs = [p[k_axe] for p in trou]
    autres = [p[1 - k_axe] for p in trou]
    # niveaux le long de la direction (en pixels, croissants vers le bout)
    haut_trou = max(rangs) if sens > 0 else min(rangs)
    bas_trou = min(rangs) if sens > 0 else max(rangs)
    s = [sens * p[k3] for p in S]
    bout = max(s)
    s_haut_trou = sens * (img.o[k_axe] + (haut_trou + (0.5 + 0.5 * sens)) * img.pas)
    paroi = bout - s_haut_trou
    info = {"direction": nom, "axe_projection": NOMS_AXES[axe], "aire_trou_cm2": round(aire, 5),
            "paroi_cm": round(paroi, 4)}
    if paroi > PAROI_MAX:
        return None
    # 3. descendre sous le trou en suivant la bande reliée à la boucle
    debut, fin = min(autres), max(autres)
    largeurs = []
    rang = bas_trou - sens
    n_prof = int(PROFONDEUR / img.pas)
    for _ in range(n_prof):
        b = _bande(img, k_axe, sens, rang, debut, fin)
        if b is None:
            break
        largeurs.append((rang, b))
        debut, fin = b
        rang -= sens
    if len(largeurs) < 3:
        return "inclassable", {**info, "raison": "pas de tige sous la boucle"}
    larg = [b[1] - b[0] + 1 for _, b in largeurs]
    l0 = min(larg)
    if max(larg) < 1.5 * l0:
        return "garde", {**info, "raison": "pas de corps sous la boucle (le trou est dans une pièce mince)"}
    # 4. le fond du trou en 3D : le sommet le plus avancé juste sous le trou, au droit du trou
    k_autre3 = (img.u, img.v)[1 - k_axe]
    o_autre = img.o[1 - k_axe]
    fond = [p[1 - k_axe] for p in trou if abs(p[k_axe] - bas_trou) <= 1]
    a0, a1 = o_autre + min(fond) * img.pas - img.pas, o_autre + (max(fond) + 1) * img.pas + img.pas
    s_bas_trou = sens * (img.o[k_axe] + (bas_trou + (0.5 - 0.5 * sens)) * img.pas)
    n_col = min(range(len(larg)), key=lambda n: (larg[n], n))
    if larg[n_col] < larg[0] - 2:
        # boucle à paroi pleine sur une tige plus étroite : le corps commence au pied de la tige
        n_pied = n_col
        while n_pied + 1 < len(larg) and (larg[n_pied + 1] - l0) * img.pas <= ELARGISSEMENT:
            n_pied += 1
        s_fond = sens * (img.o[k_axe] + (largeurs[n_pied][0] + (0.5 - 0.5 * sens)) * img.pas)
    else:
        # trou de serrure ouvert jusqu'au corps (fente) : le corps commence au fond du trou
        sous = [s[i] for i, p in enumerate(S) if a0 <= p[k_autre3] <= a1 and s[i] <= s_bas_trou + img.pas]
        if not sous:
            return "inclassable", {**info, "raison": "aucune matière sous le trou"}
        s_fond = max(sous)
    # le corps qui remonte à côté : sommets qui apparaissent dans le balayage depuis le bout sans être
    # reliés à la boucle (bosse, lobe, pointe), près du trou, pas plus haut que le fond du trou
    w0, w1 = a0 - FENETRE, a1 + FENETRE
    graine = max((i for i in range(len(S)) if w0 <= S[i][k_autre3] <= w1), key=lambda i: (s[i], S[i]))
    separes = _nes_separes(S, vois, s, graine)
    corps = [s[i] for i, p in enumerate(S) if separes[i] and i != graine and w0 <= p[k_autre3] <= w1
             and s[i] <= s_fond + img.pas]
    coupe = max([s_fond] + corps) + MARGE_COUPE
    if coupe > s_bas_trou + 3 * img.pas:
        return "inclassable", {**info, "raison": f"la coupe {coupe:.4f} passe au-dessus du trou {s_bas_trou:.4f}"}
    e_autre = (w0, w1)
    # sommets au-delà du plan, reliés à la boucle
    graines = [graine]
    retires, pile = set(graines), list(graines)
    while pile:
        v = pile.pop()
        for w in vois[v]:
            if w not in retires and s[w] > coupe:
                retires.add(w)
                pile.append(w)
    tri = [t for t in T if all(v in retires for v in t)]
    v_ret = abs(volume(S, tri, tuple(d[k] * coupe for k in range(3))))
    if v_ret > VOLUME_MAX * v_piece:
        return "inclassable", {**info, "raison": f"boucle trop lourde ({v_ret / v_piece:.3f} de la pièce)"}
    return "attache", Attache(nom, d, coupe, frozenset(cles[v] for v in retires), bout - coupe, v_ret,
                              v_ret / v_piece, l0 * img.pas, aire)

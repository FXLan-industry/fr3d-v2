"""FR3DV2-27 § 19 : le pivot du pouce BOUGE pendant l'opposition (docs/FR3DV2-27-arche-palmaire-methode.md § 19).

Consigne (Tony, 2026-12-11) : pouce ouvert (extension), le pivot est là où il est aujourd'hui, au bord extérieur de la
paume ; en opposition vers l'annulaire et l'auriculaire, il a glissé d'environ 1 cm vers l'intérieur, par-dessus la
paume, dans l'alignement de la base du 2ᵉ métacarpien, légèrement en avant du plan de la paume ; entre les deux, il suit
l'opposition de façon continue (centre de rotation instantané de la selle trapézo-métacarpienne, le 1ᵉʳ métacarpien
emporte l'éminence thénar à travers la paume).

Ce module :
- LIT la trajectoire de la base du 1ᵉʳ métacarpien (le point C de `Parametres.cmc`, emporté par l'os `pouce_mc`) et le
  CONTOUR DE LA PAUME sur la vue de la paume (projection sur le plan (u, v) des pièces `paume*` de l'os `main`,
  enveloppe convexe) — distance signée de la base au contour (< 0 : dedans) ;
- porte la TRANSLATION DU CENTRE de la CMC pilotée par le degré d'opposition, HYPOTHÈSE (aucune source lue ne donne le
  déplacement du centre de rotation instantané de la trapézo-métacarpienne en millimètres) :
    * degré d'opposition s(φ) = min(1, max(0, φ / butée de flexion)) : 0 pour toute pose en extension (pouce ouvert) et
      au neutre (le repos ne bouge pas), 1 à la butée anatomique de flexion de la CMC (opposition complète), linéaire
      entre les deux (continu, pas de saut) ; il ne dépend que de la flexion de CMC — deux oppositions à la même flexion
      ont la même translation ;
    * translation = s · A · (+v) : vers l'intérieur de la paume (côté cubital), dans le plan de la paume. A (engagée) =
      v de l'index − v de C = 1,075 cm : à l'opposition complète, le centre est dans l'alignement du 2ᵉ métacarpien.
      Pas de composante w : les axes de Crisco abaissent déjà la base de 1,0 à ~0,76 cm (lu, § 19.1), soit ~0,16 cm
      devant la face palmaire de la plaque (w = 0,6) — « légèrement en avant du plan de la paume » ;
    * elle s'applique aux trois os du pouce (`pouce_mc`, `pouce_p1`, `pouce_p2`) : tout ce que porte le 1ᵉʳ
      métacarpien (manchon de CMC, barre ; l'éminence thénar si elle existait — B5 n'en a pas) est emporté.
  Ce n'est PAS un degré de liberté : aucune butée n'est ajoutée ni déplacée ; la translation est une fonction de φ.
- est INSTALLÉ dans le processus seulement (comme l'arche, `arche_flexion`) : B5 n'est pas modifié.
"""
from __future__ import annotations

from fr3d.articulations import b5_main as B5
from fr3d.checks import arche_flexion as A
from fr3d.checks.collisions import collision, profondeur
from fr3d.conventions import nom_os
from fr3d.mesh.maillage import dot, scale, sub

STATUT = "HYPOTHÈSE (pas de source lue : déplacement du centre de la trapézo-métacarpienne en cm)"
DIRECTION_UVW = (0.0, 1.0, 0.0)          # +v : vers l'intérieur de la paume (côté cubital), dans le plan de la paume
SENSIBILITE_CM = 0.5                     # ±5 mm sur la position finale (consigne)


def amplitude_engagee(p: B5.Parametres = B5.PARAMS) -> float:
    """A (cm) : de C à l'alignement du 2ᵉ métacarpien, le long de +v (v de l'index − v de C)."""
    return B5.v_doigt("index", p) - p.cmc[1]


def configurations(p: B5.Parametres = B5.PARAMS) -> dict:
    """Amplitude A (cm) de chaque configuration mesurée : pivot fixe (aujourd'hui), engagée, ±5 mm."""
    a = amplitude_engagee(p)
    return {"pivot_fixe": 0.0, "pivot_mobile": a, "pivot_moins_5mm": a - SENSIBILITE_CM,
            "pivot_plus_5mm": a + SENSIBILITE_CM}


AMPLITUDE_ENGAGEE = "pivot_mobile"   # § 19.2 : la configuration engagée (lue par le test du contour)


def flexion_de(pose: dict | None) -> float:
    pp = {**B5.ANGLES_REPOS_POUCE, **((pose or {}).get("pouce") or {})}
    return float(pp["cmc_flexion"])


def degre_opposition(flexion: float, p: B5.Parametres = B5.PARAMS) -> float:
    """s(φ) ∈ [0, 1] : 0 en extension et au neutre, 1 à la butée de flexion de CMC, linéaire entre les deux."""
    return min(1.0, max(0.0, flexion / p.butee_cmc("flexion")))


def translation(flexion: float, amplitude: float, p: B5.Parametres = B5.PARAMS) -> tuple:
    """Vecteur (repère squelette, côté gauche) de la translation du centre de CMC à la flexion `flexion`."""
    return scale(B5.direction(DIRECTION_UVW), degre_opposition(flexion, p) * amplitude)


_B5 = A._ORIGINAL           # B5.transformations d'origine (l'arche s'installe par-dessus, `A._transformations`)
_AMPLITUDE: list = [0.0]


def _transformations(pose=None, p: B5.Parametres = B5.PARAMS, cote: str = "L") -> dict:
    out = _B5(pose, p, cote)
    a = _AMPLITUDE[0]
    if a:
        D = B5.Rigide(t=translation(flexion_de(pose), a, p))
        if cote == "R":
            D = D.miroir()
        for o in B5.POUCE_OS:
            out[o] = D.apres(out[o])
    return out


def installer(amplitude: float, arche: dict | None = None):
    """Dans CE processus seulement : B5.transformations porte le pivot mobile d'amplitude `amplitude` (cm) et l'arche
    `arche` (`arche_flexion.configurations()`). L'arche se compose par-dessus : `A._ORIGINAL` devient l'enveloppe du
    pivot, donc `arche_flexion.pieces_posees` (qui réinstalle l'arche) garde le pivot."""
    _AMPLITUDE[0] = float(amplitude)
    A._ORIGINAL = _transformations if amplitude else _B5
    A.installer(arche)


def desinstaller():
    _AMPLITUDE[0] = 0.0
    A._ORIGINAL = _B5
    A.installer(None)
    B5.transformations = _B5


# --------------------------------------------------------------------- interpénétrations, avec la paire main / pouce_mc
def pieces_posees(pose: dict | None, arche: dict | None, p: B5.Parametres = B5.PARAMS, cote: str = "L") -> list:
    """[(nom, os, maillage)] de la main posée, arche et pivot tels qu'installés (`arche_flexion.pieces_posees`)."""
    return A.pieces_posees(pose, arche, p, cote)


def exclusions(cote: str = "L") -> set:
    """Celles de `arche_flexion.exclusions`, SAUF la paire main / pouce_mc : le manchon de CMC (os `pouce_mc`) traverse
    la plaque de paume (os `main`), et cette paire n'était pas contrôlée (§ 19.0, point 2)."""
    return A.exclusions(cote) - {tuple(sorted((nom_os("main", cote), nom_os("pouce_mc", cote))))}


def interpenetrations(posees: list, cote: str = "L") -> tuple[list[dict], int]:
    """Paires de pièces d'os différents, non exclus, qui s'intersectent, avec leur PÉNÉTRATION en cm
    (`collisions.profondeur`), triées ; et le nombre de paires contrôlées. Balaye toutes les paires de pièces."""
    ex = exclusions(cote)
    boites = [(n, o, m, m.boite()) for n, o, m in posees]
    out, n_ctl = [], 0
    for i, (na, oa, ma, ba) in enumerate(boites):
        for nb, ob, mb, bb in boites[i + 1:]:
            if oa == ob:
                continue
            if tuple(sorted((oa, ob))) in ex and not (A.est_thenar(na) or A.est_thenar(nb)):
                continue
            n_ctl += 1
            if any(ba[1][k] < bb[0][k] or bb[1][k] < ba[0][k] for k in range(3)):
                continue
            if collision(ma, mb):
                (a, oa_), (b, ob_) = sorted(((na, oa), (nb, ob)))
                out.append({"paire": f"{a} / {b}", "os": f"{oa_} / {ob_}",
                            "penetration_cm": round(profondeur(ma, mb), 4)})
    return sorted(out, key=lambda x: x["paire"]), n_ctl


# ------------------------------------------------------------------------------------------- lecture : base et contour
def uvw(x) -> tuple:
    r = B5.repere()
    d = sub(x, r["W"])
    return tuple(dot(d, r[k]) for k in ("u", "v", "w"))


def base_mc1(pose: dict | None, p: B5.Parametres = B5.PARAMS) -> tuple:
    """(u, v, w) de la base du 1ᵉʳ métacarpien (C, emporté par l'os `pouce_mc`) dans la pose, avec ce qui est installé."""
    return uvw(B5.transformations(pose, p, "L")["pouce_mc"].point(B5.local(p.cmc)))


def pivot(pose: dict | None, p: B5.Parametres = B5.PARAMS) -> tuple:
    """(u, v, w) du centre de CMC (C translaté), repère de la paume : il ne tourne pas, il glisse."""
    return uvw(B5.local(p.cmc)) if not _AMPLITUDE[0] else tuple(
        c + dot(translation(flexion_de(pose), _AMPLITUDE[0], p), B5.repere()[k])
        for c, k in zip(uvw(B5.local(p.cmc)), ("u", "v", "w")))


def _enveloppe(points: list) -> list:
    pts = sorted(set(points))
    if len(pts) <= 2:
        return pts

    def croix(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    bas, haut = [], []
    for q in pts:
        while len(bas) >= 2 and croix(bas[-2], bas[-1], q) <= 0:
            bas.pop()
        bas.append(q)
    for q in reversed(pts):
        while len(haut) >= 2 and croix(haut[-2], haut[-1], q) <= 0:
            haut.pop()
        haut.append(q)
    return bas[:-1] + haut[:-1]


def contour_paume(p: B5.Parametres = B5.PARAMS) -> list:
    """Contour de la paume sur la vue de la paume : enveloppe convexe, dans le plan (u, v), des sommets des pièces de
    l'os `main` dont le nom brut commence par `paume` (la plaque rigide de B5), au repos (l'os `main` est fixe)."""
    pts = []
    for x in B5.pieces("L", p):
        brut = x.nom.split("_sq_main_")[1][:-2] if "_sq_main_" in x.nom else x.nom
        if B5.os_de_piece(x) == "main" and brut.startswith("paume"):
            pts += [tuple(round(c, 9) for c in uvw(q)[:2]) for q in x.maillage.sommets]
    if not pts:
        raise ValueError("aucune pièce de paume sur l'os main")
    return _enveloppe(pts)


def distance_signee(q: tuple, poly: list) -> float:
    """Distance (cm) du point (u, v) au contour convexe `poly` : > 0 dehors, < 0 dedans."""
    def seg(a, b):
        ab = (b[0] - a[0], b[1] - a[1])
        t = max(0.0, min(1.0, ((q[0] - a[0]) * ab[0] + (q[1] - a[1]) * ab[1]) / (ab[0] ** 2 + ab[1] ** 2)))
        return ((q[0] - a[0] - t * ab[0]) ** 2 + (q[1] - a[1] - t * ab[1]) ** 2) ** 0.5
    n = len(poly)
    d = min(seg(poly[i], poly[(i + 1) % n]) for i in range(n))
    dedans = all((poly[(i + 1) % n][0] - poly[i][0]) * (q[1] - poly[i][1])
                 - (poly[(i + 1) % n][1] - poly[i][1]) * (q[0] - poly[i][0]) >= 0 for i in range(n))
    return -d if dedans else d

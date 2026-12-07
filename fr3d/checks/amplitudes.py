"""Contrôle : amplitudes mesurées d'un module d'articulation, et collisions au repos.

On fait tourner les pièces des os entraînés par un mouvement autour du centre du module, axe par
axe, et on cherche le premier angle où une pièce entraînée touche une pièce qui ne l'est pas.
Recherche par pas puis dichotomie : la butée est donnée à `precision_deg` près.

Les amplitudes sont MESURÉES, pas théoriques (FR3DV2-4 §5.4).

Un module peut régler la mesure par des attributs facultatifs :
- `ANGLE_MAX_DEG` (défaut 180) : au-delà, on déclare « libre » ; une épaule qui vise 180° doit chercher
  sa butée plus loin, sinon « libre jusqu'à 180° » passerait pour une butée propre ;
- `PAS_AMPLITUDE_DEG` (défaut 4) ; `PRECISION_AMPLITUDE_DEG` (lu par build.py, défaut 0,5).
Un mouvement peut entraîner plusieurs os (`Mouvement.os_mobiles`) : poignet à croisillon.
"""
from __future__ import annotations

from dataclasses import dataclass

from fr3d.checks.collisions import collision
from fr3d.conventions import nom_os

ANGLE_MAX = 180.0


@dataclass(frozen=True)
class Mesure:
    mouvement: str
    cible_deg: float
    butee_deg: float | None  # None : aucune butée jusqu'à l'angle maximal cherché
    angle_max_deg: float = ANGLE_MAX

    @property
    def atteint(self) -> bool:
        return self.butee_deg is None or self.butee_deg >= self.cible_deg

    def ligne(self) -> str:
        b = (f"butée à {self.butee_deg:.1f}°" if self.butee_deg is not None
             else f"libre jusqu'à {self.angle_max_deg:.0f}°")
        etat = "OK" if self.atteint else "ÉCART"
        return f"{self.mouvement:<18} cible {self.cible_deg:5.1f}°  {b:<22} {etat}"


def os_entraines(module, mouvement, cote) -> set[str]:
    c = cote if module.FICHE.bilateral else None
    noms = mouvement.os_mobiles or (module.FICHE.os_mobile,)
    return {nom_os(n, c) for n in noms}


def separer(module, cote, mouvement=None):
    """(fixes, mobiles) pour un mouvement (par défaut : l'os mobile de la fiche)."""
    if mouvement is None:
        mobiles_os = {nom_os(module.FICHE.os_mobile, cote if module.FICHE.bilateral else None)}
    else:
        mobiles_os = os_entraines(module, mouvement, cote)
    pieces = module.pieces(cote)
    fixes = [p for p in pieces if p.os not in mobiles_os]
    mobiles = [p for p in pieces if p.os in mobiles_os]
    return fixes, mobiles


def centre_de(module, mouvement, cote):
    """Centre de rotation d'un mouvement : `module.centre_mouvement(nom, cote)` si le module a plusieurs axes en
    série qui ne passent pas par le même point (cheville C3), sinon `module.centre(cote)`."""
    if hasattr(module, "centre_mouvement"):
        return module.centre_mouvement(mouvement.nom, cote)
    return module.centre(cote)


def _contact(fixes, mobiles, axe, angle, centre) -> bool:
    for m in mobiles:
        mm = m.maillage.tourne(axe, angle, centre)
        for f in fixes:
            if collision(mm, f.maillage):
                return True
    return False


def premier_contact(fixes, mobiles, axe, angle, centre) -> list[str]:
    """Les paires (mobile / fixe) qui se touchent à cet angle, triées par nom."""
    out = []
    for m in mobiles:
        mm = m.maillage.tourne(axe, angle, centre)
        out += [f"{m.nom} / {f.nom}" for f in fixes if collision(mm, f.maillage)]
    return sorted(out)


def collisions_repos(module, cote) -> list[str]:
    """Aucune pièce ne touche une pièce d'un AUTRE os au repos (toutes les paires d'os)."""
    pieces = module.pieces(cote)
    out = []
    for i, a in enumerate(pieces):
        for b in pieces[i + 1:]:
            if a.os != b.os and collision(a.maillage, b.maillage):
                out.append(f"collision au repos : {min(a.nom, b.nom)} / {max(a.nom, b.nom)}")
    return sorted(out)


def mesurer(module, cote: str, pas_deg: float | None = None, precision_deg: float = 0.5,
            seulement=None) -> list[Mesure]:
    """`seulement` : noms des mouvements à mesurer (tests) ; par défaut tous."""
    pas_deg = pas_deg or getattr(module, "PAS_AMPLITUDE_DEG", 4.0)
    angle_max = getattr(module, "ANGLE_MAX_DEG", ANGLE_MAX)
    out = []
    for mv in module.MOUVEMENTS:
        if seulement is not None and mv.nom not in seulement:
            continue
        c = centre_de(module, mv, cote)
        fixes, mobiles = separer(module, cote, mv)
        axe = mv.axe(cote)
        libre, butee = 0.0, None
        a = pas_deg
        while a <= angle_max + 1e-9:
            if _contact(fixes, mobiles, axe, a, c):
                butee = a
                break
            libre = a
            a += pas_deg
        if butee is not None:
            while butee - libre > precision_deg:
                milieu = (libre + butee) / 2.0
                if _contact(fixes, mobiles, axe, milieu, c):
                    butee = milieu
                else:
                    libre = milieu
            butee = round(libre, 3)  # dernier angle sans contact
        out.append(Mesure(mv.nom, mv.cible_deg, butee, angle_max))
    return out

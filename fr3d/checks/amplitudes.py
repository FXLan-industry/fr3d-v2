"""Contrôle : amplitudes mesurées d'un module d'articulation, et collisions au repos.

On fait tourner les pièces de l'os mobile autour du centre du module, axe par
axe, et on cherche le premier angle où une pièce mobile touche une pièce fixe.
Recherche par pas puis dichotomie : la butée est donnée à `precision_deg` près.

Les amplitudes sont MESURÉES, pas théoriques (FR3DV2-4 §5.4).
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
    butee_deg: float | None  # None : aucune butée jusqu'à ANGLE_MAX

    @property
    def atteint(self) -> bool:
        return self.butee_deg is None or self.butee_deg >= self.cible_deg

    def ligne(self) -> str:
        b = f"butée à {self.butee_deg:.1f}°" if self.butee_deg is not None else f"libre jusqu'à {ANGLE_MAX:.0f}°"
        etat = "OK" if self.atteint else "ÉCART"
        return f"{self.mouvement:<18} cible {self.cible_deg:5.1f}°  {b:<22} {etat}"


def _separer(module, cote):
    mobile = nom_os(module.FICHE.os_mobile, cote if module.FICHE.bilateral else None)
    pieces = module.pieces(cote)
    fixes = [p for p in pieces if p.os != mobile]
    mobiles = [p for p in pieces if p.os == mobile]
    return fixes, mobiles


def _contact(fixes, mobiles, axe, angle, centre) -> bool:
    for m in mobiles:
        mm = m.maillage.tourne(axe, angle, centre)
        for f in fixes:
            if collision(mm, f.maillage):
                return True
    return False


def collisions_repos(module, cote) -> list[str]:
    fixes, mobiles = _separer(module, cote)
    out = []
    for m in mobiles:
        for f in fixes:
            if collision(m.maillage, f.maillage):
                out.append(f"collision au repos : {m.nom} / {f.nom}")
    return sorted(out)


def mesurer(module, cote: str, pas_deg: float = 4.0, precision_deg: float = 0.5) -> list[Mesure]:
    fixes, mobiles = _separer(module, cote)
    c = module.centre(cote)
    out = []
    for mv in module.MOUVEMENTS:
        axe = mv.axe(cote)
        libre, butee = 0.0, None
        a = pas_deg
        while a <= ANGLE_MAX + 1e-9:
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
        out.append(Mesure(mv.nom, mv.cible_deg, butee))
    return out

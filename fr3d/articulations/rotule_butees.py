"""Rotule à butées : la vertèbre mécanique de la colonne (A1) et du cou (A4) — FR3DV2-4, colonne et cou.

Ce fichier n'est pas un module d'articulation (il n'a pas de FICHE) : c'est la géométrie commune d'UNE
liaison entre deux os empilés verticalement, réutilisée par chaque étage de A1 et de A4.

Principe. Une rotule porte les trois rotations ; quatre DOIGTS et un ERGOT les bornent, chacun sur sa surface :

- mâle, os du bas : la bille (`bille`), sur un col (`col_bille`) qui sort d'un PLATEAU (`plateau`, disque
  horizontal sous le centre) ; sur le plateau, deux PLOTS (`plot_gauche`, `plot_droit`) encadrent l'ergot ;
- femelle, os du haut : une coque sphérique creuse autour de la bille (`coque`), fond en haut, ouverte vers le
  bas, qui couvre plus d'une demi-sphère (`couverture_deg` > 90 : sa lèvre RETIENT la bille — emboîtement) ;
  au-dessus, une COURONNE (`couronne`) d'où pendent quatre doigts terminés par une sphère (`doigt_avant`,
  `doigt_arriere`, `doigt_gauche`, `doigt_droit` + `bout_*`) et l'ergot (`ergot`, devant l'axe, ou derrière si `ergot_arriere`).

Flexion (le haut part vers −Y) : le doigt avant descend vers le plateau ; extension : le doigt arrière ;
inclinaison d'un côté : le doigt de ce côté. Torsion : les doigts tournent à hauteur constante, sans rien
toucher ; l'ergot, plus loin de l'axe que les doigts, vient sur l'un des deux plots. Chaque surface de butée est
placée pour que le contact ait lieu à l'angle voulu, par une formule exacte :

- doigt à la distance a de l'axe, bout (sphère de rayon r_b) à la profondeur h sous le centre, plateau à la
  profondeur d : contact à θ quand a sin θ + h cos θ = d − r_b, donc h = (d − r_b − a sin θ) / cos θ ;
- ergot et plots à la distance a_p de l'axe, rayons r_e et r_p : contact quand la corde entre leurs axes vaut
  r_e + r_p, donc plot à l'azimut φ = θ + 2 asin((r_e + r_p) / (2 a_p)) de l'ergot.

Repère d'une liaison : centre O, Z en haut, regard −Y, +X = gauche ; aucun côté (pièces axiales, symétriques
par construction dans le plan X = 0, vérifié par le build).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from fr3d.mesh.maillage import Maillage, Vec, add, sub
from fr3d.mesh.primitives import calotte, cylindre, fleche_corde, oriente, sphere


@dataclass(frozen=True)
class Rotule:
    """Dimensions (cm) et butées (degrés) d'une liaison. Les butées sont les angles de contact construits."""
    rayon_bille: float
    jeu_radial: float
    epaisseur_coque: float
    couverture_deg: float        # couverture de la coque depuis son fond (haut) ; > 90 = emboîtement
    rayon_col: float             # col de la bille, à travers l'ouverture de la coque
    profondeur_plateau: float    # d : face haute du plateau sous le centre
    epaisseur_plateau: float
    rayon_doigts: float          # a : distance des doigts à l'axe
    rayon_doigt: float           # tige d'un doigt
    rayon_bout: float            # sphère au bout d'un doigt
    rayon_plots: float           # a_p : distance de l'ergot et des plots à l'axe
    rayon_ergot: float
    rayon_plot: float
    butee_flexion_deg: float
    butee_extension_deg: float
    butee_inclinaison_deg: float     # de chaque côté
    butee_torsion_deg: float         # de chaque côté
    jeu_couronne: float = 0.15       # coque -> couronne
    epaisseur_couronne: float = 0.35
    marge_ergot: float = 0.15        # garde de l'ergot au plateau, 1° au-delà de la butée qui le fait descendre
    ergot_arriere: bool = False      # ergot et plots derrière l'axe (libère l'avant) ; sinon devant
    segments: int = 32

    @property
    def r_int(self) -> float:
        return self.rayon_bille + self.jeu_radial

    @property
    def r_ext(self) -> float:
        return self.r_int + self.epaisseur_coque

    def profondeur_bout(self, butee_deg: float) -> float:
        """h : profondeur du centre de la sphère d'un doigt sous le centre, pour un contact à `butee_deg`."""
        t = math.radians(butee_deg)
        return (self.profondeur_plateau - self.rayon_bout - self.rayon_doigts * math.sin(t)) / math.cos(t)

    @property
    def sens_ergot(self) -> float:
        """-1 : ergot devant (−Y) ; +1 : derrière (+Y)."""
        return 1.0 if self.ergot_arriere else -1.0

    @property
    def profondeur_ergot(self) -> float:
        """Bout de l'ergot : son arête extérieure reste à `marge_ergot` du plateau quand son côté descend (flexion
        si l'ergot est devant, extension s'il est derrière), 1° au-delà de la butée."""
        t = math.radians((self.butee_extension_deg if self.ergot_arriere else self.butee_flexion_deg) + 1.0)
        return (self.profondeur_plateau - self.marge_ergot - (self.rayon_plots + self.rayon_ergot) * math.sin(t)) / math.cos(t)

    @property
    def azimut_plots_deg(self) -> float:
        """φ : azimut des plots de part et d'autre de l'ergot (depuis l'avant)."""
        return self.butee_torsion_deg + 2.0 * math.degrees(math.asin((self.rayon_ergot + self.rayon_plot) / (2.0 * self.rayon_plots)))

    @property
    def z_couronne(self) -> tuple[float, float]:
        z0 = self.r_ext + self.jeu_couronne
        return z0, z0 + self.epaisseur_couronne

    @property
    def z_haut_plots(self) -> float:
        """Haut des plots : 0,4 cm au-dessus du bout de l'ergot (prise), toujours sous la couronne."""
        return -self.profondeur_ergot + 0.4

    def ouverture_libre_deg(self) -> float:
        """Inclinaison maximale avant que la lèvre de la coque touche le col (demi-ouverture − angle du col)."""
        return (180.0 - self.couverture_deg) - math.degrees(math.asin(self.rayon_col / self.r_int))

    def positions_plots(self) -> dict[str, tuple[float, float]]:
        """(x, y) des plots, relatifs à l'axe, de part et d'autre de l'ergot. `plot_gauche` arrête la rotation
        gauche (autour de +Z) : devant l'axe il est du côté +X, derrière l'axe du côté −X."""
        f = math.radians(self.azimut_plots_deg)
        s = self.sens_ergot
        x, y = self.rayon_plots * math.sin(f), s * self.rayon_plots * math.cos(f)
        return {"plot_gauche": (-s * x, y), "plot_droit": (s * x, y)}

    def disque(self, points: list[tuple[float, float, float]], sens: float = -1.0) -> tuple[float, float]:
        """(décalage, rayon) du plus petit disque centré sur le plan médian qui couvre des cercles (x, y, r) ; le
        centre est à y = sens x décalage (sens −1 : vers l'avant) ; décalage cherché par pas de 0,01 cm (clé
        stable : le plus petit rayon, puis le plus petit décalage)."""
        best = None
        for k in range(0, 301):
            off = k * 0.01
            R = max(math.hypot(x, y - sens * off) + r for x, y, r in points)
            if best is None or R < best[1] - 1e-12:
                best = (off, R)
        return best

    def disque_plateau(self) -> tuple[float, float]:
        a, rb = self.rayon_doigts, self.rayon_bout + 0.1
        pts = [(0.0, a, rb), (a, 0.0, rb), (-a, 0.0, rb), (0.0, -a, rb)]
        pts += [(x, y, self.rayon_plot + 0.05) for x, y in self.positions_plots().values()]
        return self.disque(pts, self.sens_ergot)

    def disque_couronne(self) -> tuple[float, float]:
        a, r = self.rayon_doigts, self.rayon_doigt + 0.05
        return self.disque([(0.0, a, r), (a, 0.0, r), (-a, 0.0, r), (0.0, -a, r),
                            (0.0, self.sens_ergot * self.rayon_plots, self.rayon_ergot + 0.05)], self.sens_ergot)


DOIGTS = {  # nom -> (direction (x, y) depuis l'axe, mouvement qui l'amène sur le plateau)
    "avant": ((0.0, -1.0), "flexion"),
    "arriere": ((0.0, 1.0), "extension"),
    "gauche": ((1.0, 0.0), "inclinaison"),
    "droit": ((-1.0, 0.0), "inclinaison"),
}


def butee_de(p: Rotule, mouvement: str) -> float:
    return {"flexion": p.butee_flexion_deg, "extension": p.butee_extension_deg,
            "inclinaison": p.butee_inclinaison_deg}[mouvement]


def pieces_bas(p: Rotule, O: Vec) -> list[tuple[str, Maillage]]:
    """Pièces de l'os du bas (mâle) : bille, col, plateau, plots. Repère monde, centre O."""
    d, e = p.profondeur_plateau, p.epaisseur_plateau
    off, R = p.disque_plateau()
    out = [("bille", sphere(p.rayon_bille, 2 * p.segments, p.segments).translate(O)),
           ("col_bille", cylindre(p.rayon_col, -d - e / 2, 0.0, p.segments // 2).translate(O)),
           ("plateau", cylindre(R, -d - e, -d, 2 * p.segments).translate(add(O, (0.0, p.sens_ergot * off, 0.0))))]
    for nom, (x, y) in sorted(p.positions_plots().items()):
        out.append((nom, cylindre(p.rayon_plot, -d - e / 2, p.z_haut_plots, p.segments // 2).translate(add(O, (x, y, 0.0)))))
    return out


def pieces_haut(p: Rotule, O: Vec) -> list[tuple[str, Maillage]]:
    """Pièces de l'os du haut (femelle) : coque, couronne, doigts et leurs bouts, ergot. Repère monde, centre O."""
    z0, z1 = p.z_couronne
    off, R = p.disque_couronne()
    coque = calotte(p.r_int, p.r_ext, p.couverture_deg, p.segments, max(12, int(p.couverture_deg / 5)))
    out = [("coque", oriente(coque, (0.0, 0.0, -1.0), O)),   # fond en haut, ouverte vers le bas
           ("couronne", cylindre(R, z0, z1, 2 * p.segments).translate(add(O, (0.0, p.sens_ergot * off, 0.0))))]
    for nom, ((ux, uy), mv) in sorted(DOIGTS.items()):
        h = p.profondeur_bout(butee_de(p, mv))
        base = add(O, (ux * p.rayon_doigts, uy * p.rayon_doigts, 0.0))
        out.append((f"doigt_{nom}", cylindre(p.rayon_doigt, -h, z0 + p.epaisseur_couronne / 2, p.segments // 2).translate(base)))
        out.append((f"bout_{nom}", sphere(p.rayon_bout, p.segments, p.segments // 2).translate(add(base, (0.0, 0.0, -h)))))
    out.append(("ergot", cylindre(p.rayon_ergot, -p.profondeur_ergot, z0 + p.epaisseur_couronne / 2, p.segments // 2)
                .translate(add(O, (0.0, p.sens_ergot * p.rayon_plots, 0.0)))))
    return out


def colonne_entre(a: Vec, b: Vec, rayon: float, segments: int = 16) -> Maillage:
    """Cylindre plein de a à b (une membrure, ou une équerre oblique entre deux axes)."""
    v = sub(b, a)
    L = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2)
    return oriente(cylindre(rayon, 0.0, L, segments), v, a)


def controles(p: Rotule, nom: str) -> list[str]:
    """Contrôles propres d'une liaison : jeux, emboîtement, butées constructibles, aucune pièce en conflit."""
    err = []
    fl = fleche_corde(p.rayon_bille, 2 * p.segments) + fleche_corde(p.r_int, p.segments)
    if p.jeu_radial <= 2.0 * fl:
        err.append(f"{nom} : jeu bille / coque {p.jeu_radial} cm <= 2 x flèche de corde ({2 * fl:.5f} cm)")
    if p.couverture_deg <= 90.0:
        err.append(f"{nom} : coque d'au plus une demi-sphère, la bille n'est pas retenue")
    inclinaison_max = max(p.butee_flexion_deg, p.butee_extension_deg, p.butee_inclinaison_deg) + 1.0
    if p.ouverture_libre_deg() <= inclinaison_max:
        err.append(f"{nom} : la lèvre de la coque touche le col à {p.ouverture_libre_deg():.1f}° (< {inclinaison_max}°)")
    for mv in ("flexion", "extension", "inclinaison"):
        t = butee_de(p, mv)
        h = p.profondeur_bout(t)
        if h <= 0.0 or p.profondeur_plateau - p.rayon_bout - h <= 0.0:
            err.append(f"{nom} : doigt de {mv} impossible (profondeur {h:.3f} cm)")
        # à la butée, le bout du doigt s'est rapproché de l'axe : il ne doit pas toucher le col de la bille avant
        rentre = p.rayon_doigts * math.cos(math.radians(t + 1.0)) - h * math.sin(math.radians(t + 1.0))
        if rentre - p.rayon_bout <= p.rayon_col + 0.05:
            err.append(f"{nom} : en {mv}, le bout du doigt arrive à {rentre - p.rayon_bout:.3f} cm de l'axe, "
                       f"sur le col de la bille (rayon {p.rayon_col})")
    if p.rayon_doigts - p.rayon_doigt <= p.r_ext:
        err.append(f"{nom} : doigts dans la coque")
    if p.rayon_doigts - p.rayon_bout <= p.rayon_bille:
        err.append(f"{nom} : bout de doigt sur la bille")
    if p.rayon_plots - p.rayon_plot <= p.rayon_doigts + p.rayon_bout:
        err.append(f"{nom} : plots sur le cercle des doigts")
    if p.profondeur_ergot <= 0.0 or p.z_haut_plots >= p.z_couronne[0] - 1.0:
        err.append(f"{nom} : ergot / plots mal placés (ergot {p.profondeur_ergot:.3f}, plots {p.z_haut_plots:.3f})")
    if p.azimut_plots_deg >= 90.0:
        err.append(f"{nom} : plots au-delà des doigts latéraux ({p.azimut_plots_deg:.1f}°)")
    return err

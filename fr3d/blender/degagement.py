"""Dégagement étendu, côté Blender (FR3DV2-4 étape 8, PR B) : une articulation parcourt sa COURSE ENTIÈRE, et à chaque
échantillon la distance minimale entre ce qu'elle porte et chaque cible est mesurée avec ses DEUX POINTS TÉMOINS.

Ce que ce module écrit, par cible (une entrée brute de la section `degagement` de mesures_a1_a4.json et
mesures_b2_b4.json ; la mise en table et les champs déduits sont dans fr3d/checks/degagement.py, en Python pur) :

- la course : les angles échantillonnés (0 -> butée, `N_PAS` intervalles égaux), la distance à chacun ; le minimum, son
  angle, et s'il tombe AVANT la butée (« au milieu de la course ») ;
- au minimum : la paire de pièces, les deux points témoins et la normale de contact (du témoin mobile vers le témoin
  fixe), chacun dans le REPÈRE DE SON OS AU REPOS : la pose de l'os est défaite (le point est ramené là où il est quand
  l'os est au repos, en repère squelette) — c'est le repère où une coque fixée à cet os est dessinée ;
- l'axe du mouvement (centre, direction) dans le repère de l'os mobile au repos, et, pour chaque témoin, la
  COUVERTURE de sa pièce autour de cet axe (degrés de tour qu'occupe la pièce dans la tranche de ± `DEMI_TRANCHE_CM`
  autour du témoin) : quand la pièce EXTÉRIEURE fait le tour de l'axe, la marge est radiale (règle et seuils :
  fr3d.checks.degagement.REGLE_NATURE).

La distance est celle de `fr3d.blender.scene_epaule_poignet.distance` (mêmes paires, mêmes départages).
"""
from __future__ import annotations

import math

import numpy as np

from fr3d.blender import scene_epaule_poignet as sep
from fr3d.checks import degagement as cd

N_PAS = 10
DEMI_TRANCHE_CM = 1.0


def _local(X: np.ndarray, p) -> np.ndarray:
    return X[:3, :3].T @ (np.asarray(p, float) - X[:3, 3])


def couverture_deg(co_local: np.ndarray, centre, axe, z0: float, demi: float = DEMI_TRANCHE_CM) -> float:
    """Degrés de tour occupés autour de l'axe (centre, axe) par les sommets dont la cote axiale est à ± demi de z0 :
    360 moins le plus grand secteur vide."""
    a = np.asarray(axe, float)
    a = a / np.linalg.norm(a)
    r = co_local - np.asarray(centre, float)
    z = r @ a
    sel = np.abs(z - z0) <= demi
    if int(sel.sum()) < 3:
        return 0.0
    perp = r[sel] - np.outer(z[sel], a)
    e1 = np.cross(a, (1.0, 0.0, 0.0) if abs(a[0]) < 0.9 else (0.0, 1.0, 0.0))
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(a, e1)
    ang = np.sort(np.degrees(np.arctan2(perp @ e2, perp @ e1)))
    ecarts = np.diff(np.concatenate([ang, [ang[0] + 360.0]]))
    return round(float(360.0 - ecarts.max()), 1)


def v(x, n=4):
    return None if x is None else [round(float(t), n) for t in x]


def mesurer_course(poseur, echantillons, cibles: dict, axe_repos) -> dict:
    """poseur(k) -> {nom: (Solide, X)} : la pose de l'échantillon k (X = matrice de pose de l'os de la pièce, sans sa
    base) ; echantillons : [(k, angle affiché en °)], le dernier = la butée ; cibles : {cible: (pred_mobile,
    pred_fixe)} sur l'élément ; axe_repos(point_local_mobile) -> (centre, direction) de l'axe du mouvement dans le
    repère de l'os mobile au repos. Renvoie {cible: entrée brute}."""
    courses = {k: [] for k in cibles}
    meilleur = {k: None for k in cibles}
    fin = {}
    for i, (k, angle) in enumerate(echantillons):
        pose = poseur(k)
        sol = {n: s for n, (s, _) in pose.items()}
        for cible, (pm, pf) in cibles.items():
            A = [s for s in sol.values() if pm(s.el)]
            B = [s for s in sol.values() if pf(s.el)]
            r = sep.distance_temoins(A, B) if A and B else {"cm": None, "paire": None, "a": None, "b": None}
            courses[cible].append(r["cm"])
            cle = math.inf if r["cm"] is None else r["cm"]
            if meilleur[cible] is None or cle < meilleur[cible][0]:
                meilleur[cible] = (cle, i, angle, r, {n: X for n, (_, X) in pose.items()
                                                      if r["a"] is not None and n in (r["a"][0].el.nom, r["b"][0].el.nom)})
            if i == len(echantillons) - 1:
                fin[cible] = {"cm": r["cm"], "paire": r["paire"]}
    out = {}
    for cible in cibles:
        cle, i, angle, r, Xs = meilleur[cible]
        e = {"cible": cible, "cm": r["cm"], "paire": r["paire"], "angle_du_min_deg": angle,
             "au_milieu_de_course": bool(i < len(echantillons) - 1 and r["cm"] is not None
                                         and fin[cible]["cm"] is not None and r["cm"] < fin[cible]["cm"] - 1e-4),
             "course": {"angles_deg": [a for _, a in echantillons], "cm": courses[cible]},
             "a_la_butee": fin[cible], "temoins": None, "normale_monde": None, "axe_repos": None}
        if r["a"] is not None and r["a"][1] is not None:
            (sa, pa), (sb, pb) = r["a"], r["b"]
            pa, pb = np.asarray(pa, float), np.asarray(pb, float)
            n = pb - pa
            n = n / np.linalg.norm(n)
            Xa, Xb = Xs[sa.el.nom], Xs[sb.el.nom]
            la, lb = _local(Xa, pa), _local(Xb, pb)
            O, ax = axe_repos(la)
            ax = np.asarray(ax, float) / np.linalg.norm(ax)
            # les deux pièces, dans le repère de l'os mobile au repos (celui de l'axe)
            Xi = np.linalg.inv(Xa)
            co_a = sa.co @ Xi[:3, :3].T + Xi[:3, 3]
            co_b = sb.co @ Xi[:3, :3].T + Xi[:3, 3]
            pb_dans_a = Xi[:3, :3] @ pb + Xi[:3, 3]
            e["temoins"] = [
                {"role": "mobile", "piece": sa.el.nom, "os": cd.os_de_piece(sa.el.nom), "point_local": v(la),
                 "normale_local": v(Xa[:3, :3].T @ n, 5),
                 "couverture_axe_deg": couverture_deg(co_a, O, ax, float((la - np.asarray(O)) @ ax))},
                {"role": "fixe", "piece": sb.el.nom, "os": cd.os_de_piece(sb.el.nom), "point_local": v(lb),
                 "normale_local": v(Xb[:3, :3].T @ (-n), 5),
                 "couverture_axe_deg": couverture_deg(co_b, O, ax, float((pb_dans_a - np.asarray(O)) @ ax))}]
            e["normale_monde"] = v(n, 5)
            e["points_monde"] = [v(pa), v(pb)]
            # la normale dans le repère de l'os mobile, projetée sur l'axe : |n . axe| (sert à la nature de la marge)
            e["axe_repos"] = {"centre": v(O), "direction": v(ax, 5),
                              "normale_sur_axe": round(abs(float((Xa[:3, :3].T @ n) @ ax)), 5)}
        out[cible] = e
    return out


def echantillons(butee: float, n: int = N_PAS) -> list[tuple[float, float]]:
    """[(facteur, angle affiché)] : 0 -> butée en n intervalles égaux (facteur 0..1)."""
    return [(k / n, round(butee * k / n, 3)) for k in range(n + 1)]

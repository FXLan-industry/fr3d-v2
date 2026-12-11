"""FR3DV2-27 — mesures avant tout dessin de l'arche palmaire (docs/FR3DV2-27-arche-palmaire-methode.md § 2.6, § 7).

    python -m fr3d.checks.mesure_arche m0 [--processus N]   # ligne de base : annulaire, auriculaire, B5 tel quel
    python -m fr3d.checks.mesure_arche m1 [--processus N]   # majeur et index, même solveur, lecture
    python -m fr3d.checks.mesure_arche m2 [--processus N]   # arche virtuelle : obliquité × angle, 4 inconnues
    python -m fr3d.checks.mesure_arche m3 [--processus N]   # collisions de l'arche virtuelle (lit l'artefact de M2)
    python -m fr3d.checks.mesure_arche butees               # butée d'arche requise, lue du domaine réduit (lit M2)
    python -m fr3d.checks.mesure_arche combinee [--processus N]  # § 12 : arche β 90° bornée à Buffi 2013, marge comprise

MESURES SEULES. Rien n'est modifié dans B5 : ni pièce, ni paramètre, ni butée, ni marqueur. Le solveur est celui du
code (`cm.resoudre_opposition`, marge CMC 5°, 24 départs, `_affiner_face`), appelé tel quel.

L'arche VIRTUELLE (M2, M3) vit dans ce script seulement : une rotation rigide d'angle `a` autour d'un axe passant par le
centre de CMC du doigt visé est composée APRÈS la transformation de chaque os de la chaîne du doigt (`<d>_p1` … `<d>_p3`)
— le métacarpien emporte tout le doigt, qui garde ses charnières dans son propre repère. Elle est installée dans le
processus par `installer_arche` (remplacement de `B5.transformations` par une enveloppe), jamais dans le module.

Repère de la paume (§ 1.1) : u vers les doigts, v côté cubital, w palmaire ; (u, v, w) est indirect (u × v = −w).
Axe d'arche d'obliquité β (dans le plan de la paume) : `cos β · v − sin β · u`. β = 0 : l'axe des charnières des
doigts (+v) — la flexion de CMC amène la tête du métacarpien vers +w (paume), dans le plan du doigt. β > 0 : le plan
de flexion du métacarpien s'incline, et la tête gagne en plus une composante vers −v (vers le pouce), au second ordre
(sin β cos β (1 − cos a)) ; l'axe de flexion du doigt (+v, emporté) tourne vers le pouce. Le signe est vérifié par
`controle_signe_obliquite` (écrit dans l'artefact).

Centres de CMC candidats : `buchholz` — base du métacarpien de Buchholz (u = u_mcp − L_mc, v = v_doigt, w = 0) ;
`barre` — début de la barre `<d>_mc` de B5 (u = fin de plaque − 0,3, v = v_doigt, w = 0).
"""
from __future__ import annotations

import json
import math
import sys
import time
from multiprocessing import Pool
from pathlib import Path

from fr3d.articulations import b5_main as B5
from fr3d.checks import main as cm
from fr3d.conventions import nom_os
from fr3d.mesh.maillage import add, dot, norm, scale, sub

RACINE = Path(__file__).resolve().parents[2]
SORTIES = {k: RACINE / f"fr3d/articulations/mesures_arche_{k}.json" for k in ("m0", "m1", "m2", "m3", "butees",
                                                                                   "combinee")}
LONGUEURS = (0.9, 1.0, 1.1)
# β de −10° (contrôle du sens) à 90° (axe le long de −u : rotation axiale pure du métacarpien), au pas de 10°
OBLIQUITES_DEG = tuple(float(b) for b in range(-10, 91, 10))
ARCHE_MAX_DEG = 45                       # lecture : grille 0 … 45°, pas de 1° (le pas de la grille A₀, FR3DV2-26 § 10.10)
CENTRES = ("buchholz", "barre")
TOL_BORNE_DEG = 1e-3
DOC = "docs/FR3DV2-27-arche-palmaire-methode.md"


# ------------------------------------------------------------------------------------------------ arche virtuelle
def centre_cmc(doigt: str, quel: str, p: B5.Parametres = B5.PARAMS) -> tuple:
    """(u, v, w) du centre de CMC candidat du doigt."""
    if quel == "buchholz":
        return (B5.u_mcp(doigt, p) - p.longueurs(doigt)[0], B5.v_doigt(doigt, p), 0.0)
    if quel == "barre":
        fin = min(B5.u_mcp(d, p) for d in B5.DOIGTS) - p.charniere.distance_pont
        return (fin - 0.3, B5.v_doigt(doigt, p), 0.0)
    raise ValueError(quel)


def axe_arche(beta_deg: float) -> tuple:
    b = math.radians(beta_deg)
    return B5.direction((-math.sin(b), math.cos(b), 0.0))


def rigide_arche(doigt: str, beta_deg: float, a_deg: float, centre: str, p: B5.Parametres = B5.PARAMS):
    return B5.rot(B5.local(centre_cmc(doigt, centre, p)), axe_arche(beta_deg), a_deg)


_ORIGINAL = B5.transformations
_ARCHE: dict = {}


def _transformations_arche(pose=None, p: B5.Parametres = B5.PARAMS, cote: str = "L") -> dict:
    out = _ORIGINAL(pose, p, cote)
    if _ARCHE:
        R = rigide_arche(_ARCHE["doigt"], _ARCHE["beta"], _ARCHE["a"], _ARCHE["centre"], p)
        if cote == "R":
            R = R.miroir()
        for k in B5.os_du_rayon(_ARCHE["doigt"]):   # FR3DV2-27 § 28.2 : l'os de MC5 compris
            out[k] = R.apres(out[k])
    return out


def installer_arche(doigt: str | None = None, beta: float = 0.0, a: float = 0.0, centre: str = "buchholz"):
    """Dans CE processus seulement : B5.transformations devient l'enveloppe (arche posée sur le doigt visé)."""
    B5.transformations = _transformations_arche
    _ARCHE.clear()
    if doigt is not None:
        _ARCHE.update(doigt=doigt, beta=beta, a=a, centre=centre)


def controle_signe_obliquite() -> dict:
    """La tête du métacarpien de l'auriculaire (MCP) déplacée par l'arche à 20° : composantes (u, v, w), pour β = 0 et
    β = 30° — w > 0 (vers la paume) dans les deux cas ; v < 0 (vers le pouce) seulement pour β > 0."""
    r = B5.repere()
    out = {}
    for beta in (0.0, 30.0):
        R = rigide_arche("auriculaire", beta, 20.0, "buchholz")
        m = B5.centres_doigt("auriculaire")["mcp"]
        dlt = sub(R.point(m), m)
        out[f"beta_{beta:g}"] = {k: round(dot(dlt, r[k]), 4) for k in ("u", "v", "w")}
    return out


# ------------------------------------------------------------------------------------------------ diagnostic § 1.1
def diagnostic(s: dict, p: B5.Parametres) -> dict:
    """Résidu en vecteur dans le repère de la paume (centre du pouce − point-cible : le déplacement qui manque au bout
    du doigt visé), bornes actives (domaine réduit de 5° pour la CMC), contrôle complet, marges CMC anatomiques."""
    d = s["doigt"]
    x = (s["t_index_deg"], s["cmc_flexion_deg"], s["cmc_abduction_deg"], s["flexion_pouce_deg"])
    res = cm._residu(x, "L", p, d)
    r = B5.repere()
    bornes = cm.bornes_pince(p, cm.MARGE_BUTEES_CMC_DEG)
    noms = ("t_doigt", "cmc_flexion", "cmc_abduction", "flexion_pouce")
    actives = []
    for nom, xi, (lo, hi) in zip(noms, x, bornes):
        if xi <= lo + TOL_BORNE_DEG:
            actives.append(f"{nom} = {xi:g}° (borne basse {lo:g}°)")
        elif xi >= hi - TOL_BORNE_DEG:
            actives.append(f"{nom} = {xi:g}° (borne haute {hi:g}°)")
    return {"residu_vecteur_uvw_cm": {k: round(dot(res, r[k]), 4) for k in ("u", "v", "w")},
            "bornes_actives": actives,
            "bornes_recherche_deg": {n: [round(b[0], 4), round(b[1], 4)] for n, b in zip(noms, bornes)},
            "marges_cmc_deg": cm.marges_cmc(s, p)}


def _longueur(k: float) -> B5.Parametres:
    return B5.avec_longueur(B5.PARAMS.longueur_main * k)


def tache_base(arg):
    """M0 / M1 : une opposition (ou la pince), B5 tel quel."""
    doigt, k = arg
    installer_arche(None)
    p = _longueur(k)
    t0 = time.time()
    s = cm.resoudre_opposition(doigt, "L", p) if doigt != "index" else cm.resoudre_pince("L", p)
    s["duree_s"] = round(time.time() - t0, 1)
    s.update(diagnostic(s, p))
    s["controle"] = cm.controle_opposition(s, p)
    return (doigt, f"x{k}"), s


def conforme_sans_interpenetration(s: dict, p: B5.Parametres) -> list[str]:
    """Le contrat de `controle_opposition` moins l'interpénétration (rapportée à part, M3) : exacte, face à face < 90°,
    angles du pouce et du doigt dans `domaines`. L'angle d'arche n'a pas encore de butée : il est la variable lue."""
    e = []
    if not s["exacte"]:
        e.append(f"non atteinte (résidu {s['residu_cm']} cm)")
    if s["face_a_face_deg"] >= cm.FACE_A_FACE_MAX_DEG:
        e.append(f"par le côté (face à face {s['face_a_face_deg']}°)")
    if s["exacte"]:
        e += [x for x in cm.controle_pince_dans_butees(s, p) if not x.startswith("pince non atteinte")]
    return e


def tache_m2(arg):
    """M2 : une série (doigt, longueur, centre, obliquité), l'angle d'arche de 0 à ARCHE_MAX_DEG au pas de 1°."""
    doigt, k, centre, beta = arg
    p = _longueur(k)
    serie = []
    t0 = time.time()
    for a in range(0, ARCHE_MAX_DEG + 1):
        installer_arche(doigt, beta, float(a), centre)
        s = cm.resoudre_opposition(doigt, "L", p)
        e = conforme_sans_interpenetration(s, p)
        serie.append({"a_deg": a, "conforme_hors_interpenetration": not e, "manquements": e,
                      "residu_cm": s["residu_cm"], "face_a_face_deg": s["face_a_face_deg"],
                      "t_doigt_deg": s["t_index_deg"], "cmc_flexion_deg": s["cmc_flexion_deg"],
                      "cmc_abduction_deg": s["cmc_abduction_deg"], "flexion_pouce_deg": s["flexion_pouce_deg"],
                      "residu_vecteur_uvw_cm": diagnostic(s, p)["residu_vecteur_uvw_cm"]})
    installer_arche(None)
    ok = [x["a_deg"] for x in serie if x["conforme_hors_interpenetration"]]
    return (doigt, f"x{k}", centre, f"{beta:g}"), {
        "plus_petit_angle_conforme_deg": ok[0] if ok else None,
        "conforme_jusqu_a_45_sans_trou": (ok == list(range(ok[0], ARCHE_MAX_DEG + 1))) if ok else None,
        "duree_s": round(time.time() - t0, 1), "serie": serie}


# ------------------------------------------------------------------------------------------------ butée requise (§ 7.6)
def butee_requise(doigt: str, angles_conformes: list) -> int | None:
    """La plus petite butée d'arche (grille de 1°) dont le domaine de RECHERCHE (`cm.bornes_arche`, réduit de la marge
    de la décision 2) contient un angle conforme de la série. La marge vient du domaine, pas d'un + 5° à la main.
    None : aucun angle conforme jusqu'à ARCHE_MAX_DEG. § 13.1 : une butée sous la marge n'a pas de domaine de
    recherche (`cm.bornes_arche` lève ValueError) — la grille commence à la marge."""
    for b in range(int(math.ceil(cm.MARGE_BUTEES_ARCHE_DEG)), ARCHE_MAX_DEG + int(math.ceil(cm.MARGE_BUTEES_ARCHE_DEG)) + 1):
        lo, hi = cm.bornes_arche({doigt: float(b)})[doigt]
        if any(lo <= a <= hi for a in angles_conformes):
            return b
    return None


def butees_requises(m2: dict) -> dict:
    """Pour chaque (doigt, centre, β) de l'artefact de M2 : la butée requise à chaque longueur, puis celle qui tient
    aux trois (la plus grande ; None si une longueur n'a aucun angle conforme)."""
    out = {}
    for d, par_k in m2["resultats"].items():
        for k, par_c in par_k.items():
            for c, par_b in par_c.items():
                for b, r in par_b.items():
                    ok = [x["a_deg"] for x in r["serie"] if x["conforme_hors_interpenetration"]]
                    out.setdefault(d, {}).setdefault(c, {}).setdefault(b, {"par_longueur": {}})["par_longueur"][k] = {
                        "plus_petit_angle_conforme_deg": r["plus_petit_angle_conforme_deg"],
                        "angles_conformes_deg": ok, "butee_requise_deg": butee_requise(d, ok)}
    for d in out:
        for c in out[d]:
            for b, x in out[d][c].items():
                v = [y["butee_requise_deg"] for y in x["par_longueur"].values()]
                x["butee_requise_deg"] = None if None in v else max(v)
    return out


# ------------------------------------------------------------------------------------------------ M3 : collisions
def _pieces_posees_arche(doigt, beta, a, centre, pose, p):
    """Pièces de la main gauche posées avec l'arche virtuelle : la chaîne du doigt (via l'enveloppe) ET les pièces de
    l'os `main` qui appartiennent au rayon du doigt (barre `<d>_mc`, femelles de la MCP `<d>_mcp_*`), emportées par la
    même rotation et rangées sur un os virtuel `<d>_mc_arche` (pour que le contrôle les confronte à `main`)."""
    installer_arche(doigt, beta, a, centre)
    T = B5.transformations(pose, p, "L")
    R = rigide_arche(doigt, beta, a, centre, p)
    os_v = f"{doigt}_mc_arche"
    out = []
    for x in B5.pieces("L", p):
        o = B5.os_de_piece(x)
        brut = x.nom.split("_sq_main_")[1][:-2] if "_sq_main_" in x.nom else x.nom
        if o == "main" and (brut == f"{doigt}_mc" or brut.startswith(f"{doigt}_mcp_")):
            out.append((x.nom, os_v, R.maillage(x.maillage)))
        else:
            out.append((x.nom, x.os, T[o].maillage(x.maillage)))
    installer_arche(None)
    return out


def interpenetrations_arche(posees, doigt) -> list[str]:
    """`cm.interpenetrations` avec une exclusion de plus : l'os virtuel et la p1 du doigt (ils partagent l'axe MCP)."""
    os_v, p1 = f"{doigt}_mc_arche", nom_os(f"{doigt}_p1", "L")
    excl = {tuple(sorted(e)) for e in cm.exclusions("L")} | {tuple(sorted((os_v, p1)))}
    boites = [(n, o, m, m.boite()) for n, o, m in posees]
    out = []
    for i, (na, oa, ma, ba) in enumerate(boites):
        for nb, ob, mb, bb in boites[i + 1:]:
            if oa == ob or tuple(sorted((oa, ob))) in excl:
                continue
            if any(ba[1][q] < bb[0][q] or bb[1][q] < ba[0][q] for q in range(3)):
                continue
            if cm.collision(ma, mb):
                out.append(f"{min(na, nb)} / {max(na, nb)}")
    return sorted(out)


def _mobiles(posees, doigt):
    os_v = f"{doigt}_mc_arche"
    ch = {nom_os(x, "L") for x in B5.os_du_rayon(doigt)} | {os_v}
    return {n for n, o, _ in posees if o in ch}


def tache_m3_balayage(arg):
    """Doigt au repos (t = 0, pouce au neutre) : l'arche de 0 à 45°, au pas de 1° ; à chaque angle, les paires en
    interpénétration qui font intervenir une pièce emportée par l'arche. Première apparition de chaque paire."""
    doigt, centre, beta = arg
    p = B5.PARAMS
    premiere = {}
    presents = {}
    base = None
    for a in range(0, ARCHE_MAX_DEG + 1):
        posees = _pieces_posees_arche(doigt, beta, float(a), centre, None, p)
        mob = _mobiles(posees, doigt)
        paires = [x for x in interpenetrations_arche(posees, doigt) if any(m in mob for m in x.split(" / "))]
        if a == 0:
            base = paires
        for x in paires:
            premiere.setdefault(x, a)
            presents.setdefault(x, []).append(a)
    # FR3DV2-27 M3 (reprise) : les angles où chaque paire est en interpénétration, pas seulement le premier — une paire
    # présente à 0° (barre / plaque, aujourd'hui sur le même os) peut disparaître, une autre peut n'exister qu'un temps
    return (doigt, centre, f"{beta:g}"), {"au_repos_a_0": base,
                                          "premiere_apparition_deg": dict(sorted(premiere.items(), key=lambda kv: kv[1])),
                                          "angles_en_interpenetration_deg": dict(sorted(presents.items()))}


def tache_m3_pose(arg):
    """À la pose d'opposition du plus petit angle conforme de M2 : toutes les interpénétrations (pièces posées)."""
    doigt, k, centre, beta, a, x = arg
    p = _longueur(k)
    pose = {"doigts": {doigt: x["t_doigt_deg"]},
            "pouce": {"cmc_flexion": x["cmc_flexion_deg"], "cmc_abduction": x["cmc_abduction_deg"],
                      "flexion": x["flexion_pouce_deg"]}}
    posees = _pieces_posees_arche(doigt, beta, float(a), centre, pose, p)
    mob = _mobiles(posees, doigt)
    tout = interpenetrations_arche(posees, doigt)
    return (doigt, f"x{k}", centre, f"{beta:g}"), {
        "a_deg": a, "interpenetrations": tout,
        "avec_piece_de_l_arche": [x for x in tout if any(m in mob for m in x.split(" / "))]}


# ------------------------------------------------------------------------------------------------ mesure combinée (§ 12)
# FR3DV2-27 § 12 : l'arche à son MAXIMUM LÉGITIME. β = 90° (rotation du métacarpien autour de son grand axe, le seul axe
# de la grille qui ait une source) ; butées = étendues de pronation-supination de Buffi, Crisco & Murray 2013, Table 1
# (CMC 4 : 8,44° ; CMC 5 : 27,30°), le seul chiffre publié ; la marge de 5° (décision 2) est appliquée par le domaine
# (`cm.bornes_arche`), donc l'angle posé est la borne HAUTE du domaine de recherche. Rien n'est modifié dans B5.
BETA_COMBINEE_DEG = 90.0
BUTEES_ARCHE_BUFFI_DEG = {"annulaire": 8.44, "auriculaire": 27.30}
NOMS_POUCE = ("t_doigt", "cmc_flexion", "cmc_abduction", "flexion_pouce")


def lecture_kkt(s: dict, p: B5.Parametres, pas: float = 1e-3) -> dict:
    """À la pose rendue : pour chaque inconnue, la dérivée de la norme du résidu (cm / °) et, si l'inconnue est sur une
    borne de recherche, ce que pousser cette borne vers l'extérieur ferait au résidu (lecture au premier ordre : aucune
    borne n'est déplacée). Une borne « bloque » si la pousser BAISSE le résidu."""
    d = s["doigt"]
    x = [s["t_index_deg"], s["cmc_flexion_deg"], s["cmc_abduction_deg"], s["flexion_pouce_deg"]]
    bornes = cm.bornes_pince(p, cm.MARGE_BUTEES_CMC_DEG)
    r0 = norm(cm._residu(x, "L", p, d))
    out = {}
    for k, nom in enumerate(NOMS_POUCE):
        lo, hi = bornes[k]
        y = list(x)
        y[k] += pas
        g = (norm(cm._residu(y, "L", p, d)) - r0) / pas
        e = {"valeur_deg": round(x[k], 4), "bornes_recherche_deg": [round(lo, 4), round(hi, 4)],
             "d_residu_cm_par_deg": round(g, 5), "sur_borne": None, "bloque": False}
        # résidu nul (opposition exacte) : rien ne bloque la position, la dérivée de la norme n'y a pas de sens
        if x[k] >= hi - TOL_BORNE_DEG:
            e["sur_borne"] = "haute"
            e["bloque"] = (not s["exacte"]) and g < 0   # monter au-delà de la borne haute baisserait le résidu
        elif x[k] <= lo + TOL_BORNE_DEG:
            e["sur_borne"] = "basse"
            e["bloque"] = (not s["exacte"]) and g > 0   # descendre sous la borne basse baisserait le résidu
        out[nom] = e
    # FR3DV2-27 § 16 : la rotation axiale conjointe des axes de Crisco, lue dans le repère du trapèze ; pas de butée
    # (pas de source, § 16.2) tant que `butee_rotation_axiale_deg` est None
    rot_ax = B5.rotation_axiale_cmc(x[1], x[2], p)
    b = p.butee_rotation_axiale_deg
    out["cmc_rotation_axiale"] = {"valeur_deg": round(rot_ax, 4),
                                  "nature": "conjointe aux axes de Crisco 2015 (repère du trapèze), pas une inconnue",
                                  "domaine_deg": None if b is None else [-b, b],
                                  "marge_a_la_butee_deg": None if b is None else round(b - abs(rot_ax), 4),
                                  "sur_borne": None, "bloque": False}
    return out


def tache_combinee(arg):
    """Une opposition, l'arche du doigt visé posée à `a` (β = 90°), le solveur du code tel quel ; diagnostic, lecture des
    bornes, contrôle d'interpénétration à part (pièces posées avec l'arche, comme M3)."""
    doigt, k, a, quoi = arg
    p = _longueur(k)
    t0 = time.time()
    installer_arche(doigt, BETA_COMBINEE_DEG, a, "buchholz")
    s = cm.resoudre_opposition(doigt, "L", p)
    s.update(diagnostic(s, p))
    s["bornes_pouce"] = lecture_kkt(s, p)
    installer_arche(None)
    # contrat de M2 (exacte, face à face, pouce et doigt dans `domaines`) PUIS l'angle d'arche contre sa butée source
    s["manquements_hors_interpenetration"] = conforme_sans_interpenetration(s, p)
    s["arche_deg"] = {doigt: a}
    s["manquements_hors_interpenetration"] += [
        x for x in cm.controle_pince_dans_butees(s, p, butees_arche={doigt: BUTEES_ARCHE_BUFFI_DEG[doigt]})
        if x.startswith(f"{doigt}_arche")]
    pose = {"doigts": {doigt: s["t_index_deg"]},
            "pouce": {"cmc_flexion": s["cmc_flexion_deg"], "cmc_abduction": s["cmc_abduction_deg"],
                      "flexion": s["flexion_pouce_deg"]}}
    posees = _pieces_posees_arche(doigt, BETA_COMBINEE_DEG, a, "buchholz", pose, p)
    tout = interpenetrations_arche(posees, doigt)
    mob = _mobiles(posees, doigt)
    s["interpenetrations_a_part"] = {"toutes": tout,
                                     "avec_piece_de_l_arche": [x for x in tout if any(m in mob for m in x.split(" / "))]}
    s["duree_s"] = round(time.time() - t0, 1)
    return (doigt, f"x{k}", quoi), s


def taches_combinee() -> list:
    T = []
    for d, b in BUTEES_ARCHE_BUFFI_DEG.items():
        hi = cm.bornes_arche({d: b})[d][1]
        for k in LONGUEURS:
            T.append((d, k, round(hi, 6), "maximum_legitime_marge_5"))
            T.append((d, k, b, "lecture_a_la_butee_source_sans_marge"))
    return T


# ------------------------------------------------------------------------------------------------ sorties
def ranger(out: dict, cle: tuple, val):
    d = out
    for c in cle[:-1]:
        d = d.setdefault(c, {})
    d[cle[-1]] = val


def entete(mesure: str) -> dict:
    import subprocess
    sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=RACINE, capture_output=True, text=True).stdout.strip()
    p = B5.PARAMS
    return {"ticket": "FR3DV2-27", "mesure": mesure, "section": f"{DOC} § 7",
            "nature": "mesure seule : B5, ses paramètres, ses butées et ses marqueurs ne sont pas modifiés",
            "b5_au_commit": sha,
            "commande": f"python -m fr3d.checks.mesure_arche {mesure} --processus N",
            "parametres": {"longueur_main_cm": p.longueur_main, "facteurs_doigts": dict(p.facteurs_doigts),
                           "longueurs": list(LONGUEURS), "marge_cmc_deg": cm.MARGE_BUTEES_CMC_DEG,
                           "face_a_face_max_deg": cm.FACE_A_FACE_MAX_DEG, "ecart_bouts_cm": cm.ECART_PINCE_CM,
                           "butees_cmc_deg": dict(p.butees_cmc),
                           "axes_cmc": {"crisco_fe": list(p.axe_crisco_fe), "crisco_aa": list(p.axe_crisco_aa),
                                        "trapeze_torsion_deg": p.trapeze_torsion_deg},
                           "butee_rotation_axiale_deg": p.butee_rotation_axiale_deg}}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    mesure = sys.argv[1]
    n = int(sys.argv[sys.argv.index("--processus") + 1]) if "--processus" in sys.argv else 8
    t0 = time.time()
    out = entete(mesure)
    if mesure == "butees":
        # § 7.6 / § 9 : la butée « il faut » de chaque série de M2, lue par le domaine réduit (`cm.bornes_arche`)
        m2 = json.loads(SORTIES["m2"].read_text(encoding="utf-8"))
        out.update(commande="python -m fr3d.checks.mesure_arche butees", source_m2=m2["b5_au_commit"],
                   marge_arche_deg=cm.MARGE_BUTEES_ARCHE_DEG,
                   regle="butée requise = la plus petite butée (pas de 1°) dont le domaine de recherche "
                         "cm.bornes_arche (domaines réduit de la marge, de chaque côté) contient un angle conforme ; "
                         "aux trois longueurs = la plus grande des trois",
                   butees_requises=butees_requises(m2))
        SORTIES["butees"].write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        for d, par_c in out["butees_requises"].items():
            for c, par_b in par_c.items():
                print(d, c, {b: x["butee_requise_deg"] for b, x in par_b.items()})
        return
    if mesure == "combinee":
        out.update(commande="python -m fr3d.checks.mesure_arche combinee --processus N", beta_deg=BETA_COMBINEE_DEG,
                   centre="buchholz (à β = 90° l'axe −u passe par les deux centres : séries identiques, § 7.6)",
                   butees_arche_source_deg=BUTEES_ARCHE_BUFFI_DEG,
                   source="Buffi JH, Crisco JJ, Murray WM, J Biomech 2013;46(12):2104-2108, "
                          "doi:10.1016/j.jbiomech.2013.05.019, Table 1, pronation-supination (étendue, 7 postures)",
                   marge_arche_deg=cm.MARGE_BUTEES_ARCHE_DEG,
                   domaine_de_recherche_arche_deg={d: list(cm.bornes_arche({d: b})[d])
                                                   for d, b in BUTEES_ARCHE_BUFFI_DEG.items()},
                   regle="angle posé = borne haute de cm.bornes_arche (butée source − marge) ; lecture secondaire à "
                         "la butée source elle-même ; pouce : solveur du code (marge CMC 5°), inchangé")
        T = taches_combinee()
        with Pool(n) as pool:
            for cle, val in pool.imap_unordered(tache_combinee, T):
                ranger(out.setdefault("resultats", {}), cle, val)
                print(cle, val["residu_cm"], val["face_a_face_deg"], val["bornes_actives"], flush=True)
        out["duree_s"] = round(time.time() - t0, 1)
        SORTIES[mesure].write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        return
    if mesure in ("m0", "m1"):
        doigts = ("annulaire", "auriculaire") if mesure == "m0" else ("index", "majeur")
        T = [(d, k) for d in doigts for k in LONGUEURS]
        fn = tache_base
    elif mesure == "m2":
        out["arche"] = {"obliquites_deg": list(OBLIQUITES_DEG), "angles_deg": [0, ARCHE_MAX_DEG, 1],
                        "centres": {c: {d: [round(x, 4) for x in centre_cmc(d, c)] for d in cm.DOIGTS_OPPOSITION}
                                    for c in CENTRES},
                        "axe": "cos β · v − sin β · u (plan de la paume)",
                        "controle_signe_obliquite_mcp_auriculaire_a_20deg_cm": controle_signe_obliquite(),
                        "conforme": "exacte, face à face < 90°, angles du pouce et du doigt dans domaines ; "
                                    "interpénétration rapportée à part (M3)"}
        T = [(d, k, c, b) for d in cm.DOIGTS_OPPOSITION for k in LONGUEURS for c in CENTRES for b in OBLIQUITES_DEG]
        fn = tache_m2
    elif mesure == "m3":
        m2 = json.loads(SORTIES["m2"].read_text(encoding="utf-8"))
        out["source_m2"] = m2["b5_au_commit"]
        T1 = [(d, c, b) for d in cm.DOIGTS_OPPOSITION for c in CENTRES for b in OBLIQUITES_DEG]
        T2 = []
        for d in cm.DOIGTS_OPPOSITION:
            for k in LONGUEURS:
                for c in CENTRES:
                    for b in OBLIQUITES_DEG:
                        r = m2["resultats"][d][f"x{k}"][c][f"{b:g}"]
                        a = r["plus_petit_angle_conforme_deg"]
                        if a is not None:
                            T2.append((d, k, c, b, a, r["serie"][a]))
        if "--parts" in sys.argv:
            # reprenable, comme M2 : une tâche finie = un fichier (hors dépôt) ; une relance saute les fichiers écrits
            parts = Path(sys.argv[sys.argv.index("--parts") + 1])
            parts.mkdir(parents=True, exist_ok=True)
            def f1(t):
                return parts / ("balayage_" + "_".join((t[0], t[1], f"{t[2]:g}")) + ".json")
            def f2(t):
                return parts / ("pose_" + "_".join((t[0], f"x{t[1]}", t[2], f"{t[3]:g}")) + ".json")
            r1 = [t for t in T1 if not f1(t).is_file()]
            r2 = [t for t in T2 if not f2(t).is_file()]
            print(f"balayage : {len(T1) - len(r1)} faites, {len(r1)} à faire ; pose : {len(T2) - len(r2)} faites, "
                  f"{len(r2)} à faire", flush=True)
            with Pool(n) as pool:
                for fn3, reste, pref in ((tache_m3_balayage, r1, "balayage_"), (tache_m3_pose, r2, "pose_")):
                    for cle, val in pool.imap_unordered(fn3, reste):
                        (parts / (pref + "_".join(cle) + ".json")).write_text(
                            json.dumps([list(cle), val], ensure_ascii=False), encoding="utf-8")
                        print(pref, cle, flush=True)
            for T_, f_, rub in ((T1, f1, "balayage_au_repos"), (T2, f2, "pose_du_plus_petit_angle")):
                for t in T_:
                    cle, val = json.loads(f_(t).read_text(encoding="utf-8"))
                    ranger(out.setdefault(rub, {}), tuple(cle), val)
            out["duree_s"] = "voir le journal (calcul reprenable, en plusieurs passages)"
            SORTIES[mesure].write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            return
        with Pool(n) as pool:
            for cle, val in pool.imap_unordered(tache_m3_balayage, T1):
                ranger(out.setdefault("balayage_au_repos", {}), cle, val)
                print("balayage", cle, flush=True)
            for cle, val in pool.imap_unordered(tache_m3_pose, T2):
                ranger(out.setdefault("pose_du_plus_petit_angle", {}), cle, val)
                print("pose", cle, flush=True)
        out["duree_s"] = round(time.time() - t0, 1)
        SORTIES[mesure].write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        return
    else:
        raise SystemExit(f"mesure inconnue : {mesure}")
    if "--parts" in sys.argv:
        # reprenable : chaque tâche finie est écrite dans son propre fichier (hors dépôt) ; une relance saute les tâches
        # déjà écrites ; l'artefact est assemblé à partir de tous les fichiers quand il n'en manque aucun
        parts = Path(sys.argv[sys.argv.index("--parts") + 1])
        parts.mkdir(parents=True, exist_ok=True)
        def nom(t):   # la clé que la tâche rangera : (doigt, x<k>, centre, β) — M2 seulement
            return "_".join((t[0], f"x{t[1]}", t[2], f"{t[3]:g}")) + ".json"
        reste = [t for t in T if not (parts / nom(t)).is_file()]
        print(f"{len(T) - len(reste)} tâches déjà faites, {len(reste)} à faire", flush=True)
        with Pool(n) as pool:
            for cle, val in pool.imap_unordered(fn, reste):
                (parts / ("_".join(cle) + ".json")).write_text(json.dumps([list(cle), val], ensure_ascii=False),
                                                              encoding="utf-8")
                print(cle, val.get("residu_cm", val.get("plus_petit_angle_conforme_deg")), flush=True)
        for t in T:
            cle, val = json.loads((parts / nom(t)).read_text(encoding="utf-8"))
            ranger(out.setdefault("resultats", {}), tuple(cle), val)
        out["duree_s"] = "voir le journal (calcul reprenable, en plusieurs passages)"
        SORTIES[mesure].write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        return
    with Pool(n) as pool:
        for cle, val in pool.imap_unordered(fn, T):
            ranger(out.setdefault("resultats", {}), cle, val)
            print(cle, val.get("residu_cm", val.get("plus_petit_angle_conforme_deg")), flush=True)
    out["duree_s"] = round(time.time() - t0, 1)
    SORTIES[mesure].write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

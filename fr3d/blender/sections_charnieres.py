"""FR3DV2-30 — sections des charnières des doigts contre la peau locale (docs/FR3DV2-30-sections-charnieres.md).

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/sections_charnieres.py -- \
        --bundle <dossier>/human_base_meshes_bundle.blend [--sortie fr3d/articulations/sections_charnieres.json]

Mesure seulement : rien n'est modifié dans B5, la pose, la silhouette, les contrôles ni enveloppes.json. La charnière
(§ 1.2) est lue sur les pièces montées par `fr3d.checks.sections_charnieres` (Python pur) ; ici : la peau (§§ 1.4 à
1.6), l'excès (§ 2) et l'artefact.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import numpy as np  # noqa: E402

from fr3d.blender import longueur_main_exacte as LME  # noqa: E402
from fr3d.blender import recalage_main as RM  # noqa: E402
from fr3d.checks import sections_charnieres as SC  # noqa: E402

DEBUT = time.time()
DOIGTS5 = ("pouce", "index", "majeur", "annulaire", "auriculaire")


def journal(msg):
    print(f"[sections {time.time() - DEBUT:7.1f} s] {msg}", flush=True)


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--bundle", required=True)
    p.add_argument("--sortie", default=str(RACINE / "fr3d/articulations/sections_charnieres.json"))
    p.add_argument("--sans-conge", action="store_true", help="§§ 6-7 seulement (avant le congé du § 8)")
    return p.parse_args(argv)


def r4(x):
    return None if x is None or (isinstance(x, float) and not math.isfinite(x)) else round(float(x), 4)


def unit(v):
    return v / np.linalg.norm(v)


# ------------------------------------------------------------------------------------------------ peau d'un doigt
class Doigt:
    """La branche d'un doigt de peau (§ 1.4) : ligne médiane depuis le bout, triangles propres (§ 1.5)."""

    def __init__(self, co, tri, branche):
        cen = np.asarray(branche["centroides"], float)
        self.ligne = np.vstack([cen, branche["bout"][None]])         # commissure -> bout
        seg = np.linalg.norm(np.diff(self.ligne, axis=0), axis=1)
        arc = np.concatenate([[0.0], np.cumsum(seg)])
        self.sigma_pts = arc[-1] - arc                                  # distance curviligne au bout
        self.longueur = float(arc[-1])
        self.sommets = np.asarray(branche["sommets"], np.int64)
        sv = set(self.sommets.tolist())
        t = np.asarray(tri, np.int64)
        dedans = np.isin(t, np.fromiter(sv, np.int64)).all(axis=1)
        self.tri_idx = t[dedans]
        self.T = co[self.tri_idx]
        E = np.concatenate([self.tri_idx[:, [0, 1]], self.tri_idx[:, [1, 2]], self.tri_idx[:, [2, 0]]])
        E = np.unique(np.sort(E, axis=1), axis=0)
        self.aretes = np.linalg.norm(co[E[:, 0]] - co[E[:, 1]], axis=1)
        self.base = cen[0]

    def station(self, sigma):
        """Point de la ligne médiane à σ du bout, et axe local (SVD à ± 0,75 cm), orienté vers le bout. None si avant
        la commissure (§ 1.6)."""
        if sigma > self.longueur or sigma < 0.0:
            return None
        s = self.sigma_pts
        k = int(np.searchsorted(-s, -sigma))                            # s décroissant
        k = min(max(k, 1), len(s) - 1)
        t = (s[k - 1] - sigma) / (s[k - 1] - s[k])
        O = self.ligne[k - 1] + t * (self.ligne[k] - self.ligne[k - 1])
        m = np.abs(s - sigma) <= SC.DEMI_FENETRE_AXE_CM
        P = self.ligne[m]
        if len(P) < 3:
            P = self.ligne[np.argsort(np.abs(s - sigma))[:3]]
        c = P.mean(0)
        _, _, vt = np.linalg.svd(P - c)
        a = unit(vt[0])
        if a @ (self.ligne[-1] - self.ligne[0]) < 0:
            a = -a
        return O, a


def axe_p1(doigt, sigma_ipp, a0, degagement=0.0):
    """§ 13 (point 1) : l'axe de P1 lu sur la peau du doigt par des SECTIONS PLANES — aux stations σ de l'IPP
    (+ degagement) à la base de la branche, au pas PAS_SECTIONS_P1_CM, section exacte des triangles de la branche par le
    plan normal à l'axe courant, centroïde d'aire si le plan est complet (72 directions avec peau à 1,5 cm, § 1.6) ;
    droite des moindres carrés des centroïdes ; itéré ITERATIONS_AXE_P1 fois depuis a0. Point de référence : le
    centroïde du plan complet le plus proche de la base, ramené sur la droite, et sa distance au bout σ_ref (§ 1.4 :
    la station se compte depuis le bout). None (avec la cause) si les plans complets couvrent moins de
    ETENDUE_MIN_P1_CM."""
    th = SC.thetas()
    a, conv = a0, []
    for _ in range(SC.ITERATIONS_AXE_P1):
        C, sig = [], []
        for sg in np.arange(sigma_ipp + degagement, doigt.longueur + 1e-9, SC.PAS_SECTIONS_P1_CM):
            st = doigt.station(sg)
            if st is None:
                continue
            O = st[0]
            e1 = unit(np.cross(a, [0.0, 0.0, 1.0]))
            e2 = np.cross(a, e1)
            S = SC.segments_section(doigt.T, O, a)
            if len(S) < 3:
                continue
            c = SC.centroide_polygone(S, O, e1, e2)
            if np.isnan(SC.rayons_plan(S, c, e1, e2, th, SC.RAYON_MAX_PEAU_CM, premier=True)).any():
                continue
            C.append(c)
            sig.append(float(sg))
        if len(C) < 3 or max(sig) - min(sig) < SC.ETENDUE_MIN_P1_CM - 1e-9:
            return None, {"cause": "P1 non lisible sur la peau : plans complets sur moins de "
                                   f"{SC.ETENDUE_MIN_P1_CM} cm (sous la palmure)",
                          "plans_complets": len(C),
                          "etendue_cm": r4(max(sig) - min(sig)) if sig else 0.0,
                          "sigma_ipp_cm": r4(sigma_ipp), "longueur_branche_cm": r4(doigt.longueur)}
        C = np.array(C)
        m = C.mean(0)
        _, _, vt = np.linalg.svd(C - m)
        an = unit(vt[0])
        if an @ (doigt.ligne[-1] - doigt.ligne[0]) < 0:
            an = -an
        conv.append(math.degrees(math.acos(min(1.0, abs(float(an @ a))))))
        a = an
    sig = np.array(sig)
    i = int(np.argmax(sig))
    cref = m + ((C[i] - m) @ a) * a
    res = np.linalg.norm((C - m) - np.outer((C - m) @ a, a), axis=1)
    return {"a": a, "c_ref": cref, "sigma_ref": float(sig[i])}, {
        "plans_complets": int(len(C)), "sigma_cm": [r4(sig.min()), r4(sig.max())], "etendue_cm": r4(sig.max() - sig.min()),
        "residu_max_cm": r4(res.max()), "convergence_deg": [r4(x) for x in conv]}


def axes_plan(a, e_l):
    e1 = unit(e_l - (e_l @ a) * a)
    return e1, np.cross(e1, a)


def axe_principal(S, O, a):
    """Axe principal majeur des points de section (3D, dans le plan normal à a)."""
    P = S.reshape(-1, 3)
    e1 = unit(np.cross(a, [0.0, 0.0, 1.0]))
    e2 = np.cross(a, e1)
    q = np.c_[(P - O) @ e1, (P - O) @ e2]
    q = q - q.mean(0)
    w, v = np.linalg.eigh(q.T @ q / len(q))
    x = v[:, -1]
    return unit(x[0] * e1 + x[1] * e2), float(math.sqrt(w[-1] / max(w[0], 1e-12)))


def peau_plans(doigt, sigmas, e_l_ref, vers_index=None):
    """s(ξ, θ) pour chaque station σ (§ 1.5). e_l_ref : direction latérale de référence (doigts longs) ou None
    (pouce : axe principal au plan de J, signé vers l'index). Renvoie s (n, 72), causes, infos."""
    th = SC.thetas()
    s = np.full((len(sigmas), len(th)), np.nan)
    causes, r_in, centres = [], [], []
    for i, sg in enumerate(sigmas):
        st = doigt.station(sg)
        if st is None:
            causes.append("avant_commissure")
            r_in.append(None)
            continue
        O, a = st
        S = SC.segments_section(doigt.T, O, a)
        if len(S) < 3:
            causes.append("peau_incomplete")
            r_in.append(None)
            continue
        e1, e2 = axes_plan(a, e_l_ref)
        c = SC.centroide_polygone(S, O, e1, e2)
        s[i] = SC.rayons_plan(S, c, e1, e2, th, SC.RAYON_MAX_PEAU_CM, premier=True)
        manq = int(np.isnan(s[i]).sum())
        causes.append("peau_incomplete" if manq else "ok")
        r_in.append(float(np.nanmin(s[i])) if manq < len(th) else None)
        centres.append(np.linalg.norm(c - O))
    return s, causes, r_in, centres


def orientation(doigt, ch, e_v, index_doigt):
    """§ 1.5 : e_ℓ de la charnière. Doigts longs : radio-cubitale (e_v). Pouce : axe principal majeur de la section au
    plan de J, signé pour que e_ℓ × a pointe vers l'index. Publie l'angle entre les deux définitions."""
    st = doigt.station(ch["sigma_J"])
    if st is None:
        return None, {"cause": "plan_de_J_avant_la_commissure"}
    O, a = st
    S = SC.segments_section(doigt.T, O, a)
    if len(S) < 3:
        return None, {"cause": "plan_de_J_sans_peau"}
    pa, aniso = axe_principal(S, O, a)
    ev = unit(e_v - (e_v @ a) * a)
    ang = math.degrees(math.acos(min(1.0, abs(float(pa @ ev)))))
    if ch["doigt"] != "pouce":
        return ev, {"angle_axe_principal_radio_cubital_deg": ang, "anisotropie_section": aniso}
    # pouce : vers l'index = du point de la station au centroïde de l'index le plus proche
    L = index_doigt.ligne
    cible = L[int(np.argmin(np.linalg.norm(L - O, axis=1)))] - O
    e_l = pa if np.cross(pa, a) @ cible > 0 else -pa
    return e_l, {"angle_axe_principal_radio_cubital_deg": ang, "anisotropie_section": aniso,
                 "e_ws_vers_index_cos": float(unit(np.cross(e_l, a)) @ unit(cible - (cible @ a) * a)),
                 # § 10 : information seulement, aucun seuil (SC.SEUIL_ORIENTATION_SECTION_DEG["pouce"] is None)
                 "controle": "information, sans seuil (§ 10 : seuil de 30° retiré pour le pouce, section ronde)",
                 "seuil_deg": SC.SEUIL_ORIENTATION_SECTION_DEG["pouce"]}


# ------------------------------------------------------------------------------------------------ par côté
def mesurer_cote(co, tri, ds, bouts_ref, cote, p0):
    W0 = np.array(ds["poignet_apose_xyz"], float)
    C0 = np.array(ds["coude_apose_xyz"], float)
    br = LME.Bras(co, tri, W0)
    a_ab, O0 = LME.axe_avant_bras(br, W0, unit(W0 - C0))
    W_c = LME.poignet(br, O0, a_ab)["W_c"]
    branches, info = RM.lignes_mediane(co, tri, W_c, a_ab)
    if len(branches) != 5:
        raise SystemExit(f"{cote} : {len(branches)} branches au lieu de 5 : {info}")
    noms, accord = LME.nommer(branches, bouts_ref)
    if not accord:
        raise SystemExit(f"{cote} : nommage des branches discordant")
    doigts = {f: Doigt(co, tri, noms[f]) for f in DOIGTS5}
    e_v = unit(doigts["auriculaire"].base - doigts["index"].base)
    chs = SC.toutes("L" if cote == "G" else "R", p0)
    err_tranches = SC.controle_tranches(chs)
    if err_tranches:
        raise SystemExit(f"§ 1.3 : {err_tranches}")
    th = SC.thetas()
    out = {"W_c": W_c.round(4).tolist(), "branches": info,
           "doigts": {f: {"longueur_ligne_mediane_cm": r4(d.longueur), "triangles_peau_locale": int(len(d.T)),
                          "aretes_mediane_cm": r4(np.median(d.aretes)), "aretes_p95_cm": r4(np.percentile(d.aretes, 95))}
                      for f, d in doigts.items()},
           "charnieres": {}}
    toutes_aretes = np.concatenate([d.aretes for d in doigts.values()])
    out["aretes_peau_locale_mediane_cm"] = r4(np.median(toutes_aretes))
    out["aretes_peau_locale_p95_cm"] = r4(np.percentile(toutes_aretes, 95))
    ctx = Contexte(co, tri, doigts, W_c, a_ab, cote,
                   sigma_ipp={c["doigt"]: c["sigma_J"] for c in chs if c["joint"] == "ipp" and c["doigt"] != "pouce"})
    out["aretes_main_mediane_cm"] = r4(np.median(ctx.aretes_main))
    out["aretes_main_p95_cm"] = r4(np.percentile(ctx.aretes_main, 95))
    out["aretes_main_nombre"] = int(len(ctx.aretes_main))
    out["triangles_main"] = int(len(ctx.t_main))
    peau = {}
    for ch in chs:
        d = doigts[ch["doigt"]]
        xi = SC.plans(ch)
        h = SC.rayons_charniere(ch, xi)
        e_l, info_or = orientation(d, ch, e_v, doigts["index"])
        e = {"sigma_J_cm": r4(ch["sigma_J"]), "tranche_xi_cm": [r4(ch["xi_min"]), r4(ch["xi_max"])],
             "plans": int(len(xi)), "longueur_ligne_mediane_cm": r4(d.longueur),
             "rayon_max_charniere_cm": r4(np.nanmax(h)), "orientation": info_or,
             "h_par_plan_et_direction": None}
        if e_l is None:
            e.update({"statut": "sans_peau_exploitable", "cause": info_or["cause"], "plans_exploitables": 0,
                      "station_plan_de_J_au_dela_de_la_commissure_cm": r4(ch["sigma_J"] - d.longueur)})
            out["charnieres"][ch["nom"]] = e
            journal(f"{cote} {ch['nom']} : sans peau ({info_or['cause']})")
            continue
        s, causes, r_in, dc = peau_plans(d, ch["sigma_J"] - xi, e_l)
        n_ok = sum(c == "ok" for c in causes)
        peau[ch["nom"]] = (s, np.array([c == "ok" for c in causes]))
        e["plans_exploitables"] = n_ok
        e["causes_par_plan"] = {c: causes.count(c) for c in sorted(set(causes))}
        if n_ok < len(xi):
            e.update({"statut": "sans_peau_exploitable",
                      "cause": "+".join(sorted(set(c for c in causes if c != "ok"))),
                      "station_bord_proximal_au_dela_de_la_commissure_cm": r4(ch["sigma_J"] - xi[0] - d.longueur)})
            ok = np.array([c == "ok" for c in causes])
            if ok.any():
                # révision 1, 2 : borne basse prouvée sur les plans exploitables (pas une estimation)
                e["plans_exploitables_xi_cm"] = [r4(xi[ok].min()), r4(xi[ok].max())]
                e["borne_basse_exces_cm"] = {}
                for m in SC.MARGES_PASSE1_CM:
                    x = SC.exces(h[ok], s[ok], m)
                    e["borne_basse_exces_cm"][f"{m:.2f}"] = {
                        "au_moins_cm": r4(x["exces_cm"]), "rayon_cm": r4(x["rayon_cm"]), "peau_cm": r4(x["peau_cm"]),
                        "xi_cm": r4(xi[ok][x["plan"]]), "lieu": SC.lieu(x["theta_deg"])}
            out["charnieres"][ch["nom"]] = e
            journal(f"{cote} {ch['nom']} : sans peau exploitable ({e['causes_par_plan']})")
            continue
        e["statut"] = "mesuree"
        e["rayon_inscrit_peau_cm"] = r4(min(r_in))
        e["decentrage_centre_peau_station_max_cm"] = r4(max(dc)) if dc else None
        e["par_marge"] = {}
        for m in SC.MARGES_PASSE1_CM:
            x = SC.exces(h, s, m)
            x["xi_cm"] = r4(xi[x["plan"]])
            x["lieu"] = SC.lieu(x["theta_deg"])
            x["controle_rayon_plus_marge_moins_peau"] = abs(x["rayon_cm"] + m - x["peau_cm"] - x["exces_cm"]) < 1e-9
            e["par_marge"][f"{m:.2f}"] = {k: (r4(v) if isinstance(v, float) else v) for k, v in x.items()}
        m0 = SC.MARGE_PASSE1_CM
        ori = [SC.exces(SC.tourner(h, psi), s, m0)["exces_cm"] for psi in np.arange(0.0, 180.0, SC.PAS_ORIENTATION_DEG)]
        e["orientations_exces_min_max_cm"] = [r4(min(ori)), r4(max(ori))]
        e["orientations_verdict_change"] = (min(ori) <= 0.0) != (max(ori) <= 0.0)
        sens = {}
        for dec in (-SC.DECALAGE_STATION_CM, SC.DECALAGE_STATION_CM):
            s2, c2, _, _ = peau_plans(d, ch["sigma_J"] - xi + dec, e_l)
            if any(c != "ok" for c in c2):
                sens[f"{dec:+.1f}"] = {"statut": "sans_peau_exploitable", "causes": {c: c2.count(c) for c in sorted(set(c2))}}
            else:
                sens[f"{dec:+.1f}"] = {"exces_cm": r4(SC.exces(h, s2, m0)["exces_cm"])}
        e["station_decalee"] = sens
        E = e["par_marge"][f"{m0:.2f}"]["exces_cm"]
        e["station_verdict_change"] = any(("exces_cm" in v) and ((v["exces_cm"] <= 0) != (E <= 0)) for v in sens.values())
        out["charnieres"][ch["nom"]] = e
        journal(f"{cote} {ch['nom']} : E = {E} cm ({e['par_marge'][f'{m0:.2f}']['lieu']}, "
                f"r {e['par_marge'][f'{m0:.2f}']['rayon_cm']} / peau {e['par_marge'][f'{m0:.2f}']['peau_cm']}), "
                f"r_in {e['rayon_inscrit_peau_cm']}, orientations {e['orientations_exces_min_max_cm']}, station {sens}")
    return out, chs, ctx, peau


# ================================================================================================ révision 2 (§§ 6 à 8)
def triangles_main(co, tri, W_c, axe, sommets_branches):
    """§ 6.1 : triangles dont les trois sommets sont dans la main — atteints par la distance géodésique depuis l'anneau du
    poignet, au-delà du plan du poignet, dans la région de `recalage_main.lignes_mediane` (même filtre, même source)."""
    x = (co - W_c) @ axe
    reg = (co[:, 0] > 0) & (x > -0.5) & (np.linalg.norm(co - W_c, axis=1) < 30.0)
    t = np.asarray(tri, np.int64)
    t_reg = t[reg[t].all(axis=1)]
    E = np.unique(np.sort(np.concatenate([t_reg[:, [0, 1]], t_reg[:, [1, 2]], t_reg[:, [2, 0]]]), axis=1), axis=0)
    # composantes connexes (propagation du plus petit indice + saut de pointeurs ; pas de scipy dans Blender)
    lab = np.arange(len(co))
    while True:
        m = np.minimum(lab[E[:, 0]], lab[E[:, 1]])
        nouv = lab.copy()
        np.minimum.at(nouv, E[:, 0], m)
        np.minimum.at(nouv, E[:, 1], m)
        nouv = nouv[nouv]
        if np.array_equal(nouv, lab):
            break
        lab = nouv
    # la composante de la main = celle des sommets des branches des doigts (pas celle de la hanche, même si elle est
    # à moins de 6 cm du poignet)
    graines = np.concatenate([np.asarray(b, np.int64) for b in sommets_branches])
    atteint = np.isin(lab, np.unique(lab[graines])) & reg & (x > 0)
    t_main = t[atteint[t].all(axis=1)]
    return t_main, atteint


def aretes(co, t):
    E = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1), axis=0)
    return np.linalg.norm(co[E[:, 0]] - co[E[:, 1]], axis=1)


class Contexte:
    """La peau d'un côté, lue une fois : branches, main, repère de la main (§ 6.2), triangles de la main avec l'indice
    de leur branche (−1 : paume, commissure)."""

    def __init__(self, co, tri, doigts, W_c, a_ab, cote, sigma_ipp=None):
        self.cote = cote
        self.doigts = doigts
        self.W_c = W_c
        self.t_main, self.dans_main = triangles_main(co, tri, W_c, a_ab, [d.sommets for d in doigts.values()])
        self.T_main = co[self.t_main]
        self.aretes_main = aretes(co, self.t_main)
        self.branche = np.full(len(self.t_main), -1, int)
        for i, f in enumerate(DOIGTS5):
            idx = doigts[f].tri_idx
            vu = {tuple(sorted(r)) for r in idx.tolist()}
            m = np.array([tuple(sorted(r)) in vu for r in self.t_main.tolist()])
            self.branche[m] = i
        self.e_v = unit(doigts["auriculaire"].base - doigts["index"].base)
        bases = np.mean([doigts[f].base for f in ("index", "majeur", "annulaire", "auriculaire")], axis=0)
        u_s = bases - W_c
        u_s = unit(u_s - (u_s @ self.e_v) * self.e_v)
        v_s = self.e_v
        w_s = -np.cross(u_s, v_s)                          # B5 gauche : u × v = −w
        import fr3d.articulations.b5_main as B5
        r = B5.repere()
        Mb = np.array([r["u"], r["v"], r["w"]], float)     # lignes
        Ms = np.array([u_s, v_s, w_s])
        self.R = Ms.T @ np.linalg.inv(Mb.T)                # B5 (côté gauche, repère squelette) -> peau
        self.base_axe = {}
        for f, d in doigts.items():
            _, aB = d.station(d.longueur)
            self.base_axe[f] = (d.ligne[0], aB)
        # § 13 : l'axe de P1 lu sur des sections planes (doigts longs), et sa variante loin de l'IPP
        self.p1, self.p1_info = {}, {}
        for f in ("index", "majeur", "annulaire", "auriculaire"):
            if sigma_ipp is None:
                continue
            for lab, dg in (("p1", 0.0), ("p1_loin_ipp", SC.DEGAGEMENT_IPP_P1_CM)):
                x, info = axe_p1(doigts[f], sigma_ipp[f], self.base_axe[f][1], dg)
                self.p1[(f, lab)] = x
                self.p1_info[(f, lab)] = info

    def k_porte(self, ch, a_plan):
        """§ 6.2 / § 10 : l'axe de la charnière de B5 porté sur la peau par le repère de la main, projeté dans le plan."""
        return unit(axes_plan(a_plan, self.R @ ch["k"])[0])


def station_prolongee(ctx, f, sigma, axe=None, lecture="base"):
    """§ 6.1 : station au-delà de la commissure, le long de l'axe du métacarpien (B, a_B). § 13 : lecture « p1 » /
    « p1_loin_ipp » = le long de l'axe de P1 lu sur des sections planes, depuis son point de référence (c_ref, σ_ref)."""
    if lecture in ("p1", "p1_loin_ipp"):
        x = ctx.p1[(f, lecture)]
        return x["c_ref"] - (sigma - x["sigma_ref"]) * x["a"], x["a"]
    B, aB = ctx.base_axe[f]
    if axe is not None:
        aB = axe
    d = ctx.doigts[f]
    return B - (sigma - d.longueur) * aB, aB


LECTURES_MCP = ("base", "poignet_base", "p1", "p1_loin_ipp")   # § 13 : définition § 6.1, 2e lecture § 7.1, corrigée


def preparer_mcp(ctx, ch, xi, dec=0.0, axe_alt=False, lecture="base"):
    """§ 6.1 : pour chaque plan, centre P(ξ), repère, s(θ) vers la peau de la main (nan = intérieur de la paume).
    lecture (§ 13) : « base » (la définition), « poignet_base » (= axe_alt), « p1 », « p1_loin_ipp »."""
    f = ch["doigt"]
    B, aB = ctx.base_axe[f]
    if lecture == "poignet_base":
        axe_alt, lecture = True, "base"
    axe = unit(B - ctx.W_c) if axe_alt else aB
    th = SC.thetas()
    plans_ = []
    for x in xi:
        P, a = station_prolongee(ctx, f, ch["sigma_J"] - x + dec, axe, lecture)
        e1 = ctx.k_porte(ch, a) if f == "pouce" else axes_plan(a, ctx.e_v)[0]
        e2 = np.cross(e1, a)
        S = SC.segments_section(ctx.T_main, P, a)
        s = SC.rayons_plan(S, P, e1, e2, th, SC.RAYON_MAX_PEAU_CM, premier=True)
        plans_.append({"O": P, "a": a, "e1": e1, "e2": e2, "s": s})
    P0, a0 = station_prolongee(ctx, f, ch["sigma_J"] + dec, axe, lecture)
    e10 = ctx.k_porte(ch, a0) if f == "pouce" else axes_plan(a0, ctx.e_v)[0]
    return {"plans": plans_, "pose": (P0, a0, e10)}


VOISINES = {"index": ("majeur",), "majeur": ("index", "annulaire"), "annulaire": ("majeur", "auriculaire"),
            "auriculaire": ("annulaire",), "pouce": ("index",)}


def evaluer_mcp(prep, ch, h, m, voisines):
    """§ 6.1 : E_peau (h + m − s, directions avec peau) et E_voisine (m − g) ; voisines : {nom : (prep, ch)}."""
    s = np.array([p["s"] for p in prep["plans"]])
    secteurs = SC.thetas()
    dors = (np.degrees(secteurs) >= 225) & (np.degrees(secteurs) <= 315)
    palm = (np.degrees(secteurs) >= 45) & (np.degrees(secteurs) <= 135)
    if not (np.isfinite(s[:, dors]).any() and np.isfinite(s[:, palm]).any()):
        return {"statut": "sans_peau_exploitable", "cause": "secteur dorsal ou palmaire sans peau"}
    e = np.where(np.isnan(h) | np.isnan(s), -np.inf, h + m - s)
    xp = SC.exces_e(e, h, s)
    out = {"statut": "mesuree", "E_peau": xp, "directions_sans_peau": int(np.isnan(s).sum()),
           "directions": int(s.size)}
    P0, a0, e10 = prep["pose"]
    mien = SC.poser(ch, P0, a0, e10)
    gv = {}
    for nom, (pv, cv) in voisines.items():
        Pn, an, en = pv["pose"]
        autre = SC.poser(cv, Pn, an, en)
        g = []
        for p in prep["plans"]:
            S1 = SC.segments_section(mien, p["O"], p["a"])
            S2 = SC.segments_section(autre, p["O"], p["a"])
            g.append(SC.distance_sections(S1, S2, p["O"], p["e1"], p["e2"]))
        g = np.array(g)
        i = int(np.argmin(g))
        gv[nom] = {"g_min_cm": float(g[i]), "plan": i, "exces_cm": float(m - g[i]) if np.isfinite(g[i]) else -math.inf}
    out["voisines"] = gv
    Ev = max([v["exces_cm"] for v in gv.values()], default=-math.inf)
    out["E_voisine_cm"] = Ev
    out["exces_cm"] = max(xp["exces_cm"], Ev)
    out["terme"] = "voisine" if Ev > xp["exces_cm"] else "peau"
    out["tient"] = out["exces_cm"] <= 0.0
    return out


LONGS = ("index", "majeur", "annulaire", "auriculaire")


def _angle(a, b):
    return math.degrees(math.acos(min(1.0, abs(float(unit(a) @ unit(b))))))


def station_mcp(rv, m):
    """§ 13 (point 1) : la station et l'axe des huit MCP des doigts longs, des deux côtés, pour chaque lecture de l'axe
    du métacarpien (LECTURES_MCP), et le verdict (§ 6.1) avec B5 sans congé (comparable au § 7.1) et B5 actuel. Aucune
    section ne bouge : c'est une mesure. La voisine d'une MCP dont P1 n'est pas lisible est posée par les deux autres
    lectures (« base », « poignet_base ») : les deux verdicts sont publiés."""
    from fr3d.articulations import b5_main as B5
    out = {"lectures": {"base": "§ 6.1 (définition) : (B, a_B), a_B = SVD des centroïdes des bandes géodésiques à "
                                "0,75 cm de la base de la branche",
                        "poignet_base": "§ 7.1 (2e lecture) : (B, W_c -> B)",
                        "p1": "§ 13 (corrigée) : axe de P1 lu sur des sections planes de la peau du doigt, de l'IPP à "
                              "la base de la branche ; station depuis le bout par le plan complet le plus proximal",
                        "p1_loin_ipp": f"§ 13 (variante) : idem, plans à plus de {SC.DEGAGEMENT_IPP_P1_CM} cm de l'IPP"}}
    P0s = {}
    for cote, (r, chs) in rv.items():
        ctx = r.ctx
        cb = "L" if cote == "G" else "R"
        geos = {"sans_conge": r.by0, "actuel": {c["nom"]: c for c in SC.toutes(cb, B5.PARAMS)}}
        o = {"axes_p1": {f"{f}/{lab}": ctx.p1_info[(f, lab)] for (f, lab) in ctx.p1_info},
             "e_v_radio_cubitale": [r4(x) for x in ctx.e_v], "W_c": [r4(x) for x in ctx.W_c], "mcp": {}}

        def preps_pour(lec, dec=0.0):
            pr = {}
            for f in LONGS:
                ch = r.by0[f"{f}_mcp"]
                if lec in ("p1", "p1_loin_ipp") and ctx.p1[(f, lec)] is None:
                    pr[f] = None
                else:
                    pr[f] = preparer_mcp(ctx, ch, SC.plans(ch), dec=dec, lecture=lec)
            return pr

        def evaluer(pr, f, by, repli=None):
            ch = by[f"{f}_mcp"]
            h = SC.rayons_charniere(ch, SC.plans(r.by0[f"{f}_mcp"]))
            vs = {}
            for v in VOISINES[f]:
                if pr[v] is not None:
                    vs[v] = (pr[v], by[f"{v}_mcp"])
                elif repli is not None:
                    vs[v] = (repli[v], by[f"{v}_mcp"])
            x = evaluer_mcp(pr[f], ch, h, m, vs)
            keep = {"statut": x.get("statut"), "exces_cm": x.get("exces_cm"), "E_voisine_cm": x.get("E_voisine_cm"),
                    "terme": x.get("terme"), "tient": x.get("tient")}
            if x.get("statut") == "mesuree":
                keep["E_peau"] = {k: x["E_peau"][k] for k in ("exces_cm", "rayon_cm", "peau_cm", "theta_deg")}
                keep["E_peau"]["lieu"] = SC.lieu(x["E_peau"]["theta_deg"])
                keep["voisines"] = {k: {"g_min_cm": v["g_min_cm"]} for k, v in x["voisines"].items()}
            return resume(keep)

        repli = {lab: preps_pour(lab) for lab in ("base", "poignet_base")}
        for lec in LECTURES_MCP:
            pr = repli[lec] if lec in repli else preps_pour(lec)
            sens = {d: preps_pour(lec, d) for d in (-SC.DECALAGE_STATION_CM, SC.DECALAGE_STATION_CM)} \
                if lec == "p1" else {}
            for f in LONGS:
                e = o["mcp"].setdefault(f, {}).setdefault(lec, {})
                if pr[f] is None:
                    e.update({"statut": "p1_non_lisible", "cause": ctx.p1_info[(f, lec)]["cause"]})
                    continue
                P0, a0, _ = pr[f]["pose"]
                B, aB = ctx.base_axe[f]
                P0s[(cote, f, lec)] = (P0, a0)
                e["station_J"] = [r4(x) for x in P0]
                e["axe"] = [r4(x) for x in a0]
                e["angle_avec_a_B_deg"] = r4(_angle(a0, aB))
                e["angle_avec_poignet_base_deg"] = r4(_angle(a0, B - ctx.W_c))
                e["sigma_J_cm"] = r4(r.by0[f"{f}_mcp"]["sigma_J"])
                manque = [v for v in VOISINES[f] if pr[v] is None]
                for g, by in geos.items():
                    if manque:
                        e[g] = {f"voisine_posee_par_{lab}": evaluer(pr, f, by, repli[lab]) for lab in repli}
                    else:
                        e[g] = evaluer(pr, f, by)
                if sens:
                    e["station_decalee_actuel"] = {}
                    for d, prd in sens.items():
                        if prd[f] is None:
                            continue
                        if any(prd[v] is None for v in VOISINES[f]):
                            x = {f"voisine_posee_par_{lab}": evaluer(prd, f, geos["actuel"],
                                                                      {**repli[lab]}) for lab in repli}
                        else:
                            x = evaluer(prd, f, geos["actuel"])
                        e["station_decalee_actuel"][f"{d:+.1f}"] = x
            journal(f"{cote} § 13 lecture {lec} faite")
        out[cote] = o
    # écart G − D (la peau droite est le miroir : même repère), par lecture
    gd = {}
    for f in LONGS:
        for lec in LECTURES_MCP:
            if (("G", f, lec) not in P0s) or (("D", f, lec) not in P0s):
                gd.setdefault(f, {})[lec] = None
                continue
            (Pg, ag), (Pd, ad) = P0s[("G", f, lec)], P0s[("D", f, lec)]
            ev = unit(np.array(out["G"]["e_v_radio_cubitale"]) + np.array(out["D"]["e_v_radio_cubitale"]))
            x = {"station_J_G_moins_D_cm": r4(np.linalg.norm(Pg - Pd)),
                 "dont_radio_cubital_cm": r4(float((Pg - Pd) @ ev)),
                 "angle_axes_G_D_deg": r4(_angle(ag, ad))}
            for g in ("sans_conge", "actuel"):
                eg, ed = out["G"]["mcp"][f][lec][g], out["D"]["mcp"][f][lec][g]
                paires = ({"": (eg, ed)} if "exces_cm" in eg else
                          {f"_{k}": (eg[k], ed[k]) for k in eg if k in ed})   # voisine posée par repli
                for suf, (u, w) in paires.items():
                    if u.get("exces_cm") is not None and w.get("exces_cm") is not None:
                        x[f"exces_G_moins_D_{g}{suf}_cm"] = r4(u["exces_cm"] - w["exces_cm"])
            gd.setdefault(f, {})[lec] = x
    out["ecart_G_D"] = gd
    out["asymetrie_miroir_d13_cm"] = SC.ASYMETRIE_MIROIR_D13_CM
    return out


def jeu_b5_mcp(chs):
    """§ 6.1 : jeu propre de B5 entre MCP voisines (posées par B5, pas par la peau) : plus petite distance entre leurs
    sections, au plan normal à a de la première, sur sa tranche."""
    par = {c["doigt"]: c for c in chs if c["joint"] == "mcp"}
    par["pouce"] = [c for c in chs if c["nom"] == "pouce_mcp"][0]
    out = {}
    for f, vs in VOISINES.items():
        ch = par[f]
        for v in vs:
            cv = par[v]
            g = math.inf
            for x in SC.plans(ch):
                O = ch["J"] + x * ch["a"]
                S1 = SC.segments_section(ch["triangles"], O, ch["a"])
                S2 = SC.segments_section(cv["triangles"], O, ch["a"])
                g = min(g, SC.distance_sections(S1, S2, O, ch["k"], ch["e_w"]))
            out[f"{f}-{v}"] = r4(g) if math.isfinite(g) else None
    return out


def preparer_commissure(ctx, ch, xi, e_l_fn):
    """§ 6.2 : plans complets (§ 1.5) et plans de la commissure (section de la main, centre prolongé, côtés)."""
    d = ctx.doigts[ch["doigt"]]
    ib = DOIGTS5.index(ch["doigt"])
    th = SC.thetas()
    plans_ = []
    for x in xi:
        sg = ch["sigma_J"] - x
        st = d.station(sg)
        if st is None:
            O, a = station_prolongee(ctx, ch["doigt"], sg)
            cause = "avant_commissure"
        else:
            O, a = st
            cause = None
        e1 = e_l_fn(a)
        e2 = np.cross(e1, a)
        if cause is None:
            S = SC.segments_section(d.T, O, a)
            if len(S) >= 3:
                c = SC.centroide_polygone(S, O, e1, e2)
                s = SC.rayons_plan(S, c, e1, e2, th, SC.RAYON_MAX_PEAU_CM, premier=True)
                if not np.isnan(s).any():
                    plans_.append({"complet": True, "O": O, "a": a, "e1": e1, "e2": e2, "c": c, "s": s})
                    continue
            cause = "peau_incomplete"
        plans_.append({"complet": False, "cause": cause, "O": O, "a": a, "e1": e1, "e2": e2})
    comp = [p for p in plans_ if p["complet"]]
    if len(comp) < 2:
        return None
    C = np.array([p["c"] for p in comp])
    cm = C.mean(0)
    _, _, vt = np.linalg.svd(C - cm)
    dline = unit(vt[0])
    for p in plans_:
        if p["complet"]:
            continue
        # centre : la droite des centres complets coupée par le plan (O, a)
        t = ((p["O"] - cm) @ p["a"]) / (dline @ p["a"])
        c = cm + t * dline
        S, it = SC.segments_section(ctx.T_main, p["O"], p["a"], indices=True)
        r, j = SC.premiers_impacts(S, c, p["e1"], p["e2"], th, SC.RAYON_MAX_PEAU_CM)
        cote_ = np.where(j < 0, "aucune", np.where(ctx.branche[it[np.maximum(j, 0)]] == ib, "libre", "palme"))
        p.update({"c": c, "s": r, "S_main": S, "cote": cote_})
    return {"plans": plans_}


def evaluer_commissure(prep, h, m):
    th = SC.thetas()
    n = len(prep["plans"])
    e = np.full((n, len(th)), -np.inf)
    s_all = np.full((n, len(th)), np.nan)
    sorte = np.full((n, len(th)), "doigt", dtype=object)
    for i, p in enumerate(prep["plans"]):
        s_all[i] = p["s"]
        if p["complet"]:
            e[i] = np.where(np.isnan(h[i]), -np.inf, h[i] + m - p["s"])
            continue
        for t, ang in enumerate(th):
            if np.isnan(h[i, t]):
                continue
            if p["cote"][t] == "aucune":
                X = p["c"] + h[i, t] * (math.cos(ang) * p["e1"] + math.sin(ang) * p["e2"])
                e[i, t] = m - SC.distance_point_section(X, p["S_main"], p["O"], p["e1"], p["e2"])
            else:
                e[i, t] = h[i, t] + m - p["s"][t]
            sorte[i, t] = p["cote"][t]
    x = SC.exces_e(e, h, s_all)
    i, t = x["plan"], x["direction"]
    x["sorte"] = str(sorte[i, t])
    for k in ("libre", "palme", "aucune", "doigt"):
        mk = (sorte == k) & np.isfinite(e)
        x[f"E_{k}_cm"] = float(e[mk].max()) if mk.any() else None
        x[f"directions_{k}"] = int(mk.sum())
    x["plans_commissure"] = int(sum(not p["complet"] for p in prep["plans"]))
    return x


def resume(x):
    """Un résultat d'excès (dict) arrondi pour l'artefact."""
    out = {}
    for k, v in x.items():
        if isinstance(v, dict):
            out[k] = resume(v)
        elif isinstance(v, (float, np.floating)):
            out[k] = r4(float(v)) if math.isfinite(v) else (None if np.isnan(v) else ("-inf" if v < 0 else "inf"))
        elif isinstance(v, (np.integer,)):
            out[k] = int(v)
        elif isinstance(v, np.bool_):
            out[k] = bool(v)
        else:
            out[k] = v
    return out


class Revision2:
    """§§ 6 à 8 sur un côté : la peau est préparée une fois (elle ne dépend pas du congé) ; `evaluer(chs, m)` rend
    l'excès de chaque charnière pour une géométrie de B5 donnée (chs : `SC.toutes` avec ou sans congé)."""

    def __init__(self, ctx, chs0, peau_doigts):
        self.ctx = ctx
        self.by0 = {c["nom"]: c for c in chs0}
        self.peau = peau_doigts                       # {nom : (s, ok)} des plans du § 1.5 (IPP / IPD)
        self.mcp = {f: preparer_mcp(ctx, self.by0[f"{f}_mcp"], SC.plans(self.by0[f"{f}_mcp"])) for f in DOIGTS5}
        ch = self.by0["pouce_ip"]
        self.pouce_ip = preparer_commissure(ctx, ch, SC.plans(ch), lambda a: ctx.k_porte(ch, a))
        # § 14 (point 2) : l'IPP de l'auriculaire mesurée EXACTEMENT par la règle de la commissure (§ 6.2), orientation
        # des doigts longs (la radio-cubitale, § 1.5) — elle n'avait qu'une borne basse (§ 7.2)
        cha = self.by0["auriculaire_ipp"]
        self.auriculaire_ipp = preparer_commissure(ctx, cha, SC.plans(cha), lambda a: axes_plan(a, ctx.e_v)[0])

    def auriculaire_ipp_exacte(self, chs, m, rond=False):
        """§ 14 : excès exact de l'IPP de l'auriculaire (§ 6.2) pour une géométrie de B5 donnée."""
        ch = {c["nom"]: c for c in chs}["auriculaire_ipp"]
        h = SC.rayons_charniere(ch, SC.plans(self.by0["auriculaire_ipp"]))
        if rond:
            h = section_ronde(h)
        x = evaluer_commissure(self.auriculaire_ipp, h, m)
        x["statut"] = "mesuree"
        x["regle"] = "§ 6.2 (commissure, mesure exacte) — § 14"
        x["h_diag_max_cm"] = float(np.nanmax(h[:, DIAG]))
        return x

    def evaluer(self, chs, m, psi=0.0, rond=False):
        """rond=True : § 8, la limite « section ronde » — h écrêté, plan par plan, au plus grand de ses rayons dans les
        axes (θ = 0, 90, 180, 270°) : ce que donnerait une section devenue ronde sans rien réduire dans les axes."""
        by = {c["nom"]: c for c in chs}
        out = {}
        for nom, ch in by.items():
            xi = SC.plans(self.by0[nom])
            h = SC.tourner(SC.rayons_charniere(ch, xi), psi) if psi else SC.rayons_charniere(ch, xi)
            if rond:
                h = section_ronde(h)
            if ch["joint"] == "mcp":
                f = ch["doigt"]
                vs = {v: (self.mcp[v], by[f"{v}_mcp"]) for v in VOISINES[f]}
                out[nom] = evaluer_mcp(self.mcp[f], ch, h, m, vs)
                out[nom]["regle"] = "§ 6.1 (MCP)"
            elif nom == "pouce_ip":
                out[nom] = evaluer_commissure(self.pouce_ip, h, m)
                out[nom]["statut"] = "mesuree"
                out[nom]["regle"] = "§ 6.2 (commissure, mesure exacte)"
            elif nom in self.peau:
                s, ok = self.peau[nom]
                if ok.all():
                    x = SC.exces(h, s, m)
                    x["statut"] = "mesuree"
                    x["regle"] = "§ 2"
                else:
                    x = SC.exces(h[ok], s[ok], m)
                    x["statut"] = "borne_basse"
                    x["regle"] = "§ 6.2 : borne basse >= m suffisante, non remesurée"
                    x["tient"] = False if x["exces_cm"] > 0 else None
                out[nom] = x
            out[nom]["h_diag_max_cm"] = float(np.nanmax(h[:, DIAG]))
        return out


TH_DEG = np.degrees(SC.thetas())
DIAG = np.array([min(abs(((t - c) + 180) % 360 - 180) for c in (45, 135, 225, 315)) <= 22.5 for t in TH_DEG])
AXES_IDX = [0, 18, 36, 54]          # θ = 0, 90, 180, 270° : k, e_w, −k, −e_w


def section_ronde(h):
    """§ 8.2 : h écrêté, plan par plan, au plus grand de ses rayons dans les axes (la limite « section ronde »)."""
    ax = h[:, AXES_IDX]
    rr = np.where(np.isnan(ax).all(1), np.inf, np.nanmax(np.where(np.isnan(ax), -np.inf, ax), axis=1))
    return np.where(np.isnan(h), np.nan, np.minimum(h, rr[:, None]))


def params_sans_reduction():
    """B5 avec le congé (§ 8.5) et SANS la réduction dans les axes (§ 14) : la géométrie des §§ 8 et 13, relue à
    l'identique après le point 2."""
    import dataclasses
    from fr3d.articulations import b5_main as B5
    return dataclasses.replace(B5.PARAMS, reductions_axes=()) if hasattr(B5.PARAMS, "reductions_axes") else B5.PARAMS


def params_sans_conge():
    """B5 tel qu'à 3f93800 : aucun congé (les §§ 4 et 7 sont la géométrie d'avant le congé)."""
    import dataclasses
    p = params_sans_reduction()
    return dataclasses.replace(p, conges_joues=()) if hasattr(p, "conges_joues") else p


def params_conge(conges):
    import dataclasses
    return dataclasses.replace(params_sans_reduction(), conges_joues=tuple(sorted(conges.items())))


def grille_conge():
    """§ 8 : rayons de congé essayés, 0 à l'épaisseur de la joue (le congé maximal), au pas de 0,01 cm."""
    from fr3d.articulations import b5_main as B5
    n = int(round(B5.PARAMS.charniere.epaisseur_joue / PAS_CONGE_CM))
    return [round(i * PAS_CONGE_CM, 2) for i in range(n + 1)]


PAS_CONGE_CM = 0.01


def _e(x):
    return x.get("exces_cm") if x.get("statut") in ("mesuree", "borne_basse") else None


def revision2(rv, sans_conge):
    # § 9 : la marge vient du maillage (côté gauche, la source), par la règle unique de SC
    med = {c: float(np.median(r.ctx.aretes_main)) for c, (r, _) in rv.items()}
    m = SC.marge_depuis_maillage(rv["G"][0].ctx.aretes_main)
    out = {"marge_cm": m, "sections": "docs/FR3DV2-30-sections-charnieres.md §§ 6 à 9",
           "marge": {"marge_cm": m, "mediane_aretes_main_cm": {c: round(v, 6) for c, v in med.items()},
                     "aretes_main": {c: int(len(r.ctx.aretes_main)) for c, (r, _) in rv.items()},
                     "source": "G",
                     "regle": "fr3d.checks.sections_charnieres.marge_depuis_maillage : médiane des arêtes de la main "
                              "de peau, arrondie au centième ; vient du maillage, pas de l'anatomie (§ 9)",
                     "marge_droite_si_source_D": SC.marge_depuis_maillage(rv["D"][0].ctx.aretes_main)}}
    for cote, (r, chs) in rv.items():
        journal(f"{cote} révision 2 : avant")
        av = r.evaluer(chs, m)
        o = {"avant": {n: resume(x) for n, x in av.items()},
             "avant_section_ronde": {n: resume(x) for n, x in r.evaluer(chs, m, rond=True).items()}}
        # sensibilités, avant (§ 6.1 : station ± 0,3, axe du poignet à la base ; § 6.2 : orientations)
        sens = {}
        for f in DOIGTS5:
            ch = r.by0[f"{f}_mcp"]
            xi = SC.plans(ch)
            h = SC.rayons_charniere(ch, xi)
            for lab, kw in (("station_-0.3", {"dec": -0.3}), ("station_+0.3", {"dec": 0.3}),
                            ("axe_poignet_base", {"axe_alt": True})):
                pr = preparer_mcp(r.ctx, ch, xi, **kw)
                prv = {v: (preparer_mcp(r.ctx, r.by0[f"{v}_mcp"], SC.plans(r.by0[f"{v}_mcp"]), **kw), r.by0[f"{v}_mcp"])
                       for v in VOISINES[f]}
                x = evaluer_mcp(pr, ch, h, m, prv)
                sens.setdefault(f"{f}_mcp", {})[lab] = resume({k: x.get(k) for k in ("statut", "exces_cm", "E_voisine_cm",
                                                                                     "terme", "tient")})
            ori = []
            for psi in np.arange(0.0, 180.0, SC.PAS_ORIENTATION_DEG):
                x = evaluer_mcp(r.mcp[f], ch, SC.tourner(h, psi), m, {})
                if x["statut"] == "mesuree":
                    ori.append(x["E_peau"]["exces_cm"])
            sens[f"{f}_mcp"]["orientations_E_peau_min_max_cm"] = [r4(min(ori)), r4(max(ori))] if ori else None
        ch = r.by0["pouce_ip"]
        h = SC.rayons_charniere(ch, SC.plans(ch))
        ori = [evaluer_commissure(r.pouce_ip, SC.tourner(h, psi), m)["exces_cm"]
               for psi in np.arange(0.0, 180.0, SC.PAS_ORIENTATION_DEG)]
        sens["pouce_ip"] = {"orientations_exces_min_max_cm": [r4(min(ori)), r4(max(ori))],
                            "orientations_verdict_change": (min(ori) <= 0) != (max(ori) <= 0)}
        # § 6.2 : l'axe porté du pouce contre l'axe local de la peau (contrôle de lecture, pas un seuil — § 10)
        ctx = r.ctx
        aB = ctx.base_axe["pouce"][1]
        sens["pouce_axe_porte"] = {
            "angle_a_B5_porte_vs_axe_peau_base_deg": r4(math.degrees(math.acos(min(1.0, abs(float(
                unit(ctx.R @ r.by0["pouce_mcp"]["a"]) @ aB)))))),
            "angle_k_B5_porte_vs_plan_section_deg": r4(math.degrees(math.asin(min(1.0, abs(float(
                unit(ctx.R @ r.by0["pouce_mcp"]["k"]) @ aB))))))}
        o["sensibilites_avant"] = sens
        o["jeu_b5_mcp_cm"] = jeu_b5_mcp(chs)
        out[cote] = o
        for n, x in av.items():
            journal(f"{cote} avant {n} : {x.get('statut')} E {_e(x)}")
    if sans_conge:
        return out
    # § 8 : le congé, charnière par charnière
    from fr3d.articulations import b5_main as B5
    noms = [n for n in rv["G"][0].by0]
    grille = grille_conge()
    tables = {}
    for cote, (r, chs) in rv.items():
        cb = "L" if cote == "G" else "R"
        g = {n: [] for n in noms}
        for f in grille:
            res = r.evaluer(SC.toutes(cb, params_conge({n: f for n in noms})), m)
            for n in noms:
                g[n].append({"conge_cm": f, "statut": res[n].get("statut"), "exces_cm": r4(_e(res[n])),
                             "h_diag_max_cm": r4(res[n]["h_diag_max_cm"])})
        tables[cote] = g
        out[cote]["grille_conge"] = g
        journal(f"{cote} grille du congé faite")
    selection = {}
    for n in noms:
        par_cote = {}
        for cote in ("G", "D"):
            ok = [x["conge_cm"] for x in tables[cote][n] if x["statut"] == "mesuree" and x["exces_cm"] is not None
                  and x["exces_cm"] <= 0.0]
            par_cote[cote] = min(ok) if ok else None
        tient = all(v is not None for v in par_cote.values())
        f = max(par_cote.values()) if tient else grille[-1]
        selection[n] = {"conge_cm": f, "tient_avec_conge": tient, "plus_petit_conge_qui_tient": par_cote,
                        "critere": ("plus petit rayon de la grille (pas 0,01 cm) où l'excès est ≤ 0 des deux côtés"
                                    if tient else "aucun rayon de la grille ne fait tenir la charnière : congé maximal "
                                    "(épaisseur de la joue), la charnière s'arrête là")}
    out["selection"] = selection
    voulu = tuple(sorted((n, s["conge_cm"]) for n, s in selection.items() if s["conge_cm"] > 0))
    out["b5_porte_la_selection"] = tuple(sorted(B5.PARAMS.conges_joues)) == voulu
    p_conge = params_sans_reduction()     # § 8.5 : B5 avec le congé, avant la réduction du § 14 (relu à l'identique)
    for cote, (r, chs) in rv.items():
        cb = "L" if cote == "G" else "R"
        ap = r.evaluer(SC.toutes(cb, p_conge), m)
        out[cote]["apres"] = {n: resume(x) for n, x in ap.items()}
        out[cote]["apres_section_ronde"] = {n: resume(x) for n, x in
                                            r.evaluer(SC.toutes(cb, p_conge), m, rond=True).items()}
        for n, x in ap.items():
            journal(f"{cote} après {n} : congé {selection[n]['conge_cm']} E {_e(x)}")
    return out


def rayons_axes(ch, xi):
    """§ 14 : la plus grande étendue de la charnière dans ses axes, sur sa tranche : le long de k (θ = 0 / 180°) et de
    e_w (θ = 90 / 270°)."""
    h = SC.rayons_charniere(ch, xi)
    return {"k_cm": r4(np.nanmax(h[:, [0, 36]])), "e_w_cm": r4(np.nanmax(h[:, [18, 54]])),
            "diagonal_cm": r4(np.nanmax(h[:, DIAG]))}


def reduction_axes(rv, m):
    """§ 14 (point 2) : la réduction dans les axes des IPP et de l'IP du pouce. Limite ronde de chaque charnière avec B5
    au congé et sans réduction (§ 8.5 ; IPP de l'auriculaire : mesure exacte, § 6.2), valeur retenue par la règle
    unique (`SC.reduction_depuis_limite_ronde`), puis l'excès avec B5 tel qu'il est (réduction portée par
    `Parametres.reductions_axes`)."""
    from fr3d.articulations import b5_main as B5
    p_av = params_sans_reduction()
    out = {"charnieres": list(SC.CHARNIERES_REDUITES),
           "regle": "fr3d.checks.sections_charnieres.reduction_depuis_limite_ronde : limite ronde (§ 8.5), maximum des "
                    "deux côtés, arrondie au 0,01 cm supérieur ; retirée sur k et sur e_w (§ 14)",
           "auriculaire_ipp": "mesure exacte par la règle de la commissure (§ 6.2), au lieu de la borne basse du § 7.2"}
    lim = {}
    for cote, (r, chs) in rv.items():
        cb = "L" if cote == "G" else "R"
        ch_av, ch_ap = SC.toutes(cb, p_av), SC.toutes(cb, B5.PARAMS)
        by_av, by_ap = {c["nom"]: c for c in ch_av}, {c["nom"]: c for c in ch_ap}
        res = {"avant": r.evaluer(ch_av, m), "avant_section_ronde": r.evaluer(ch_av, m, rond=True),
               "apres": r.evaluer(ch_ap, m), "apres_section_ronde": r.evaluer(ch_ap, m, rond=True)}
        for k, chs_ in (("avant", ch_av), ("apres", ch_ap)):
            for rond in (False, True):
                cle = k + ("_section_ronde" if rond else "")
                res[cle]["auriculaire_ipp"] = r.auriculaire_ipp_exacte(chs_, m, rond)
        o = {}
        for n in SC.CHARNIERES_REDUITES:
            xi = SC.plans(r.by0[n])
            o[n] = {k: resume(v[n]) for k, v in res.items()}
            o[n]["rayons_axes_avant"] = rayons_axes(by_av[n], xi)
            o[n]["rayons_axes_apres"] = rayons_axes(by_ap[n], xi)
            o[n]["tranche_xi_cm_apres"] = [r4(by_ap[n]["xi_min"]), r4(by_ap[n]["xi_max"])]
            lim[(cote, n)] = res["avant_section_ronde"][n]["exces_cm"]
            journal(f"{cote} § 14 {n} : limite ronde {lim[(cote, n)]:.4f} ; après réduction E "
                    f"{res['apres'][n]['exces_cm']:.4f} (ronde {res['apres_section_ronde'][n]['exces_cm']:.4f})")
        out[cote] = o
    sel = {}
    ch = B5.PARAMS.charniere
    contact = ch.distance_pont * math.cos(math.radians(ch.angle_bec))   # le bec touche le pont à cette distance
    for n in SC.CHARNIERES_REDUITES:
        g, d = lim[("G", n)], lim[("D", n)]
        v = SC.reduction_depuis_limite_ronde([g, d])
        sel[n] = {"limite_ronde_cm": {"G": r4(g), "D": r4(d)}, "reduction_cm": v,
                  "epaisseur_joue_restante_cm": r4(ch.epaisseur_joue - v), "bout_des_becs_cm": r4(ch.distance_pont - v),
                  "contact_bec_pont_cm": r4(contact)}
        # interdit (Pepper) : toucher une butée. Un bec qui n'atteint plus le pont supprime la butée : non appliquée
        if ch.distance_pont - v <= contact or v >= ch.epaisseur_joue:
            sel[n]["non_appliquee"] = True
            sel[n]["raison"] = (f"le bout des becs ({ch.distance_pont - v:.3f} cm) n'atteindrait plus le pont (contact à "
                                f"{contact:.3f} cm) : la butée disparaîtrait ; réduction maximale qui garde la butée sur "
                                f"e_w : {ch.distance_pont - contact:.3f} cm — à la décision de Pepper")
    out["selection"] = sel
    voulu = {n: s["reduction_cm"] for n, s in sel.items() if s["reduction_cm"] > 0 and not s.get("non_appliquee")}
    out["b5_porte_la_selection"] = dict(getattr(B5.PARAMS, "reductions_axes", ())) == voulu
    return out


def anomalies_rayons(chs):
    """§ 2 (révision 1) : même dessin, même h. Le dessin d'une charnière = la `Charniere` commune ET les butées de son
    articulation (les becs sont posés à butée + angle de bec) : on compare donc les charnières d'une même articulation
    des quatre doigts longs (MCP entre elles, IPP entre elles, IPD entre elles), à 1e-6 cm. Les deux charnières du pouce
    ont chacune leurs butées (60,5° / 80,5°) : pas de partenaire de même dessin, dit, pas comparé."""
    out = []
    xi = np.linspace(-0.9, 0.62, 39)
    for j in ("mcp", "ipp", "ipd"):
        groupe = [c for c in chs if c["doigt"] != "pouce" and c["joint"] == j]
        ref = np.nan_to_num(SC.rayons_charniere(groupe[0], xi), nan=-1.0)
        for ch in groupe[1:]:
            dmax = float(np.abs(np.nan_to_num(SC.rayons_charniere(ch, xi), nan=-1.0) - ref).max())
            if dmax > 1e-6:
                out.append(f"{ch['nom']} : h diffère de {groupe[0]['nom']} de {dmax:.6f} cm")
    return out


def main():
    from fr3d.blender import exploration_dummy13 as ex
    a = arguments()
    sc = ex.scene_vide()
    s_obj, _, s_info = ex.silhouette(sc, Path(a.bundle), 2)
    me = s_obj.data
    me.calc_loop_triangles()
    tri = [tuple(t.vertices) for t in me.loop_triangles]
    co = np.array([tuple(v.co) for v in me.vertices])
    journal(f"silhouette : {len(co)} sommets, {len(tri)} triangles")
    ms = json.loads((RACINE / "fr3d/exploration/mesures_silhouette.json").read_text(encoding="utf-8"))
    lp = json.loads((RACINE / "fr3d/articulations/longueurs_phalanges.json").read_text(encoding="utf-8"))
    art = {"ticket": "FR3DV2-30", "sha_reference": "3f93800",
           "section": "docs/FR3DV2-30-sections-charnieres.md §§ 1 à 3 (méthode), § 4 (chiffres), §§ 6 à 10 (révision 2)",
           "nature": "§§ 1 à 7 : mesure sur B5 sans congé (3f93800) ; § 8 : congé des joues (Parametres.conges_joues) ; "
                     "aucun rayon dans l'axe, aucune butée, aucune longueur, aucune amplitude modifiés",
           "silhouette": s_info, "script": "fr3d/blender/sections_charnieres.py",
           "regle": {"pas_plan_cm": SC.PAS_PLAN_CM, "directions": SC.N_DIRECTIONS,
                     "rayon_max_peau_cm": SC.RAYON_MAX_PEAU_CM, "demi_fenetre_axe_cm": SC.DEMI_FENETRE_AXE_CM,
                     "decalage_station_cm": SC.DECALAGE_STATION_CM, "bruit_peau_cm": SC.BRUIT_PEAU_CM,
                     "marge_retenue_cm": SC.MARGE_PASSE1_CM, "marges_cm": SC.MARGES_PASSE1_CM,
                     "asymetrie_miroir_d13_cm": SC.ASYMETRIE_MIROIR_D13_CM}}
    chs_g = None
    p0 = params_sans_conge()
    rv = {}
    for cote, cle in (("G", "details_silhouette"), ("D", "details_silhouette_cote_droit")):
        c_ = co if cote == "G" else co * np.array([-1.0, 1.0, 1.0])
        bouts = {f: lp["peau"][cote]["doigts"][f]["bout_s"] for f in DOIGTS5}
        art[cote], chs, ctx, peau = mesurer_cote(c_, tri, ms[cle], bouts, cote, p0)
        chs_g = chs_g or chs
        rv[cote] = (Revision2(ctx, chs, peau), chs)
    art["anomalies_rayons"] = anomalies_rayons(chs_g)
    art["revision2"] = revision2(rv, a.sans_conge)
    art["station_mcp"] = station_mcp(rv, art["revision2"]["marge_cm"])   # § 13 (point 1)
    if not a.sans_conge:
        art["reduction_axes"] = reduction_axes(rv, art["revision2"]["marge_cm"])   # § 14 (point 2)
    # écart G − D de l'excès (marge retenue), contre l'asymétrie miroir de Dummy 13
    k = f"{SC.MARGE_PASSE1_CM:.2f}"
    gd = {}
    for nom, eg in art["G"]["charnieres"].items():
        ed = art["D"]["charnieres"][nom]
        if eg["statut"] == ed["statut"] == "mesuree":
            x = eg["par_marge"][k]["exces_cm"] - ed["par_marge"][k]["exces_cm"]
            gd[nom] = {"G_moins_D_cm": r4(x), "au_dessus_asymetrie_miroir": abs(x) > SC.ASYMETRIE_MIROIR_D13_CM}
    art["ecart_G_D"] = gd
    art["duree_s"] = round(time.time() - DEBUT, 1)
    Path(a.sortie).write_text(json.dumps(art, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    journal(f"écrit {a.sortie} ; anomalies rayons : {art['anomalies_rayons']}")


if __name__ == "__main__":
    main()

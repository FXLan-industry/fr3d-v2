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
        sv = set(np.asarray(branche["sommets"]).tolist())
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
                 "e_ws_vers_index_cos": float(unit(np.cross(e_l, a)) @ unit(cible - (cible @ a) * a))}


# ------------------------------------------------------------------------------------------------ par côté
def mesurer_cote(co, tri, ds, bouts_ref, cote):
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
    chs = SC.toutes("L" if cote == "G" else "R")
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
        e["plans_exploitables"] = n_ok
        e["causes_par_plan"] = {c: causes.count(c) for c in set(causes)}
        if n_ok < len(xi):
            e.update({"statut": "sans_peau_exploitable",
                      "cause": "+".join(sorted(set(c for c in causes if c != "ok"))),
                      "station_bord_proximal_au_dela_de_la_commissure_cm": r4(ch["sigma_J"] - xi[0] - d.longueur)})
            ok = np.array([c == "ok" for c in causes])
            if ok.any():
                # révision 1, 2 : borne basse prouvée sur les plans exploitables (pas une estimation)
                e["plans_exploitables_xi_cm"] = [r4(xi[ok].min()), r4(xi[ok].max())]
                e["borne_basse_exces_cm"] = {}
                for m in SC.MARGES_CM:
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
        for m in SC.MARGES_CM:
            x = SC.exces(h, s, m)
            x["xi_cm"] = r4(xi[x["plan"]])
            x["lieu"] = SC.lieu(x["theta_deg"])
            x["controle_rayon_plus_marge_moins_peau"] = abs(x["rayon_cm"] + m - x["peau_cm"] - x["exces_cm"]) < 1e-9
            e["par_marge"][f"{m:.2f}"] = {k: (r4(v) if isinstance(v, float) else v) for k, v in x.items()}
        m0 = SC.MARGE_RETENUE_CM
        ori = [SC.exces(SC.tourner(h, psi), s, m0)["exces_cm"] for psi in np.arange(0.0, 180.0, SC.PAS_ORIENTATION_DEG)]
        e["orientations_exces_min_max_cm"] = [r4(min(ori)), r4(max(ori))]
        e["orientations_verdict_change"] = (min(ori) <= 0.0) != (max(ori) <= 0.0)
        sens = {}
        for dec in (-SC.DECALAGE_STATION_CM, SC.DECALAGE_STATION_CM):
            s2, c2, _, _ = peau_plans(d, ch["sigma_J"] - xi + dec, e_l)
            if any(c != "ok" for c in c2):
                sens[f"{dec:+.1f}"] = {"statut": "sans_peau_exploitable", "causes": {c: c2.count(c) for c in set(c2)}}
            else:
                sens[f"{dec:+.1f}"] = {"exces_cm": r4(SC.exces(h, s2, m0)["exces_cm"])}
        e["station_decalee"] = sens
        E = e["par_marge"][f"{m0:.2f}"]["exces_cm"]
        e["station_verdict_change"] = any(("exces_cm" in v) and ((v["exces_cm"] <= 0) != (E <= 0)) for v in sens.values())
        out["charnieres"][ch["nom"]] = e
        journal(f"{cote} {ch['nom']} : E = {E} cm ({e['par_marge'][f'{m0:.2f}']['lieu']}, "
                f"r {e['par_marge'][f'{m0:.2f}']['rayon_cm']} / peau {e['par_marge'][f'{m0:.2f}']['peau_cm']}), "
                f"r_in {e['rayon_inscrit_peau_cm']}, orientations {e['orientations_exces_min_max_cm']}, station {sens}")
    return out, chs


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
           "section": "docs/FR3DV2-30-sections-charnieres.md §§ 1 à 3 (méthode), § 4 (chiffres)",
           "nature": "mesure : aucun rayon, aucune section, aucune butée, aucune longueur modifiés",
           "silhouette": s_info, "script": "fr3d/blender/sections_charnieres.py",
           "regle": {"pas_plan_cm": SC.PAS_PLAN_CM, "directions": SC.N_DIRECTIONS,
                     "rayon_max_peau_cm": SC.RAYON_MAX_PEAU_CM, "demi_fenetre_axe_cm": SC.DEMI_FENETRE_AXE_CM,
                     "decalage_station_cm": SC.DECALAGE_STATION_CM, "bruit_peau_cm": SC.BRUIT_PEAU_CM,
                     "marge_retenue_cm": SC.MARGE_RETENUE_CM, "marges_cm": SC.MARGES_CM,
                     "asymetrie_miroir_d13_cm": SC.ASYMETRIE_MIROIR_D13_CM}}
    chs_g = None
    for cote, cle in (("G", "details_silhouette"), ("D", "details_silhouette_cote_droit")):
        c_ = co if cote == "G" else co * np.array([-1.0, 1.0, 1.0])
        bouts = {f: lp["peau"][cote]["doigts"][f]["bout_s"] for f in DOIGTS5}
        art[cote], chs = mesurer_cote(c_, tri, ms[cle], bouts, cote)
        chs_g = chs_g or chs
    art["anomalies_rayons"] = anomalies_rayons(chs_g)
    # écart G − D de l'excès (marge retenue), contre l'asymétrie miroir de Dummy 13
    k = f"{SC.MARGE_RETENUE_CM:.2f}"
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

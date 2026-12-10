"""FR3DV2-30 § 15 — le facteur d'échelle s d'une charnière, MESURÉ contre la peau locale (docs/FR3DV2-30-sections-
charnieres.md § 15).

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/echelle_charnieres.py -- \
        --bundle <dossier>/human_base_meshes_bundle.blend --famille ipp|ipd|mcp \
        [--sortie fr3d/articulations/sections_charnieres.json]

Pour chaque charnière de la famille, B5 tel qu'il est (les familles déjà mises à l'échelle comprises), on cherche le plus
grand s (le même des deux côtés) qui donne au moins la marge (0,21 cm, § 9) dans toutes les directions θ — l'excès
E(s) ≤ 0 des deux côtés, avec la règle de mesure de la charnière (§ 2 / § 6.1 / § 6.2) : estimation de départ (excès
à s = 1 rapporté au rayon du point critique), DICHOTOMIE sur s au 0,001, puis ARRONDI AU 0,01 INFÉRIEUR
(`SC.echelle_retenue`), et le verdict à la mesure : E(s retenu) ≤ 0 des deux côtés, et E > 0 à chaque s plus grand de la
grille au 0,01 (sinon c'est dit). Garde-fou : aucune pièce sous `B5.PLANCHER_EPAISSEUR_CM` — une charnière qui demande
moins est PUBLIÉE avec son chiffre et NON retenue. La peau est lue une fois par côté (comme
`fr3d/blender/sections_charnieres.py`, dont ce script reprend la lecture). La clé `echelle.<famille>` de l'artefact est
écrite (les autres clés sont gardées telles quelles).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from dataclasses import replace
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import numpy as np  # noqa: E402

from fr3d.articulations import b5_main as B5  # noqa: E402
from fr3d.blender import sections_charnieres as SB  # noqa: E402
from fr3d.checks import sections_charnieres as SC  # noqa: E402

DEBUT = time.time()
S_MIN = 0.30          # borne basse de la recherche (en dessous : « ne tient à aucun s cherché », dit)


def journal(msg):
    print(f"[echelle {time.time() - DEBUT:7.1f} s] {msg}", flush=True)


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--bundle", required=True)
    p.add_argument("--famille", required=True, choices=sorted(SC.FAMILLES_ECHELLE))
    p.add_argument("--sortie", default=str(RACINE / "fr3d/articulations/sections_charnieres.json"))
    return p.parse_args(argv)


def params_avec(echelles: dict):
    """B5.PARAMS avec ces échelles en plus (ou à la place) des siennes ; s = 1 retiré (= absente)."""
    e = dict(B5.PARAMS.echelles_charnieres)
    e.update(echelles)
    return replace(B5.PARAMS, echelles_charnieres=tuple(sorted((k, v) for k, v in e.items() if v != 1.0)))


class Mesureur:
    """Un côté : la peau (Revision2 de sections_charnieres.py) et, pour les MCP, les stations lues sur l'axe de P1."""

    def __init__(self, r, cote):
        self.r, self.cote, self.cb = r, cote, ("L" if cote == "G" else "R")
        self.mcp_p1, self.mcp_repli = {}, {}
        ctx = r.ctx
        for f in SB.LONGS:
            ch0 = r.by0[f"{f}_mcp"]
            self.mcp_repli[f] = {lab: SB.preparer_mcp(ctx, ch0, SC.plans(ch0), lecture=lab)
                                 for lab in ("base", "poignet_base")}
            self.mcp_p1[f] = (SB.preparer_mcp(ctx, ch0, SC.plans(ch0), lecture="p1")
                              if ctx.p1[(f, "p1")] is not None else None)

    def exces(self, nom, echelles, m, p=None):
        """Excès de la charnière `nom` (règle de sa mesure) pour B5 avec `echelles` — ou pour les paramètres `p` tels
        quels s'ils sont donnés (FR3DV2-30 § 16, charnière compacte)."""
        r = self.r
        p = p if p is not None else params_avec(echelles)
        pm = SC.pieces_montees(self.cb, p)
        d, j = nom.rsplit("_", 1)
        ch = SC.charniere(pm, d, j)
        xi = SC.plans(r.by0[nom])
        if nom == "auriculaire_ipp":
            x = r.auriculaire_ipp_exacte([ch], m)
            x["regle"] = "§ 6.2 (commissure, mesure exacte)"
        elif nom == "pouce_ip":
            x = SB.evaluer_commissure(r.pouce_ip, SC.rayons_charniere(ch, xi), m)
            x["statut"], x["regle"] = "mesuree", "§ 6.2 (commissure, mesure exacte)"
        elif j == "mcp":
            # § 13 : station lue sur l'axe de P1 ; voisine dont P1 n'est pas lisible posée par les deux autres lectures
            # (« base », « poignet_base ») : l'excès retenu est le PIRE des deux
            h = SC.rayons_charniere(ch, xi)
            variantes = {}
            for lab in ("base", "poignet_base"):
                vs = {}
                for v in SB.VOISINES[d]:
                    prep_v = self.mcp_p1[v] if self.mcp_p1[v] is not None else self.mcp_repli[v][lab]
                    vs[v] = (prep_v, SC.charniere(pm, v, "mcp"))
                variantes[lab] = SB.evaluer_mcp(self.mcp_p1[d], ch, h, m, vs)
            pire = max(variantes.values(), key=lambda y: y["exces_cm"])
            x = {"exces_cm": pire["exces_cm"], "tient": pire["exces_cm"] <= 0.0, "statut": pire["statut"],
                 "terme": pire["terme"], "E_peau": pire["E_peau"], "E_voisine_cm": pire["E_voisine_cm"],
                 "variantes": {k: {"exces_cm": y["exces_cm"], "E_voisine_cm": y["E_voisine_cm"], "terme": y["terme"],
                                   "voisines_g_min_cm": {a: b["g_min_cm"] for a, b in y["voisines"].items()}}
                               for k, y in variantes.items()},
                 "regle": "§ 6.1 / § 13 (MCP, station sur l'axe de P1 ; voisine non lisible : pire des deux lectures)"}
        else:
            s, ok = r.peau[nom]
            h = SC.rayons_charniere(ch, xi)
            x = SC.exces(h if ok.all() else h[ok], s if ok.all() else s[ok], m)
            x["statut"] = "mesuree" if ok.all() else "borne_basse"
            x["regle"] = "§ 2" if ok.all() else "§ 6.2 : borne basse"
        h = SC.rayons_charniere(ch, xi)
        x["rayons_axes"] = {"k_cm": float(np.nanmax(h[:, [0, 36]])), "e_w_cm": float(np.nanmax(h[:, [18, 54]])),
                            "diagonal_cm": float(np.nanmax(h[:, SB.DIAG]))}
        if "theta_deg" in x:
            x["lieu"] = SC.lieu(x["theta_deg"])
        return x


def resume(x):
    return SB.resume({k: v for k, v in x.items() if k not in ("plan", "direction")})


def chercher(mes, nom, m, lies):
    """Le plus grand s, le même des deux côtés, avec E ≤ 0 des deux côtés. `lies` : charnières qui reçoivent le même s
    (auriculaire MCP, provisoire, avec l'annulaire)."""
    cache = {}

    def E(s):
        s = round(s, 6)
        if s not in cache:
            ech = {n: s for n in (nom,) + lies}
            cache[s] = {c: mes[c].exces(nom, ech, m) for c in ("G", "D")}
        return cache[s]

    def pire(s):
        return max(E(s)[c]["exces_cm"] for c in ("G", "D"))

    e1 = E(1.0)
    out = {"a_s_1": {c: resume(e1[c]) for c in ("G", "D")}}
    # estimation de départ : l'excès ramené au rayon du point critique (homothétie centrée sur J : h -> s h)
    est = {c: (1.0 - e1[c]["exces_cm"] / e1[c]["rayon_cm"]) if e1[c].get("rayon_cm") else None for c in ("G", "D")}
    out["estimation_depart"] = {c: (round(v, 4) if v is not None else None) for c, v in est.items()}
    if pire(1.0) <= 0.0:
        out.update({"s_dichotomie": 1.0, "s_retenu": 1.0, "tient_sans_echelle": True})
        return out, cache
    if pire(S_MIN) > 0.0:
        out.update({"s_dichotomie": None, "s_retenu": None,
                    "cause": f"aucun s ≥ {S_MIN} ne fait tenir la charnière (E({S_MIN}) = {pire(S_MIN):.4f})"})
        return out, cache
    lo, hi = S_MIN, 1.0                      # E(lo) ≤ 0 < E(hi)
    trace = []
    while hi - lo > SC.PAS_DICHOTOMIE_ECHELLE + 1e-12:
        mid = round((lo + hi) / 2.0, 6)
        e = pire(mid)
        trace.append([mid, round(e, 5)])
        if e <= 0.0:
            lo = mid
        else:
            hi = mid
    s_star = round(lo, 3) if pire(round(lo, 3)) <= 0.0 else lo
    s_ret = SC.echelle_retenue(s_star)
    while pire(s_ret) > 0.0 and s_ret > S_MIN:    # le verdict est la mesure : on descend si le retenu ne tient pas
        s_ret = round(s_ret - 0.01, 2)
    plus_grands = [(round(s_ret + 0.01 * i, 2), round(pire(s_ret + 0.01 * i), 5))
                   for i in range(1, int(round((1.0 - s_ret) / 0.01)) + 1)]
    out.update({"dichotomie": trace, "s_dichotomie": s_star, "s_retenu": s_ret,
                "grille_au_dessus": plus_grands,
                "monotone_au_dessus": all(e > 0.0 for _, e in plus_grands)})
    return out, cache


def main():
    from fr3d.blender import exploration_dummy13 as ex
    a = arguments()
    sc = ex.scene_vide()
    s_obj, _, s_info = ex.silhouette(sc, Path(a.bundle), 2)
    me = s_obj.data
    me.calc_loop_triangles()
    tri = [tuple(t.vertices) for t in me.loop_triangles]
    co = np.array([tuple(v.co) for v in me.vertices])
    ms = json.loads((RACINE / "fr3d/exploration/mesures_silhouette.json").read_text(encoding="utf-8"))
    lp = json.loads((RACINE / "fr3d/articulations/longueurs_phalanges.json").read_text(encoding="utf-8"))
    p0 = SB.params_sans_conge()
    mes = {}
    aretes = None
    for cote, cle in (("G", "details_silhouette"), ("D", "details_silhouette_cote_droit")):
        c_ = co if cote == "G" else co * np.array([-1.0, 1.0, 1.0])
        bouts = {f: lp["peau"][cote]["doigts"][f]["bout_s"] for f in SB.DOIGTS5}
        _, chs, ctx, peau = SB.mesurer_cote(c_, tri, ms[cle], bouts, cote, p0)
        mes[cote] = Mesureur(SB.Revision2(ctx, chs, peau), cote)
        aretes = ctx.aretes_main if cote == "G" else aretes
        journal(f"{cote} : peau lue")
    m = SC.marge_depuis_maillage(aretes)
    fam = SC.FAMILLES_ECHELLE[a.famille]
    res = {"famille": a.famille, "marge_cm": m, "silhouette": s_info,
           "b5_echelles_au_depart": dict(B5.PARAMS.echelles_charnieres),
           "regle": "plus grand s, le même des deux côtés, avec E(s) ≤ 0 (marge ≥ m dans toutes les directions θ) "
                    "des deux côtés ; dichotomie au 0,001 depuis [S_MIN ; 1] (estimation de départ publiée), arrondi "
                    "au 0,01 inférieur (SC.echelle_retenue) ; verdict à la mesure ; plancher "
                    f"{B5.PLANCHER_EPAISSEUR_CM} cm d'épaisseur de pièce (B5.epaisseurs_pieces)",
           "charnieres": {}}
    ch_d = B5.PARAMS.charniere
    for nom in fam["charnieres"]:
        lies = tuple(fam.get("lies", {}).get(nom, ()))
        out, cache = chercher(mes, nom, m, lies)
        s = out.get("s_retenu")
        if s is not None:
            ep = B5.epaisseurs_pieces(ch_d, s)
            out["epaisseurs_pieces_cm"] = {k: round(v, 4) for k, v in ep.items()}
            out["epaisseur_min_cm"] = round(min(ep.values()), 4)
            out["diametre_axe_cm"] = round(2.0 * ch_d.rayon_axe * s, 4)
            out["sous_le_plancher"] = min(ep.values()) < B5.PLANCHER_EPAISSEUR_CM - 1e-12
            ap = {c: cache[round(s, 6)][c] for c in ("G", "D")} if round(s, 6) in cache else None
            out["apres"] = {c: resume(ap[c]) for c in ("G", "D")} if ap else None
        out["s_plancher"] = round(B5.PLANCHER_EPAISSEUR_CM / min(B5.epaisseurs_pieces(ch_d, 1.0).values()), 4)
        out["lies"] = list(lies)
        res["charnieres"][nom] = out
        journal(f"{nom} : s* {out.get('s_dichotomie')} -> s {s} ; E(1) G/D "
                f"{out['a_s_1']['G'].get('exces_cm')} / {out['a_s_1']['D'].get('exces_cm')} ; "
                f"après {[(c, x.get('exces_cm')) for c, x in (out.get('apres') or {}).items()]} ; "
                f"plancher {out.get('sous_le_plancher')}")
    res["duree_s"] = round(time.time() - DEBUT, 1)
    art = json.loads(Path(a.sortie).read_text(encoding="utf-8"))
    art.setdefault("echelle", {})[a.famille] = res
    Path(a.sortie).write_text(json.dumps(art, ensure_ascii=False, indent=1, default=float) + "\n", encoding="utf-8")
    journal(f"écrit {a.sortie} (clé echelle.{a.famille})")


if __name__ == "__main__":
    main()

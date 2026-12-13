"""FR3DV2-24, § 9.5 — la chair du coude se croise-t-elle SANS la couche ? Passe Blender (mesure seule, rien n'est
modifié). Définitions, test d'appartenance et tolérance : fr3d/checks/chair_coude.py.

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/chair_coude.py -- --mode prep \
        --sortie <dossier> --env-cache <env_cache de la phase 1> --refs <refs Dummy 13> --bundle <.blend>
    blender ... -- --mode travail --sortie <dossier> --env-cache <env_cache> --taches <lot.json>

`prep` (un processus) : la scène de la phase 1 (`enveloppes.site_scene`, B5 monté, la silhouette du cache) ; les
pièces au repère monde de référence ; une grille de pas 0,5 cm sur la boîte du bras et de l'avant-bras (+ 6 cm), où
chaque nœud reçoit s, d_k (EXACTS) et son site le plus proche ; une grille fine (0,25 cm) près des faces intérieures ;
les sommets du bord de la chair de chaque groupe : peau (silhouette remaillée par voxels au pas 0,25 cm, reposée sur
la silhouette) et faces intérieures (racines de g_G par bissection sur les arêtes de la grille fine).

`travail` (jusqu'à 8 processus) : pour chaque pose, les sommets du bord de chaque groupe ramenés dans le repère de
l'autre ; crible lipschitzien sur la grille, puis δ EXACT des candidats ; chair contre os pièce par pièce.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import kdtree  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

from fr3d.blender import enveloppes as env  # noqa: E402
from fr3d.blender import exploration_dummy13 as ex  # noqa: E402
from fr3d.checks import chair_coude as cc  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402
from fr3d.checks import sous_couche_passe as sp  # noqa: E402
from fr3d.checks import zones_sous_couche as zsc  # noqa: E402

DEBUT = time.time()
GROUPES = {"bras": ("bras.L",), "avant_bras": ("avant_bras.L", "radius.L")}
REPERE = {"bras": "bras.L", "avant_bras": "avant_bras.L"}
# aux poses où B4 (pronation) n'est pas à la référence, le radius ne suit plus l'avant-bras : chaque site de l'avant-bras
# est alors une chair rigide à part (groupe d'un seul site), testée dans son propre repère
PARTIES = {"avant_bras.L": "avant_bras_seul", "radius.L": "radius_seul"}
GROUPES_EVAL = {**GROUPES, "avant_bras_seul": ("avant_bras.L",), "radius_seul": ("radius.L",)}
AUTRE = {"bras": "avant_bras", "avant_bras": "bras"}
PAS_GROSSIER = 0.5
MARGE_BOITE = 6.0
GRAND = 1e3


def journal(msg):
    print(f"[chair_coude {time.time() - DEBUT:7.1f} s pid {os.getpid()}] {msg}", flush=True)


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--mode", required=True, choices=("prep", "travail"))
    p.add_argument("--sortie", required=True)
    p.add_argument("--env-cache", dest="env_cache", required=True)
    p.add_argument("--refs")
    p.add_argument("--bundle")
    p.add_argument("--taches")
    p.add_argument("--pas-fin", dest="pas_fin", type=float, default=cc.PAS_GRILLE_CM)
    p.add_argument("--pas-peau", dest="pas_peau", type=float, default=cc.PAS_GRILLE_CM)
    return p.parse_args(argv)


def npm(M):
    return np.array(M, dtype=float)


# ------------------------------------------------------------------------------------------------ évaluateur exact
class Evaluateur:
    """s (silhouette) et d_k (sites) EXACTS au repère monde de référence ; pièces pièce par pièce."""

    def __init__(self, co_sil, tri_sil, pieces):
        self.sil = BVHTree.FromPolygons(co_sil.tolist(), [list(t) for t in tri_sil], epsilon=0.0)
        self.pieces = {}
        par_site = {}
        for nom, (site, c, t) in pieces.items():
            self.pieces[nom] = {"site": site, "bvh": BVHTree.FromPolygons(c.tolist(), t.tolist(), epsilon=0.0),
                                "lo": c.min(0), "hi": c.max(0), "co": c}
            par_site.setdefault(site, []).append((c, t, nom))
        self.sites = {}
        for s, lst in par_site.items():
            cs, ts, base = [], [], 0
            for c, t, _ in lst:
                cs.append(c)
                ts.append(t + base)
                base += len(c)
            c = np.concatenate(cs)
            self.sites[s] = {"bvh": BVHTree.FromPolygons(c.tolist(), np.concatenate(ts).tolist(), epsilon=0.0),
                             "lo": c.min(0), "hi": c.max(0), "pieces": [n for _, _, n in lst]}
        self.noms_sites = sorted(self.sites)
        self.lo = np.array([self.sites[s]["lo"] for s in self.noms_sites])
        self.hi = np.array([self.sites[s]["hi"] for s in self.noms_sites])

    def dedans_piece(self, nom, p) -> bool:
        pc = self.pieces[nom]
        if np.any(p < pc["lo"]) or np.any(p > pc["hi"]):
            return False
        return env.point_dedans(pc["bvh"], [float(x) for x in p])

    def d_site(self, s, p, limite):
        st = self.sites[s]
        r = st["bvh"].find_nearest(p.tolist(), limite)
        if r[0] is None:
            return limite
        d = r[3]
        if any(self.dedans_piece(nm, p) for nm in st["pieces"]):
            d = -d
        return d

    def s(self, P):
        out = np.empty(len(P))
        for i, p in enumerate(P.tolist()):
            r = self.sil.find_nearest(p)
            out[i] = r[3] if env.point_dedans(self.sil, p) else -r[3]
        return out

    def evaluer(self, P, dedans_seulement=False):
        """-> s, d_dans[groupe], d_hors[groupe] (d_hors = min des sites hors du groupe), site le plus proche.
        `dedans_seulement` : les d_k ne sont cherchés que là où s > 0 (ailleurs GRAND : δ = s, déjà ≤ 0)."""
        n = len(P)
        s = self.s(P)
        ids = {g: [self.noms_sites.index(x) for x in sts] for g, sts in GROUPES_EVAL.items()}
        tous = sorted({i for v in ids.values() for i in v})
        d = np.full((n, len(self.noms_sites)), GRAND)
        # distance à la boîte de chaque site : minorant de d_k (pour l'élagage)
        for i, p in enumerate(P):
            if dedans_seulement and s[i] <= 0:
                continue
            bb = np.linalg.norm(np.maximum(np.maximum(self.lo - p, p - self.hi), 0.0), axis=1)
            for k in tous:
                d[i, k] = self.d_site(self.noms_sites[k], p, GRAND)
            m3 = d[i, tous].min()
            borne = m3 + 2 * cc.PLAFOND_CM + 1.0
            for k in np.argsort(bb).tolist():
                if k in tous:
                    continue
                if bb[k] >= min(borne, d[i].min() + 2 * cc.PLAFOND_CM + 1.0):
                    break
                d[i, k] = self.d_site(self.noms_sites[k], p, borne)
        out_in, out_hors = {}, {}
        for g, ii in ids.items():
            masque = np.ones(len(self.noms_sites), bool)
            masque[ii] = False
            out_in[g] = d[:, ii].min(1)
            out_hors[g] = d[:, masque].min(1)
        proche = np.array(self.noms_sites)[np.argmin(d, 1)]
        return s, out_in, out_hors, proche

    def delta(self, P, groupe):
        s, di, dh, _ = self.evaluer(P)
        return cc.delta(s, di[groupe], dh[groupe])

    def d_site_point(self, s, p, limite):
        """(d signée, gradient de d) au site s ; gradient = signe · (p − plus proche)/|…|."""
        st = self.sites[s]
        r = st["bvh"].find_nearest(p.tolist(), limite)
        if r[0] is None:
            return limite, None
        d = r[3]
        u = (p - np.array(r[0])) / max(d, 1e-12)
        if any(self.dedans_piece(nm, p) for nm in st["pieces"]):
            d, u = -d, -u
        return d, u

    def g_point(self, p, groupe):
        """g_G(p) = min_{k∉G} d_k − min_{k∈G} d_k, et son gradient (presque partout)."""
        ii = [self.noms_sites.index(x) for x in GROUPES[groupe]]
        best_in, u_in = GRAND, None
        for k in ii:
            d, u = self.d_site_point(self.noms_sites[k], p, GRAND)
            if d < best_in:
                best_in, u_in = d, u
        borne = best_in + 2 * cc.PLAFOND_CM + 1.0
        best_out, u_out = borne, None
        bb = np.linalg.norm(np.maximum(np.maximum(self.lo - p, p - self.hi), 0.0), axis=1)
        for k in np.argsort(bb).tolist():
            if k in ii:
                continue
            if bb[k] >= best_out:
                break
            d, u = self.d_site_point(self.noms_sites[k], p, best_out)
            if u is not None and d < best_out:
                best_out, u_out = d, u
        return best_out - best_in, (None if u_out is None or u_in is None else u_out - u_in)

    def poser_faces(self, faces: dict):
        """Les sommets des faces intérieures de chaque groupe (racines de g, prep) : départs de la recherche du point
        le plus proche de la face."""
        self.faces = {}
        for g, F in faces.items():
            kd = kdtree.KDTree(len(F))
            for i, x in enumerate(F.tolist()):
                kd.insert(x, i)
            kd.balance()
            self.faces[g] = (F, kd)

    def _sous_la_face(self, r, groupe):
        """Pousse r juste au-delà de la face (g ≤ 0) le long de −∇g : pas doublés depuis 10⁻⁵ cm jusqu'au premier
        point où g ≤ 0, puis bissection entre le dernier point où g > 0 et lui (pas de pas de Newton : avec un
        gradient presque nul, il sauterait loin). -> r ou None."""
        g, grad = self.g_point(r, groupe)
        if g <= 0:
            return r
        if grad is None or float(grad @ grad) < 1e-12:
            return None
        n = grad / np.linalg.norm(grad)
        t_in, t = 0.0, cc.BISSECTION_CM
        while t < 2.0:
            if self.g_point(r - t * n, groupe)[0] <= 0:
                break
            t_in, t = t, 2 * t
        else:
            return None
        while t - t_in > cc.BISSECTION_CM:
            m = (t + t_in) / 2
            if self.g_point(r - m * n, groupe)[0] <= 0:
                t = m
            else:
                t_in = m
        return r - t * n

    def point_de_face(self, p0, groupe, iterations=8):
        """Le point de la face g = 0 le plus proche de p0 (localement), et sa distance — MAJORANT certain de la distance
        de p0 à la face : le point rendu r vérifie g(r) ≤ 0 alors que g(p0) > 0, donc [p0, r] coupe la face.

        Départ : le sommet de face le plus proche (KD) ; puis projection alternée — r' = projection de p0 sur le plan
        tangent en r (normale ∇g/|∇g|), ramenée sous la face par Newton ; gardée si elle rapproche."""
        F, kd = self.faces[groupe]
        _, j, _ = kd.find(p0.tolist())
        r = self._sous_la_face(F[j].astype(float), groupe)
        if r is None:
            return None
        best = float(np.linalg.norm(r - p0))
        for _ in range(iterations):
            g, grad = self.g_point(r, groupe)
            if grad is None or float(grad @ grad) < 1e-8:
                break
            n = grad / np.linalg.norm(grad)
            r2 = self._sous_la_face(p0 - n * float((p0 - r) @ n), groupe)
            if r2 is None:
                break
            d2 = float(np.linalg.norm(r2 - p0))
            if d2 >= best - 1e-5:
                if d2 < best:
                    r, best = r2, d2
                break
            r, best = r2, d2
        return best

    def delta_encadre(self, P, groupe):
        """(minorant, majorant) de la distance de chaque point de P au bord de la chair du groupe.

        minorant = min(s, g/2) (cc.delta). majorant = min(s, |p − r|), r un point au-delà de la face g = 0, le plus
        proche trouvé (`point_de_face`) : tout segment qui va d'un point de la chair à un point hors de la chair coupe
        son bord, donc |p − r| majore la distance au bord. Pour les points hors de la chair (δ ≤ 0) : majorant =
        minorant. Seul le MAXIMUM du majorant est publié : on parcourt les points par majorant grossier décroissant
        (min(s, distance au sommet de face le plus proche) + 0,01 cm) et on s'arrête quand il ne peut plus battre le
        meilleur ; le sommet du maximum du minorant est toujours traité."""
        s, di, dh, _ = self.evaluer(P)
        lo_ = cc.delta(s, di[groupe], dh[groupe])
        up = lo_.copy()
        dedans = np.nonzero(lo_ > 0)[0]
        if not len(dedans):
            return lo_, up
        F, kd = self.faces[groupe]
        grossier = np.array([min(s[i], kd.find(P[i].tolist())[2] + 0.01, cc.PLAFOND_CM) for i in dedans.tolist()])
        ordre = dedans[np.argsort(-grossier)].tolist()
        k_lo = int(dedans[np.argmax(lo_[dedans])])
        ordre = [k_lo] + [i for i in ordre if i != k_lo]
        borne = dict(zip(dedans.tolist(), grossier.tolist()))
        meilleur = -np.inf
        for i in ordre:
            if borne[i] <= meilleur and i != k_lo:
                break
            d = self.point_de_face(P[i].astype(float), groupe)
            up[i] = min(s[i], cc.PLAFOND_CM, d if d is not None else cc.PLAFOND_CM)
            up[i] = max(up[i], lo_[i])
            meilleur = max(meilleur, up[i])
        return lo_, up

    def certifier(self, y, groupe, R):
        """MINORANT CERTAIN, serré, de la distance de y au bord de la chair du groupe, cherché jusqu'au rayon R (le
        majorant) : grille cubique de pas hv = R/12 (au moins 0,005 cm) centrée en y, ≈ 7 000 nœuds. g est 2-lipschitzien :
        si g(n) > hv·√3, la maille de demi-diagonale hv·√3/2 autour du nœud n est toute dans {g > 0}. Les nœuds sont
        parcourus par distance croissante ; le premier nœud NON certifié borne la distance à la face par
        |n − y| − hv·√3/2. Le résultat est min(s(y), ce rayon) — à hv·√3 près du vrai, par construction."""
        hv = max(R / 12.0, 0.005)
        demi = hv * np.sqrt(3) / 2
        m = int(np.ceil((R + 2 * hv) / hv))
        o = np.indices((2 * m + 1,) * 3).reshape(3, -1).T - m
        r = np.linalg.norm(o * hv, axis=1)
        garde = r <= R + 2 * hv
        o, r = o[garde], r[garde]
        ordre = np.argsort(r, kind="stable")
        D = R + hv
        evals = 0
        for k in ordre.tolist():
            if r[k] - demi >= D:
                break
            g, _ = self.g_point(y + o[k] * hv, groupe)
            evals += 1
            if g <= 2 * demi:
                D = max(0.0, r[k] - demi)
                break
        s = float(self.s(y[None])[0])
        return min(s, D, R), {"pas_cm": round(hv, 5), "noeuds_evalues": evals}

    def profondeur_piece(self, nom, P):
        """Profondeur dans la pièce (> 0 dedans, distance exacte à la pièce seule ; 0 dehors)."""
        pc = self.pieces[nom]
        out = np.zeros(len(P))
        sel = np.nonzero(np.all((P >= pc["lo"]) & (P <= pc["hi"]), axis=1))[0]
        for i in sel.tolist():
            p = P[i]
            if env.point_dedans(pc["bvh"], [float(x) for x in p]):
                out[i] = pc["bvh"].find_nearest(p.tolist())[3]
        return out


def charger_scene_ref(sortie: Path):
    m = np.load(sortie / "scene_ref.npz", allow_pickle=False)
    pieces = {}
    oc = ot = 0
    for nom, site, n1, n2 in zip(m["noms"].tolist(), m["sites"].tolist(), m["n_co"].tolist(), m["n_tri"].tolist()):
        pieces[nom] = (site, m["co"][oc:oc + n1], m["tri"][ot:ot + n2])
        oc, ot = oc + n1, ot + n2
    return Evaluateur(m["co_sil"], m["tri_sil"], pieces)


# ------------------------------------------------------------------------------------------------ prep
def remaillage(co_sil, tri_sil, sil_bvh, pas):
    me = bpy.data.meshes.new("sil_src")
    me.from_pydata(co_sil.tolist(), [], [list(t) for t in tri_sil])
    me.update()
    ob = bpy.data.objects.new("sil_src", me)
    bpy.context.scene.collection.objects.link(ob)
    mo = ob.modifiers.new("remesh", "REMESH")
    mo.mode = "VOXEL"
    mo.voxel_size = pas
    mo.adaptivity = 0.0
    dg = bpy.context.evaluated_depsgraph_get()
    mr = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    mr.calc_loop_triangles()
    co = np.zeros(len(mr.vertices) * 3)
    mr.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    tri = np.array([tuple(t.vertices) for t in mr.loop_triangles], np.int64)
    return co, tri


def mode_prep(a):
    sortie = Path(a.sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    cache = zsc.Cache(a.env_cache)
    if ex.sha256(Path(a.bundle)) != cache.meta["bundle_sha256"]:
        raise SystemExit("bundle ≠ celui du cache de la phase 1 (sha256)")
    sc = env.site_scene(a)
    cin = ce.Cinematique(ce.ddl_depuis_artefacts(RACINE))
    q_ref = cache.q_ref
    noms, sites, cos, tris = [], [], [], []
    for s, site in sorted(sc["sites"].items()):
        T = npm(cin.monde(s, q_ref))
        for e in site.els:
            nom = e.nom if e.nom.endswith((".L", ".R")) or not e.cote else f"{e.nom}.{e.cote}"
            noms.append(nom)
            sites.append(s)
            cos.append(cc.appliquer(T, e.monde(np.eye(4))))
            tris.append(np.asarray(e.tri, np.int64))
    co_sil = np.asarray(sc["co_sil"], float)
    tri_sil = np.asarray(sc["tri_sil"], np.int64)
    np.savez(sortie / "scene_ref.npz", co=np.concatenate(cos), tri=np.concatenate(tris),
             n_co=np.array([len(c) for c in cos]), n_tri=np.array([len(t) for t in tris]), noms=np.array(noms),
             sites=np.array(sites), co_sil=co_sil, tri_sil=tri_sil)
    ev = charger_scene_ref(sortie)
    journal(f"scène : {len(noms)} pièces, {len(co_sil)} sommets de silhouette, {time.perf_counter() - t0:.1f} s")
    # boîte : les pièces des trois sites, + MARGE_BOITE
    ens = [ev.sites[s] for g in GROUPES.values() for s in g]
    lo = np.min([x["lo"] for x in ens], 0) - MARGE_BOITE
    hi = np.max([x["hi"] for x in ens], 0) + MARGE_BOITE
    lo = np.floor(lo / PAS_GROSSIER) * PAS_GROSSIER
    shape = tuple((np.ceil((hi - lo) / PAS_GROSSIER)).astype(int) + 1)
    idx = np.indices(shape).reshape(3, -1).T
    X = lo + idx * PAS_GROSSIER
    journal(f"grille grossière {shape} = {len(X)} nœuds")
    t1 = time.perf_counter()
    s, di, dh, proche = ev.evaluer(X, dedans_seulement=True)
    journal(f"grille grossière évaluée en {time.perf_counter() - t1:.1f} s")
    grilles = {"lo": lo, "h": PAS_GROSSIER, "shape": np.array(shape), "s": s.reshape(shape),
               "proche": proche.reshape(shape)}
    for g in GROUPES:
        grilles[f"delta_{g}"] = cc.delta(s, di[g], dh[g]).reshape(shape)
        grilles[f"g_{g}"] = (dh[g] - di[g]).reshape(shape)
    np.savez(sortie / "grille.npz", **grilles)
    rap = {"grille_grossiere": {"lo": lo.tolist(), "pas_cm": PAS_GROSSIER, "forme": list(shape),
                                "duree_s": round(time.perf_counter() - t1, 1)}}
    # ---- faces intérieures : grille fine (pas_fin) sur les nœuds proches d'un changement de propriétaire
    t2 = time.perf_counter()
    bord = {}
    for g, sts in GROUPES.items():
        gg = grilles[f"g_{g}"]
        dedans = (grilles["s"] > 0)
        # cellules grossières où g change de signe à l'intérieur de la silhouette (avec un voisinage d'une maille)
        proche_face = dedans & (np.abs(gg) < 2 * PAS_GROSSIER * 2)
        f = int(round(PAS_GROSSIER / a.pas_fin))
        ii = np.argwhere(proche_face)
        sous = np.indices((f + 1,) * 3).reshape(3, -1).T - f // 2
        cand = np.unique((ii[:, None, :] * f + sous[None]).reshape(-1, 3), axis=0)
        Xf = lo + cand * a.pas_fin
        sf2, dif, dhf, _ = ev.evaluer(Xf)
        gf = dhf[g] - dif[g]
        # arêtes fines (6-voisinage) entre nœuds évalués, dans la silhouette aux deux bouts, où g change de signe
        cle = {tuple(c): k for k, c in enumerate(cand.tolist())}
        A, B = [], []
        for k, c in enumerate(cand.tolist()):
            for ax in range(3):
                c2 = list(c)
                c2[ax] += 1
                j = cle.get(tuple(c2))
                if j is None:
                    continue
                if (gf[k] > 0) != (gf[j] > 0) and sf2[k] > 0 and sf2[j] > 0:
                    A.append(k)
                    B.append(j)
        A, B = np.array(A, np.int64), np.array(B, np.int64)
        pa, pb = Xf[A], Xf[B]

        def f_g(P, g=g):
            _s, _di, _dh, _ = ev.evaluer(P)
            return _dh[g] - _di[g]

        rac = cc.racine_bissection(f_g, pa, pb, gf[A])
        # côté de la face : le site voisin (hors de G) le plus proche à la racine
        _s, _di, _dh, pr = ev.evaluer(rac)
        bord[f"face_{g}"] = rac
        bord[f"face_{g}_voisin"] = pr
        bord[f"face_{g}_s"] = _s
        rap[f"face_{g}"] = {"noeuds_fins_evalues": int(len(Xf)), "sommets": int(len(rac)),
                            "g_residu_max_cm": float(np.abs(_dh[g] - _di[g]).max()) if len(rac) else None,
                            "duree_s": round(time.perf_counter() - t2, 1)}
        journal(f"face {g} : {len(rac)} sommets ; {rap[f'face_{g}']}")
    # ---- peau : silhouette remaillée au pas a.pas_peau, reposée, dans la boîte, étiquetée par le site le plus proche
    t3 = time.perf_counter()
    sil_bvh = ev.sil
    co, tri = remaillage(co_sil, tri_sil, sil_bvh, a.pas_peau)
    dans_boite = np.all((co >= lo) & (co <= lo + (np.array(shape) - 1) * PAS_GROSSIER), axis=1)
    co = co[dans_boite]
    co = np.array([tuple(sil_bvh.find_nearest(tuple(v))[0]) for v in co.tolist()])
    s_p, di_p, dh_p, pr_p = ev.evaluer(co)
    for g in GROUPES:
        m = (dh_p[g] - di_p[g]) > 0
        bord[f"peau_{g}"] = co[m]
        bord[f"peau_{g}_s"] = s_p[m]
        rap[f"peau_{g}"] = {"sommets": int(m.sum()), "s_abs_max_cm": float(np.abs(s_p[m]).max())}
    rap["peau"] = {"pas_cm": a.pas_peau, "sommets_dans_la_boite": int(len(co)),
                   "duree_s": round(time.perf_counter() - t3, 1)}
    journal(f"peau : {rap['peau']}")
    np.savez(sortie / "bord.npz", **bord)
    meta = {"q_ref": q_ref, "bundle_sha256": cache.meta["bundle_sha256"], "groupes": GROUPES, "pid": os.getpid(),
            "pas_fin_cm": a.pas_fin, "pas_peau_cm": a.pas_peau, "duree_prep_s": round(time.perf_counter() - t0, 1),
            "pieces": {n: s for n, s in zip(noms, sites)}, **rap}
    (sortie / "prep.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    journal(f"prep fini en {meta['duree_prep_s']} s")


# ------------------------------------------------------------------------------------------------ travail
class Contexte:
    def __init__(self, a):
        self.sortie = Path(a.sortie)
        self.meta = json.loads((self.sortie / "prep.json").read_text(encoding="utf-8"))
        self.ev = charger_scene_ref(self.sortie)
        g = np.load(self.sortie / "grille.npz", allow_pickle=False)
        self.lo, self.h = g["lo"], float(g["h"])
        self.delta_grille = {k: g[f"delta_{k}"] for k in GROUPES}
        b = np.load(self.sortie / "bord.npz", allow_pickle=False)
        self.bord = {}
        for k in GROUPES:
            peau, face = b[f"peau_{k}"], b[f"face_{k}"]
            self.bord[k] = {"X": np.concatenate([peau, face]),
                            "surface": np.concatenate([np.ones(len(peau), bool), np.zeros(len(face), bool)])}
        self.ev.poser_faces({k: b[f"face_{k}"] for k in GROUPES})
        self.cin = ce.Cinematique(ce.ddl_depuis_artefacts(RACINE))
        self.q_ref = self.meta["q_ref"]
        self.T_ref = {s: npm(self.cin.monde(s, self.q_ref)) for s in ("bras.L", "avant_bras.L", "radius.L")}
        # os de l'autre groupe : pièces des sites du groupe
        self.os_de = {k: [n for n, s in self.meta["pieces"].items() if s in GROUPES[k]] for k in GROUPES}
        self.site_bord = {}


def sites_du_bord(ctx: Contexte, g: str) -> np.ndarray:
    """Le site de chaque sommet du bord du groupe g (le plus proche des sites du groupe) ; calculé une fois."""
    if g not in ctx.site_bord:
        X = ctx.bord[g]["X"]
        sts = GROUPES[g]
        if len(sts) == 1:
            ctx.site_bord[g] = np.full(len(X), sts[0])
        else:
            _, di, _, _ = ctx.ev.evaluer(X)
            d = np.stack([di[PARTIES[s]] for s in sts], 1)
            ctx.site_bord[g] = np.array(sts)[np.argmin(d, 1)]
    return ctx.site_bord[g]


def mesurer_pose(ctx: Contexte, tache: dict):
    """Pour chaque sens (bras -> avant-bras, avant-bras -> bras) : les sommets du bord de g, posés, ramenés dans la
    chair de h. Si le radius est rigide avec l'avant-bras (toutes les poses sauf celles où B4 bouge), h est une chair
    d'un bloc (groupe) : δ encadré (minorant, majorant, minorant certifié). Sinon (B4 ≠ référence), chaque sommet de
    l'avant-bras est posé avec SON site, et la chair de l'avant-bras est la réunion des chairs rigides de ses deux sites :
    la profondeur publiée est le max des minorants par partie (un minorant de la distance au bord de la réunion), sans
    majorant (champ `majorant_non_calcule`)."""
    t0 = time.process_time()
    q = sp.pose_complete(tache, ctx.q_ref) if tache["origine"] in ("grille", "table") else dict(tache["q"])
    T = {s: npm(ctx.cin.monde(s, q)) for s in ("bras.L", "avant_bras.L", "radius.L")}
    rel_ref = np.linalg.inv(ctx.T_ref["avant_bras.L"]) @ ctx.T_ref["radius.L"]
    rel = np.linalg.inv(T["avant_bras.L"]) @ T["radius.L"]
    ecart_radius = float(np.abs(rel - rel_ref).max())
    rigide = ecart_radius < 1e-6
    res = {"id": tache["id"], "origine": tache["origine"], "niveau": tache.get("niveau"), "q": tache["q"],
           "flexion_deg": float(q.get("B3.L.flexion", 0.0)), "ecart_radius_avant_bras": ecart_radius,
           "avant_bras_d_un_bloc": rigide}
    pose_monde = {s: T[s] @ cc.inv(ctx.T_ref[s]) for s in T}          # repère monde de référence -> monde posé
    vers_ref = {s: ctx.T_ref[s] @ cc.inv(T[s]) for s in T}            # monde posé -> repère monde de référence de s
    tableaux = {}
    for g in GROUPES:
        h = AUTRE[g]
        X, surf = ctx.bord[g]["X"], ctx.bord[g]["surface"]
        # sommets de g au monde posé (chacun avec son site si l'avant-bras n'est pas d'un bloc)
        if rigide:
            W = cc.appliquer(pose_monde[REPERE[g]], X)
        else:
            sb = sites_du_bord(ctx, g)
            W = np.empty_like(X)
            for s in GROUPES[g]:
                m = sb == s
                W[m] = cc.appliquer(pose_monde[s], X[m])
        # parties de h : (site dont on prend le repère, groupe d'évaluation)
        parties = [(REPERE[h], h)] if (rigide or len(GROUPES[h]) == 1) else [(s, PARTIES[s]) for s in GROUPES[h]]
        prof = np.full(len(X), -np.inf)
        prof_up = np.full(len(X), -np.inf)
        Ys = {}
        ncand = 0
        for s_rep, g_eval in parties:
            Y = cc.appliquer(vers_ref[s_rep], W)
            Ys[s_rep] = Y
            cand = np.nonzero(cc.crible(ctx.delta_grille[h], ctx.lo, ctx.h, Y))[0]   # δ_partie ≤ δ_groupe : sûr
            ncand += len(cand)
            if not len(cand):
                continue
            if len(parties) == 1:
                prof[cand], prof_up[cand] = ctx.ev.delta_encadre(Y[cand], h)
            else:
                prof[cand] = np.maximum(prof[cand], ctx.ev.delta(Y[cand], g_eval))
        cr = cc.croises(prof)
        k = int(np.argmax(prof))
        ku = int(np.argmax(prof_up))
        fini = np.isfinite(prof)
        c = res[f"chair_{g}_dans_{h}"] = {
            "sommets_bord": int(len(X)), "candidats_exacts": int(ncand),
            "croises": int(cr.sum()), "croises_surface": int((cr & surf).sum()), "croises_volume": int((cr & ~surf).sum()),
            "profondeur_max_cm": round(float(prof[k]), 6) if fini.any() else None,
            "sommet": k, "sommet_surface": bool(surf[k]), "sommet_xyz_ref": X[k].round(4).tolist(),
            "profondeur_max_surface_cm": round(float(prof[surf].max()), 6) if fini[surf].any() else None,
            "profondeur_max_volume_cm": round(float(prof[~surf].max()), 6) if fini[~surf].any() else None}
        if len(parties) == 1:
            c.update({"majorant_max_cm": round(float(prof_up[ku]), 6) if fini.any() else None, "sommet_majorant": ku,
                      "sommet_majorant_surface": bool(surf[ku]),
                      "majorant_au_sommet_du_minorant_cm": round(float(prof_up[k]), 6) if fini.any() else None})
            if fini.any() and prof_up[ku] > 0:
                cert, info = ctx.ev.certifier(Ys[parties[0][0]][ku].astype(float), h, float(prof_up[ku]))
                c["minorant_certifie_au_sommet_majorant_cm"] = round(float(cert), 6)
                c["certification"] = info
            else:
                c["minorant_certifie_au_sommet_majorant_cm"] = round(float(prof[k]), 6) if fini.any() else None
        else:
            c.update({"majorant_max_cm": None, "minorant_certifie_au_sommet_majorant_cm": None,
                      "majorant_non_calcule": "avant-bras en deux chairs rigides (B4 ≠ référence) : minorant seul"})
        tableaux[f"prof_{g}_dans_{h}"] = np.where(fini, prof, -99).astype(np.float32)
        tableaux[f"maj_{g}_dans_{h}"] = np.where(np.isfinite(prof_up), prof_up, -99).astype(np.float32)
        # chair contre os : sommets du bord de g dans une pièce de h (pièce par pièce, exact, dans le repère de son site)
        par_piece = {}
        prof_os = np.zeros(len(X))
        for nom in ctx.os_de[h]:
            s_p = ctx.meta["pieces"][nom]
            Y = Ys.get(s_p)
            if Y is None:
                Y = cc.appliquer(vers_ref[s_p], W)
            p_ = ctx.ev.profondeur_piece(nom, Y)
            cp = p_ > cc.TOL_CM
            if cp.any():
                j = int(np.argmax(p_))
                par_piece[nom] = {"croises": int(cp.sum()), "croises_surface": int((cp & surf).sum()),
                                  "croises_volume": int((cp & ~surf).sum()), "profondeur_max_cm": round(float(p_[j]), 6),
                                  "sommet": j, "sommet_surface": bool(surf[j])}
            prof_os = np.maximum(prof_os, p_)
        co = prof_os > cc.TOL_CM
        j = int(np.argmax(prof_os))
        res[f"chair_{g}_contre_os_{h}"] = {
            "croises": int(co.sum()), "croises_surface": int((co & surf).sum()), "croises_volume": int((co & ~surf).sum()),
            "profondeur_max_cm": round(float(prof_os[j]), 6), "sommet": j,
            "sommet_surface": bool(surf[j]), "par_piece": par_piece}
        tableaux[f"os_{g}_dans_{h}"] = prof_os.astype(np.float32)
        # os de h dans la chair de g : sommets des pièces de h, posés avec leur site, ramenés dans la chair de g
        parties_g = [(REPERE[g], g)] if (rigide or len(GROUPES[g]) == 1) else [(s, PARTIES[s]) for s in GROUPES[g]]
        par_piece = {}
        for nom in ctx.os_de[h]:
            s_p = ctx.meta["pieces"][nom]
            Vm = cc.appliquer(pose_monde[s_p], ctx.ev.pieces[nom]["co"])
            d = np.full(len(Vm), -np.inf)
            for s_rep, g_eval in parties_g:
                V = cc.appliquer(vers_ref[s_rep], Vm)
                cand = np.nonzero(cc.crible(ctx.delta_grille[g], ctx.lo, ctx.h, V))[0]
                if len(cand):
                    d[cand] = np.maximum(d[cand], ctx.ev.delta(V[cand], g_eval))
            cp = d > cc.TOL_CM
            if cp.any():
                j = int(np.argmax(d))
                par_piece[nom] = {"sommets_de_piece_dans_la_chair": int(cp.sum()), "sur": int(len(Vm)),
                                  "profondeur_max_cm": round(float(d[j]), 6), "sommet_piece": j}
        res[f"os_{h}_dans_chair_{g}"] = par_piece
    res["cpu_s"] = round(time.process_time() - t0, 3)
    return res, tableaux


def mode_travail(a):
    ctx = Contexte(a)
    taches = json.loads(Path(a.taches).read_text(encoding="utf-8"))
    dossier = ctx.sortie / "resultats"
    dossier.mkdir(exist_ok=True)
    for t in taches:
        f = dossier / f"{t['id']}.json"
        if f.is_file():
            continue
        res, tab = mesurer_pose(ctx, t)
        res["pid"] = os.getpid()
        np.savez(dossier / f"{t['id']}.npz", **tab)
        f.write_text(json.dumps(res, ensure_ascii=False, default=float), encoding="utf-8")
        journal(f"pose {t['id']} flexion {res['flexion_deg']} : chair/chair "
                f"{res['chair_avant_bras_dans_bras']['croises']} + {res['chair_bras_dans_avant_bras']['croises']} ; "
                f"max {res['chair_avant_bras_dans_bras']['profondeur_max_cm']} / "
                f"{res['chair_bras_dans_avant_bras']['profondeur_max_cm']} ; cpu {res['cpu_s']} s")


def main():
    a = arguments()
    if a.mode == "prep":
        mode_prep(a)
    else:
        mode_travail(a)


if __name__ == "__main__":
    main()

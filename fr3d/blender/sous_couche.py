"""FR3DV2-24, phase 2 — la passe Blender de la sous-couche d'UNE zone (docs/FR3DV2-24-sous-couche.md §§ 2 à 4, § 9.2).

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/sous_couche.py -- --mode prep \
        --zone coude.L --sortie <dossier> --env-cache <env_cache de la phase 1> --refs <refs Dummy 13> --bundle <.blend>
    blender ... -- --mode travail --zone coude.L --sortie <dossier> --env-cache <env_cache> --taches <lot.json>

Le lanceur (fr3d/blender/sous_couche_lancer.py) enchaîne les deux et assemble l'artefact. Une zone = un paramètre.

`prep` (un processus) :
1. SCÈNE : l'ossature publiée (celle de la phase 1 : `enveloppes.site_scene`, B5 monté) et la silhouette de 1,60 m ;
   le bundle doit être celui du cache (sha256). Chaque pièce est écrite (repère de l'os au repos) dans `pieces.npz`.
2. MAILLAGE (chronométré à part, `duree_maillage_s`) : la silhouette remaillée par voxels au pas ℓ = h, chaque sommet
   reposé sur la silhouette (plus proche point, arbre BVH) ; chaque sommet prend l'étiquette du nœud de peau le plus
   proche des deux côtés de la paire (lecture attribuée du § 9.1 bis, relue dans le cache et recoupée contre
   zones_sous_couche.json) ; la zone = les sommets de zone des composantes qui touchent les DEUX côtés (elles traversent
   le médiateur : l'anneau du pli ; les îlots sont comptés, non maillés) ; les bandes = sommets hors zone à moins de
   b = h, en géodésique le long des arêtes, du bord de la zone ; la nappe = les triangles de zone ∪ bandes.
3. POIDS (§ 3) : w_A = 1 dans la bande de A, 0 dans celle de B, harmonique (Laplacien cotangent) dans la zone.

`travail` (jusqu'à 8 processus) : pour chaque pose, DQS puis M1 à M6 sommet par sommet (§ 4) ; un fichier par pose, avec
le temps CPU et le temps écoulé de chaque mesure.
"""
from __future__ import annotations

import argparse
import json
import math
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
from fr3d.checks import enveloppes as ce  # noqa: E402
from fr3d.checks import sous_couche_passe as sp  # noqa: E402
from fr3d.checks import zones_sous_couche as zsc  # noqa: E402

R = ce.REGLE
H = R["h_cm"]
DEBUT = time.time()


def journal(msg):
    print(f"[sous_couche {time.time() - DEBUT:7.1f} s pid {os.getpid()}] {msg}", flush=True)


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--mode", required=True, choices=("prep", "travail"))
    p.add_argument("--zone", required=True)
    p.add_argument("--sortie", required=True)
    p.add_argument("--env-cache", dest="env_cache", required=True)
    p.add_argument("--refs")
    p.add_argument("--bundle")
    p.add_argument("--taches")
    p.add_argument("--avec-troisieme-segment", dest="avec_troisieme", action="store_true",
                   help="(prep, passe 2 — diagnostic) la peau de zone d'un troisième segment est maillée avec la zone "
                        "au lieu d'être comptée et exclue : mesure « M2 avec les sommets du troisième segment »")
    return p.parse_args(argv)


def npm(M):
    return np.array(M, dtype=float)


# ------------------------------------------------------------------------------------------------ prep
def ecrire_pieces(sc, sortie: Path):
    """Chaque pièce de l'ossature, dans le repère de son os au repos (celui des sites et des champs)."""
    noms, sites, cos, tris, n_co, n_tri = [], [], [], [], [], []
    for s, site in sorted(sc["sites"].items()):
        for e in site.els:
            co = e.monde(np.eye(4))
            nom = e.nom if e.nom.endswith((".L", ".R")) or not e.cote else f"{e.nom}.{e.cote}"
            noms.append(nom)
            sites.append(s)
            cos.append(co)
            tris.append(np.asarray(e.tri, np.int64))
            n_co.append(len(co))
            n_tri.append(len(e.tri))
    np.savez(sortie / "pieces.npz", co=np.concatenate(cos), tri=np.concatenate(tris), n_co=np.array(n_co),
             n_tri=np.array(n_tri), noms=np.array(noms), sites=np.array(sites))
    return len(noms)


def remaillage_voxels(co_sil, tri_sil, sil_bvh):
    """La silhouette remaillée par voxels au pas h, sommets reposés sur la silhouette (plus proche point)."""
    me = bpy.data.meshes.new("sil_src")
    me.from_pydata(co_sil.tolist(), [], [list(t) for t in tri_sil])
    me.update()
    ob = bpy.data.objects.new("sil_src", me)
    bpy.context.scene.collection.objects.link(ob)
    mo = ob.modifiers.new("remesh", "REMESH")
    mo.mode = "VOXEL"
    mo.voxel_size = H
    mo.adaptivity = 0.0
    mo.use_smooth_shade = False
    dg = bpy.context.evaluated_depsgraph_get()
    mr = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    mr.calc_loop_triangles()
    co = np.zeros(len(mr.vertices) * 3)
    mr.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    tri = np.array([tuple(t.vertices) for t in mr.loop_triangles], np.int64)
    proj = np.array([tuple(sil_bvh.find_nearest(tuple(v))[0]) for v in co.tolist()])
    ecart = np.linalg.norm(proj - co, axis=1)
    return proj, tri, {"sommets_remaillage_corps": int(len(co)), "triangles_remaillage_corps": int(len(tri)),
                       "reposes_sur_la_silhouette_ecart_max_cm": round(float(ecart.max()), 4),
                       "reposes_ecart_moyen_cm": round(float(ecart.mean()), 4)}


def noeuds_de_peau(cache, art_env, zone):
    """Les nœuds de peau attribués des deux côtés (lecture publiée du § 9.1 bis), au monde (pose de référence),
    avec leur côté et l'étiquette « zone » ; recoupés contre zones_sous_couche.json."""
    cle = zsc.cle_de_zone(zone)
    a, b = zsc.paires_de(zone)
    kp = zsc.niveau_publie(art_env, cle)
    seuil = ce.seuil_fixe()
    pub = sp.zone_publiee(zone)
    pts, cote, dans_zone, recoupe = [], [], [], {}
    for z, w in ((a, b), (b, a)):
        S = cache.segment(z)
        mn, _ = cache.minima(cle, z, kp)
        T_zw = zsc.inv(cache.T_ref(w)) @ S.T_ref
        repos = cache._champs[w].lire(zsc.appliquer(T_zw, S.X)) - S.dA
        peau = S.candidat & (S.corps < H) & (repos >= 0)
        zn = peau & (mn < seuil)
        plages = ce.rle([tuple(int(v) for v in n) for n in S.idx[zn]])
        recoupe[z] = {"noeuds_zone": int(zn.sum()), "publie": pub["attribuee"]["cotes"][z]["noeuds_zone"],
                      "plages_egales": plages == pub["attribuee"]["cotes"][z]["plages"]}
        pts.append(zsc.appliquer(S.T_ref, S.X[peau]))
        cote.append(np.full(int(peau.sum()), 0 if z == a else 1))
        dans_zone.append(zn[peau])
    ok = all(v["noeuds_zone"] == v["publie"] and v["plages_egales"] for v in recoupe.values())
    return np.concatenate(pts), np.concatenate(cote), np.concatenate(dans_zone), {"cotes": recoupe, "ok": ok}


def construire_maillage(cache, art_env, zone, co_body, tri_body, sortie: Path, avec_troisieme: bool = False):
    """§§ 2.2 à 2.4 et § 3 : la nappe de la zone, ses bandes et ses poids. -> (dict de tableaux, rapport).

    `avec_troisieme` (passe 2, diagnostic seulement) : la peau de zone dont l'os le plus proche est un troisième
    segment est GARDÉE dans la zone (maillée, poids harmoniques) ; les bandes restent de la chair de A ou de B."""
    a, b = zsc.paires_de(zone)
    rap = {}
    P, cote, zn, rec = noeuds_de_peau(cache, art_env, zone)
    rap["recoupement_zones_sous_couche"] = rec
    if not rec["ok"]:
        raise SystemExit(f"nœuds de zone relus ≠ zones_sous_couche.json : {rec}")
    # rognage : boîte des nœuds de zone + 4 cm (le remaillage du corps entier est compté dans la construction)
    lo, hi = P[zn].min(0) - 4.0, P[zn].max(0) + 4.0
    garde = np.all((co_body >= lo) & (co_body <= hi), axis=1)
    ftri = tri_body[np.all(garde[tri_body], axis=1)]
    utilises = np.unique(ftri)
    remap = np.full(len(co_body), -1)
    remap[utilises] = np.arange(len(utilises))
    co, faces = co_body[utilises], remap[ftri]
    # étiquette : nœud de peau attribué le plus proche
    kd = kdtree.KDTree(len(P))
    for i, p in enumerate(P.tolist()):
        kd.insert(p, i)
    kd.balance()
    plus_proche = np.empty(len(co), np.int64)
    dist = np.empty(len(co))
    for i, v in enumerate(co.tolist()):
        _, j, d = kd.find(v)
        plus_proche[i], dist[i] = j, d
    cote_v = cote[plus_proche]
    loin = dist > math.sqrt(3) * H
    zone_v = zn[plus_proche] & ~loin
    # la chair maillée est celle de A ou de B : l'os le plus proche, parmi TOUS les sites (champs du cache, pose de
    # référence), est A ou B — la règle « un point de chair appartient à l'os le plus proche » (§ 1.2 de la phase 1)
    # que la lecture attribuée applique entre A et B seulement ; la peau de zone d'un troisième segment (thorax,
    # bassin, main…) est comptée et NON maillée (§ 9.1 bis, incertain 2 : anomalie publiée)
    sites = sorted(cache._champs)
    dist_sites = np.stack([cache._champs[s].lire(zsc.appliquer(zsc.inv(cache.T_ref(s)), co)) for s in sites], 1)
    os_proche = np.array(sites)[np.argmin(dist_sites, 1)]
    a_ou_b = np.isin(os_proche, [a, b])
    exclus = zone_v & ~a_ou_b
    u, nb = np.unique(os_proche[exclus], return_counts=True)
    rap["zone_publiee_chair_d_un_troisieme_segment_non_maillee"] = {
        "sommets": int(exclus.sum()), "par_os_le_plus_proche": dict(zip(u.tolist(), nb.tolist())),
        "sommets_de_zone_a_ou_b": int((zone_v & a_ou_b).sum()),
        "maillee_dans_cette_passe": bool(avec_troisieme)}
    zone_k = zone_v if avec_troisieme else zone_v & a_ou_b
    e = sp.aretes(faces)
    comp = sp.composantes(len(co), e, zone_k)
    rap["composantes_de_zone"] = sorted(
        ({"sommets": int((comp == c).sum()),
          "cotes": {s: int(((comp == c) & (cote_v == k)).sum()) for k, s in enumerate((a, b))}}
         for c in np.unique(comp[comp >= 0]).tolist()), key=lambda x: -x["sommets"])
    # bandes : chair de A ou de B hors zone, à moins de b = h du bord de la zone (géodésique le long des arêtes)
    d = sp.dijkstra_bande(co, e, zone_k, ~zone_k & a_ou_b, H, depuis_le_bord=True)
    bande = (~zone_k) & np.isfinite(d)
    # côté de la bande : celui du nœud de peau le plus proche ; s'il est loin, l'attribution d_B − d_A au repos
    if (bande & loin).any():
        idx = np.nonzero(bande & loin)[0]
        V = co[idx]
        dA = cache._champs[a].lire(zsc.appliquer(zsc.inv(cache.T_ref(a)), V))
        dB = cache._champs[b].lire(zsc.appliquer(zsc.inv(cache.T_ref(b)), V))
        cote_v[idx] = np.where(dB - dA >= 0, 0, 1)
    nappe = zone_k | bande
    fn = faces[np.all(nappe[faces], axis=1)]
    # les composantes de la nappe qui portent des sommets de zone (une composante faite de bande seule est jetée)
    en = sp.aretes(fn)
    cn = sp.composantes(len(co), en, np.isin(np.arange(len(co)), np.unique(fn)))
    vals, cnt = np.unique(cn[cn >= 0], return_counts=True)
    avec_zone = [v for v in vals.tolist() if (zone_k & (cn == v)).any()]
    rap["composantes_de_nappe"] = [{"sommets": int(c), "porte_la_zone": v in avec_zone}
                                   for v, c in sorted(zip(vals.tolist(), cnt.tolist()), key=lambda x: -x[1])]
    garde_v = np.isin(cn, avec_zone)
    fn = fn[np.all(garde_v[fn], axis=1)]
    utilises = np.unique(fn)
    remap = np.full(len(co), -1)
    remap[utilises] = np.arange(len(utilises))
    V, F = co[utilises], remap[fn]
    etiquette = np.where(zone_k[utilises], 0, np.where(cote_v[utilises] == 0, 1, 2))   # 0 zone, 1 bande A, 2 bande B
    np.savez(sortie / "maillage_diag.npz", co=co, faces=faces, zone_v=zone_v, zone_k=zone_k, comp=comp,
             cote_v=cote_v, bande=bande, loin=loin, os_proche=os_proche)
    # triangulation de Delaunay (bascules d'arêtes, sommets inchangés) : poids cotangents positifs (§ 3, point 2)
    F, rap["delaunay"] = sp.bascules_delaunay(V, F)
    # chaque composante de la nappe doit avoir au moins une bande (sinon w n'est pas défini : publié en anomalie)
    cf = sp.composantes(len(V), sp.aretes(F), np.ones(len(V), bool))
    rap["composantes_finales"] = sorted(
        ({"sommets": int((cf == c).sum()), "zone": int(((cf == c) & (etiquette == 0)).sum()),
          "bande_" + a: int(((cf == c) & (etiquette == 1)).sum()),
          "bande_" + b: int(((cf == c) & (etiquette == 2)).sum())} for c in np.unique(cf).tolist()),
        key=lambda x: -x["sommets"])
    rap["composantes_sans_bande"] = [x for x in rap["composantes_finales"]
                                     if x["bande_" + a] + x["bande_" + b] == 0]
    # poids (§ 3)
    fixe = etiquette > 0
    w_a, diag = sp.poids_harmoniques(V, F, fixe, (etiquette == 1).astype(float))
    rap["poids"] = diag
    L = np.linalg.norm(V[sp.aretes(F)[:, 0]] - V[sp.aretes(F)[:, 1]], axis=1)
    rap["aretes_cm"] = {"min": round(float(L.min()), 4), "moyenne": round(float(L.mean()), 4),
                        "mediane": round(float(np.median(L)), 4), "max": round(float(L.max()), 4)}
    rap["topologie"] = sp.topologie(F, len(V))
    rap["sommets"] = {"total": int(len(V)), "zone": int((etiquette == 0).sum()), "bande_" + a: int((etiquette == 1).sum()),
                      "bande_" + b: int((etiquette == 2).sum())}
    # secteurs (contrainte 5) dans le repère du segment distal
    distal = zsc.DISTAL[zone]
    Vd = zsc.appliquer(zsc.inv(cache.T_ref(distal)), V)
    sect, s_ax = sp.secteurs(Vd, art_env["segments"][distal]["carte"]["axe"])
    # passe 2 : l'os le plus proche de chaque sommet final (référence) — dit quels sommets sont de la chair d'un
    # troisième segment (maillés seulement avec --avec-troisieme-segment)
    return {"V": V, "F": F, "etiquette": etiquette, "w_a": w_a, "secteur": sect, "s_axe": s_ax,
            "os_proche": os_proche[utilises], "troisieme_segment": ~a_ou_b[utilises]}, rap


def mode_prep(a):
    sortie = Path(a.sortie)
    sortie.mkdir(parents=True, exist_ok=True)
    t0, c0 = time.perf_counter(), time.process_time()
    cache = zsc.Cache(a.env_cache)
    if ex.sha256(Path(a.bundle)) != cache.meta["bundle_sha256"]:
        raise SystemExit("bundle ≠ celui du cache de la phase 1 (sha256)")
    sc = env.site_scene(a)
    n_pieces = ecrire_pieces(sc, sortie)
    art_env = json.loads(zsc.ARTEFACT_ENVELOPPES.read_text(encoding="utf-8"))
    duree_scene = {"mur_s": round(time.perf_counter() - t0, 2), "cpu_s": round(time.process_time() - c0, 2)}
    journal(f"scène : {n_pieces} pièces, {duree_scene}")
    t1, c1 = time.perf_counter(), time.process_time()
    co_body, tri_body, rap_remail = remaillage_voxels(sc["co_sil"], sc["tri_sil"], sc["sil_bvh"])
    t_remail = {"mur_s": round(time.perf_counter() - t1, 2), "cpu_s": round(time.process_time() - c1, 2)}
    journal(f"remaillage : {rap_remail} {t_remail}")
    m, rap = construire_maillage(cache, art_env, a.zone, co_body, tri_body, sortie, a.avec_troisieme)
    duree_maillage = {"mur_s": round(time.perf_counter() - t1, 2), "cpu_s": round(time.process_time() - c1, 2),
                      "dont_remaillage_voxels": t_remail}
    np.savez(sortie / "maillage.npz", **m)
    meta = {"zone": a.zone, "paire": zsc.cle_de_zone(a.zone), "a_b": list(zsc.paires_de(a.zone)),
            "bundle_sha256": cache.meta["bundle_sha256"], "pid": os.getpid(), "pieces": n_pieces,
            "duree_scene": duree_scene, "duree_maillage": duree_maillage, "remaillage": rap_remail,
            "avec_troisieme_segment": bool(a.avec_troisieme), **rap,
            "q_ref": cache.q_ref}
    (sortie / "maillage.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1, default=float),
                                          encoding="utf-8")
    journal(f"maillage : {rap['sommets']} ; topologie {rap['topologie']} ; durée {duree_maillage}")


# ------------------------------------------------------------------------------------------------ travail
class Contexte:
    def __init__(self, a):
        self.sortie = Path(a.sortie)
        self.zone = a.zone
        self.meta = json.loads((self.sortie / "maillage.json").read_text(encoding="utf-8"))
        m = np.load(self.sortie / "maillage.npz")
        self.V, self.F, self.et = m["V"], m["F"], m["etiquette"]
        self.w = np.stack([m["w_a"], 1.0 - m["w_a"]], 1)
        self.secteur = m["secteur"]
        self.a, self.b = self.meta["a_b"]
        self.dominant = np.where(self.w[:, 0] >= self.w[:, 1], 0, 1)
        self.cin = ce.Cinematique(ce.ddl_depuis_artefacts(RACINE))
        self.q_ref = self.meta["q_ref"]
        self.T_ref = {s: npm(self.cin.monde(s, self.q_ref)) for s in ce.sites()}
        self.m2_marge = 2 * ce.marge()
        p = np.load(self.sortie / "pieces.npz")
        co, tri, nco, ntri = p["co"], p["tri"], p["n_co"], p["n_tri"]
        self.pieces = {}
        par_site = {}
        oc = ot = 0
        for nom, site, n1, n2 in zip(p["noms"].tolist(), p["sites"].tolist(), nco.tolist(), ntri.tolist()):
            c, t = co[oc:oc + n1], tri[ot:ot + n2]
            oc, ot = oc + n1, ot + n2
            bvh = BVHTree.FromPolygons(c.tolist(), t.tolist(), epsilon=0.0)
            self.pieces[nom] = {"site": site, "bvh": bvh, "lo": c.min(0), "hi": c.max(0)}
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
        # M3 : nœuds INTÉRIEURS des gabarits publiés (contrôle 4 de la phase 1), côté droit = miroir par X = 0
        art = json.loads(zsc.ARTEFACT_ENVELOPPES.read_text(encoding="utf-8"))
        self.gab = {}
        self.gab_sans_interieur = []   # enveloppe sans nœud intérieur (surfacique, FR3DV2-26) : M3 n'y peut rien lire
        for s, e in art["segments"].items():
            inter = np.array(sorted(ce.interieurs(ce.de_rle(e["gabarit"]["plages"]))), np.int64)
            if not len(inter):
                self.gab_sans_interieur += [s] + ([s[:-2] + ".R"] if s.endswith(".L") else [])
                continue
            lo = inter.min(0)
            grille = np.zeros(tuple(inter.max(0) - lo + 1), bool)
            grille[tuple((inter - lo).T)] = True
            prof = profondeur_couches(grille)
            self.gab[s] = (lo, grille, prof, False)
            if s.endswith(".L"):
                self.gab[s[:-2] + ".R"] = (lo, grille, prof, True)
        # M4 : silhouette (cache de la phase 1), positive dedans
        with np.load(Path(a.env_cache) / "cache.npz") as z:
            self.sil = zsc.Champ(z["sil|lo"], z["sil|hi"], float(z["sil|h"][0]), z["sil|v"], -R["portee_cm"])
        self.voisins_m5 = None


def profondeur_couches(grille: np.ndarray, couches: int = 40) -> np.ndarray:
    """Profondeur d'un nœud intérieur, en nombre de couches d'érosion (6-voisinage) : 1 au bord, à h près."""
    prof = np.zeros(grille.shape, np.int16)
    cur = grille.copy()
    for k in range(1, couches + 1):
        if not cur.any():
            break
        prof[cur] = k
        nxt = cur.copy()
        for ax in range(3):
            for sgn in (1, -1):
                sh = np.zeros_like(cur)
                sl_dst = [slice(None)] * 3
                sl_src = [slice(None)] * 3
                if sgn == 1:
                    sl_dst[ax], sl_src[ax] = slice(1, None), slice(None, -1)
                else:
                    sl_dst[ax], sl_src[ax] = slice(None, -1), slice(1, None)
                sh[tuple(sl_dst)] = cur[tuple(sl_src)]
                nxt &= sh
        cur = nxt
    return prof


def dedans_piece(piece, p) -> bool:
    if np.any(p < piece["lo"]) or np.any(p > piece["hi"]):
        return False
    return env.point_dedans(piece["bvh"], [float(x) for x in p])


def mesurer_pose(ctx: Contexte, tache: dict) -> tuple[dict, dict]:
    cpu, mur = {}, {}

    def top(nom, c0, t0):
        cpu[nom] = time.process_time() - c0
        mur[nom] = time.perf_counter() - t0

    c0, t0 = time.process_time(), time.perf_counter()
    q = sp.pose_complete(tache, ctx.q_ref)
    cache = {}
    T = {s: npm(ctx.cin.monde(s, q, cache)) for s in ctx.sites}
    Ms = [T[ctx.a] @ env.inv(ctx.T_ref[ctx.a]), T[ctx.b] @ env.inv(ctx.T_ref[ctx.b])]
    P = sp.dqs(ctx.V, ctx.w, Ms)
    top("dqs", c0, t0)
    n = len(P)
    # M1 — partition et bornes
    c0, t0 = time.process_time(), time.perf_counter()
    somme = np.abs(ctx.w.sum(1) - 1.0)
    bandes = ctx.et > 0
    m1 = {"ecart_partition_max": float(somme.max()), "w_min": float(ctx.w.min()), "w_max": float(ctx.w.max()),
          "bande_pas_a_1": int((np.abs(ctx.w[ctx.et == 1, 0] - 1.0) > 0).sum() + (np.abs(ctx.w[ctx.et == 2, 1] - 1.0) > 0).sum())}
    top("m1", c0, t0)
    # M2 — dégagement au rigide (distance exacte, arbres BVH ; signe : parité par pièce)
    c0, t0 = time.process_time(), time.perf_counter()
    m2 = np.full(n, sp.PORTEE_M2_CM, np.float64)
    m2_site = np.full(n, -1, np.int16)
    m2_ab = np.full(n, sp.PORTEE_M2_CM, np.float64)
    noms_sites = sorted(ctx.sites)
    requetes = 0
    for si, s in enumerate(noms_sites):
        st = ctx.sites[s]
        Pl = env.appliquer(env.inv(T[s]), P)
        sel = np.nonzero(np.all((Pl >= st["lo"] - sp.PORTEE_M2_CM) & (Pl <= st["hi"] + sp.PORTEE_M2_CM), axis=1))[0]
        fn = st["bvh"].find_nearest
        for i in sel.tolist():
            p = Pl[i]
            r = fn(p.tolist(), sp.PORTEE_M2_CM)
            requetes += 1
            if r[0] is None:
                continue
            dd = r[3]
            if any(dedans_piece(ctx.pieces[nm], p) for nm in st["pieces"]):
                dd = -dd
            if dd < m2[i]:
                m2[i], m2_site[i] = dd, si
            if s in (ctx.a, ctx.b) and dd < m2_ab[i]:
                m2_ab[i] = dd
    top("m2", c0, t0)
    # M3 — dans l'intérieur d'une enveloppe posée (nœud le plus proche intérieur au gabarit, contrôle 4 de la phase 1)
    c0, t0 = time.process_time(), time.perf_counter()
    m3 = np.zeros(n, np.float64)
    m3_seg = np.full(n, -1, np.int16)
    noms_gab = sorted(ctx.gab)
    for gi, s in enumerate(noms_gab):
        lo, grille, prof, miroir = ctx.gab[s]
        Pl = env.appliquer(env.inv(T[s]), P)
        if miroir:
            Pl = Pl * np.array([-1.0, 1.0, 1.0])
        nd = np.rint(Pl / H).astype(np.int64) - lo
        ok = np.all((nd >= 0) & (nd < np.array(grille.shape)), axis=1)
        idx = np.nonzero(ok)[0]
        dans = grille[tuple(nd[idx].T)]
        pr = prof[tuple(nd[idx].T)] * H
        for i, d_, p_ in zip(idx[dans].tolist(), dans[dans].tolist(), pr[dans].tolist()):
            if p_ > m3[i]:
                m3[i], m3_seg[i] = p_, gi
    top("m3", c0, t0)
    # M4 — dans le corps de référence de l'os dominant (à une maille près, contrôle 2 de la phase 1)
    c0, t0 = time.process_time(), time.perf_counter()
    corps = np.empty(n)
    dedans_maille = np.empty(n, bool)
    for j, s in enumerate((ctx.a, ctx.b)):
        m = ctx.dominant == j
        Pr = env.appliquer(ctx.T_ref[s] @ env.inv(T[s]), P[m])
        corps[m] = ctx.sil.lire(Pr)
        f = np.floor(Pr / H).astype(np.int64)
        coins = np.zeros(int(m.sum()), bool)
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    nn = f + np.array([dx, dy, dz])
                    coins |= ctx.sil.lire(nn * H) >= 0
        dedans_maille[m] = coins
    top("m4", c0, t0)
    # M5 — auto-intersection : paires de triangles non adjacents (aucun sommet commun) qui se coupent
    c0, t0 = time.process_time(), time.perf_counter()
    bvh = BVHTree.FromPolygons(P.tolist(), ctx.F.tolist(), epsilon=0.0)
    paires = bvh.overlap(bvh)
    Fs = ctx.F
    m5 = [(i, j) for i, j in paires if i < j and not (set(Fs[i].tolist()) & set(Fs[j].tolist()))]
    top("m5", c0, t0)
    # M6 — jeux de la table : d_Q − d_P ≥ 2 m pour les sommets du côté de P
    c0, t0 = time.process_time(), time.perf_counter()
    m6 = []
    m6_par_sommet = {}   # passe 2 : d_Q − d_P par sommet (NaN hors du côté de P), pour M6 par composante
    for e in tache.get("entrees", []):
        pa, pb = e["pieces"]
        for P_, Q_ in ((pa, pb), (pb, pa)):
            sP = ctx.pieces[P_]["site"]
            if sP not in (ctx.a, ctx.b):
                continue
            cote = (ctx.a, ctx.b).index(sP)
            idx = np.nonzero(ctx.dominant == cote)[0]
            sQ = ctx.pieces[Q_]["site"]
            PlP = env.appliquer(env.inv(T[sP]), P[idx])
            PlQ = env.appliquer(env.inv(T[sQ]), P[idx])
            fP, fQ = ctx.pieces[P_]["bvh"].find_nearest, ctx.pieces[Q_]["bvh"].find_nearest
            v = np.array([fQ(y.tolist())[3] - fP(x.tolist())[3] for x, y in zip(PlP, PlQ)])
            k = int(np.argmin(v))
            col = np.full(n, np.nan, np.float32)
            col[idx] = v
            m6_par_sommet[f"m6_{len(m6)}"] = col
            m6.append({"entree": e["entree"], "jeu_cm": e["jeu_cm"], "m6_au_verdict": e["m6_au_verdict"],
                       "cote_piece": P_, "autre_piece": Q_, "sommets": int(len(idx)),
                       "min_cm": round(float(v[k]), 4), "sommet": int(idx[k]),
                       "tenu": bool(v[k] >= ctx.m2_marge)})
    top("m6", c0, t0)
    libre = ~bandes
    i2 = int(np.argmin(m2))
    i4 = int(np.argmin(np.where(dedans_maille, np.inf, corps))) if (~dedans_maille).any() else int(np.argmin(corps))
    res = {"id": tache["id"], "origine": tache["origine"], "niveau": tache["niveau"], "q": tache["q"], "q_complete": q,
           "sommets": n, "noms_sites": noms_sites, "m1": m1,
           "m2": {"min_cm": round(float(m2[i2]), 4), "sommet": i2, "site": noms_sites[m2_site[i2]] if m2_site[i2] >= 0 else None,
                  "min_paire_cm": round(float(m2_ab.min()), 4), "sommet_paire": int(np.argmin(m2_ab)),
                  "requetes_exactes": requetes},
           "m3": {"sommets_libres_dedans": int((libre & (m3 > 0)).sum()),
                  "profondeur_max_cm": round(float(np.where(libre, m3, 0).max()), 4),
                  "sommet": int(np.argmax(np.where(libre, m3, 0))),
                  "segment": (noms_gab[m3_seg[int(np.argmax(np.where(libre, m3, 0)))]]
                              if (libre & (m3 > 0)).any() else None),
                  "sommets_bande_dedans": int((bandes & (m3 > 0)).sum()),
                  "enveloppes_sans_interieur_non_testees": ctx.gab_sans_interieur},
           "m4": {"sommets_dehors": int((~dedans_maille).sum()), "corps_min_cm": round(float(corps[i4]), 4),
                  "sommet": i4},
           "m5": {"paires_qui_se_coupent": len(m5), "exemples": m5[:5], "paires_candidates_bvh": len(paires)},
           "m6": m6}
    tableaux = {"m2": m2.astype(np.float32), "m2_ab": m2_ab.astype(np.float32), "m2_site": m2_site,
                "m3": m3.astype(np.float32), "m3_seg": m3_seg, "m4_corps": corps.astype(np.float32),
                "m4_dedans": dedans_maille,
                # passe 2 : toutes les paires de M5 (triangles), M6 par sommet — pour les mesures par composante
                "m5_paires": np.array(m5, np.int32).reshape(-1, 2), **m6_par_sommet}
    return res, {"cpu_s": cpu, "mur_s": mur, "tableaux": tableaux}


def mode_travail(a):
    t0, c0 = time.perf_counter(), time.process_time()
    ctx = Contexte(a)
    charge = {"mur_s": round(time.perf_counter() - t0, 3), "cpu_s": round(time.process_time() - c0, 3)}
    journal(f"contexte chargé : {charge}")
    taches = json.loads(Path(a.taches).read_text(encoding="utf-8"))
    dossier = ctx.sortie / "resultats"
    dossier.mkdir(exist_ok=True)
    for t in taches:
        f = dossier / f"{t['id']}.json"
        if f.is_file():
            continue
        c1, t1 = time.process_time(), time.perf_counter()
        res, extra = mesurer_pose(ctx, t)
        res["cpu_s"] = round(time.process_time() - c1, 4)
        res["mur_s"] = round(time.perf_counter() - t1, 4)
        res["cpu_par_mesure_s"] = {k: round(v, 4) for k, v in extra["cpu_s"].items()}
        res["pid"] = os.getpid()
        res["chargement_contexte"] = charge
        np.savez(dossier / f"{t['id']}.npz", **extra["tableaux"])
        f.write_text(json.dumps(res, ensure_ascii=False, default=float), encoding="utf-8")
        journal(f"pose {t['id']} : cpu {res['cpu_s']} s ; M2 {res['m2']['min_cm']} ; M3 {res['m3']['sommets_libres_dedans']}"
                f" ; M4 {res['m4']['sommets_dehors']} ; M5 {res['m5']['paires_qui_se_coupent']}")


def main():
    a = arguments()
    if a.mode == "prep":
        mode_prep(a)
    else:
        mode_travail(a)


if __name__ == "__main__":
    main()

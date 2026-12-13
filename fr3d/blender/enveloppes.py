"""FR3DV2-24, phase 1 — balayage des poses et enveloppes maximales des coques (docs/FR3DV2-24-enveloppes.md).

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/enveloppes.py -- \
        --refs C:/Sessions/_refs/fr3dv2-dummy13 --bundle <dossier>/human_base_meshes_bundle.blend \
        --mesures fr3d/articulations/enveloppes.json

La règle (pas, niveaux, marges, critère d'arrêt), la cinématique et l'échantillonnage sont dans
fr3d/checks/enveloppes.py (Python pur, relus par le build). Ce script, dans l'ordre :
1. ossature publiée (scene_colonne_cou.elements, main B5, côté droit en miroir) groupée en 29 sites ; silhouette de
   1,60 m ; concordance de la cinématique Python avec les matrices des scènes ;
2. champs de distance signée exacts aux nœuds (arbres BVH), un par site, et celui de la silhouette ;
3. pose de référence (ossature posée dans la silhouette en A-pose), ajustée en moindres carrés ;
4. paires de sites : niveau 0 pour toutes, criblage, niveaux 1 et 2 (3 pour le segment de raffinement et tout segment
   non convergé) ; à chaque pose, admissibilité (pénétration > τ), projection des poses non admissibles, et marge
   d_B − d_A sur chaque nœud candidat ;
5. raffinement spatial (h / 2) du segment de raffinement ; marges ; gabarits ; cartes des épaisseurs ;
6. vérification EXACTE (arbres BVH, pas les champs) aux poses témoins ; recoupement avec la table des dégagements ;
7. artefact JSON. Aucune pièce n'est déplacée ; aucune planche.
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RACINE))

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

from fr3d import conventions as cv  # noqa: E402
from fr3d.articulations import b5_main as B5  # noqa: E402
from fr3d.blender import exploration_dummy13 as ex  # noqa: E402
from fr3d.blender import jambes as jb  # noqa: E402
from fr3d.blender import scene_colonne_cou as scc  # noqa: E402
from fr3d.blender import enveloppes_lancer as el  # noqa: E402  (taches_niveau, tranches_manquantes : sans bpy)
from fr3d.blender.resultats_npz import NpzParesseux  # noqa: E402  (sans bpy : les .npz ne restent pas ouverts)
from fr3d.blender import scene_epaule_poignet as sep  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402

R = ce.REGLE
D = R["portee_cm"]
BLOC = 4   # nœuds par côté d'un bloc d'élagage (évaluation seulement : le résultat n'en dépend pas)
# plafond de la marge utile : au-delà, un nœud est « libre » pour cette paire (criblage à 4 cm, seuil 2 m bien
# en dessous) ; les marges sous le plafond sont exactes, celles au-dessus ne sont pas affinées
PLAFOND = R["crible_cm"] + 0.5
# niveaux lus dans les résultats : jusqu'au niveau 3, et jusqu'à l'essai de la règle d'arrêt (révision 5, § 3.7)
NIVEAU_MAX_LU = max([R["niveau_max"], *R["borne_superieure"].values()])
DEBUT = time.time()


def journal(msg):
    print(f"[enveloppes {time.time() - DEBUT:7.1f} s] {msg}", flush=True)


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--mode", required=True, choices=("prep", "travail", "final"))
    p.add_argument("--cache", required=True, help="dossier du cache (out/enveloppes)")
    p.add_argument("--refs", help="références Dummy 13 (prep, final)")
    p.add_argument("--bundle", help="human_base_meshes_bundle.blend (prep, final)")
    p.add_argument("--resultats", help="dossier des résultats des tâches (travail, final)")
    p.add_argument("--taches", help="liste de tâches JSON (travail)")
    p.add_argument("--mesures", help="artefact à écrire (final)")
    p.add_argument("--decision", action="store_true", help="(final) n'écrire que le plan des niveaux")
    p.add_argument("--plan", help="(final --decision) fichier du plan")
    p.add_argument("--certifier", help="(final) révision 6 : preuve de complétude du segment nommé, écrite dans "
                                       "<cache>/preuves/<segment>.json ; l'assemblage la relit")
    p.add_argument("--coins", help="(final) expérience des coins d'amplitude sur avant_bras.L (révision 6, mesure "
                                   "seulement : rien n'entre dans l'artefact) ; écrit ce fichier")
    p.add_argument("--comparer", help="(final) n'écrire que la comparaison seuil couplé / seuil fixe (révision 5, "
                                      "étape 2) dans ce fichier")
    return p.parse_args(argv)


# ------------------------------------------------------------------------------------------------ champs
class Champ:
    """Champ scalaire aux nœuds h·(i, j, k), boîte [lo, hi] (indices inclus) ; lecture trilinéaire, `defaut` hors de la
    boîte."""

    def __init__(self, lo, hi, h, valeurs, defaut):
        self.lo, self.hi, self.h, self.defaut = np.asarray(lo), np.asarray(hi), h, defaut
        self.forme = tuple(int(x) for x in (self.hi - self.lo + 1))
        self.v = valeurs.reshape(self.forme).astype(np.float32)
        self.plat = self.v.ravel()

    def noeuds(self) -> np.ndarray:
        g = np.stack(np.meshgrid(*[np.arange(a, b + 1) for a, b in zip(self.lo, self.hi)], indexing="ij"), -1)
        return g.reshape(-1, 3)

    def lire_proche(self, P: np.ndarray) -> np.ndarray:
        """Valeur du nœud le plus proche (pour un champ d'étiquettes)."""
        i = np.rint(P / self.h).astype(np.int64) - self.lo
        ok = np.all((i >= 0) & (i < np.asarray(self.forme)), axis=1)
        out = np.full(len(P), self.defaut, np.float32)
        out[ok] = self.v[i[ok, 0], i[ok, 1], i[ok, 2]]
        return out

    def lire(self, P: np.ndarray) -> np.ndarray:
        u = P / self.h - self.lo
        i = np.floor(u).astype(np.int64)
        f = (u - i).astype(np.float32)
        nx, ny, nz = self.forme
        ok = (i[:, 0] >= 0) & (i[:, 1] >= 0) & (i[:, 2] >= 0) & (i[:, 0] < nx - 1) & (i[:, 1] < ny - 1) & (i[:, 2] < nz - 1)
        out = np.full(len(P), self.defaut, np.float32)
        if not ok.any():
            return out
        i, f = i[ok], f[ok]
        b = (i[:, 0] * ny + i[:, 1]) * nz + i[:, 2]
        v = self.plat
        fx, fy, fz = f[:, 0], f[:, 1], f[:, 2]
        c00 = v[b] * (1 - fz) + v[b + 1] * fz
        c01 = v[b + nz] * (1 - fz) + v[b + nz + 1] * fz
        c10 = v[b + ny * nz] * (1 - fz) + v[b + ny * nz + 1] * fz
        c11 = v[b + ny * nz + nz] * (1 - fz) + v[b + ny * nz + nz + 1] * fz
        out[ok] = (c00 * (1 - fy) + c01 * fy) * (1 - fx) + (c10 * (1 - fy) + c11 * fy) * fx
        return out


DECALAGE_RAYON = (1.234e-4, 2.718e-4)   # les rayons évitent les sommets et arêtes posés sur des cotes rondes


def dedans_vote(bvh, lo, hi, h, etendue=None) -> np.ndarray:
    """Nœuds de la boîte [lo, hi] DANS le maillage fermé : parité des traversées d'un rayon parallèle à chaque axe,
    vote à 2 sur 3. (Le signe par la normale du plus proche point est faux sur les pièces en miroir, dont l'ordre des
    faces s'inverse, et sur les arêtes concaves : il a donné 382 000 cm³ pour la silhouette.)"""
    lo, hi = np.asarray(lo), np.asarray(hi)
    forme = tuple(int(x) for x in hi - lo + 1)
    votes = np.zeros(forme, np.int8)
    # les rayons partent et finissent HORS DU MAILLAGE (`etendue` = sa boîte), pas au bord de la boîte des nœuds : une
    # boîte qui coupe le maillage fausserait la parité (le champ h / 2 de la silhouette, autour du bras seulement)
    emin = lo * h if etendue is None else np.minimum(lo * h, etendue[0])
    emax = hi * h if etendue is None else np.maximum(hi * h, etendue[1])
    for a in range(3):
        b, c = [x for x in range(3) if x != a]
        coords = np.arange(lo[a], hi[a] + 1) * h
        depart, fin = emin[a] - 1.0, emax[a] + 1.0
        d = [0.0, 0.0, 0.0]
        d[a] = 1.0
        for jb in range(forme[b]):
            for jc in range(forme[c]):
                o = [0.0, 0.0, 0.0]
                o[b], o[c], o[a] = (lo[b] + jb) * h + DECALAGE_RAYON[0], (lo[c] + jc) * h + DECALAGE_RAYON[1], depart
                coupes = []
                while len(coupes) < 1000:
                    r = bvh.ray_cast(o, d, fin - o[a])
                    if r[0] is None:
                        break
                    coupes.append(r[0][a])
                    o[a] = r[0][a] + 1e-5
                if len(coupes) < 2:
                    continue
                dedans = np.searchsorted(np.asarray(coupes), coords) % 2 == 1
                idx = [slice(None)] * 3
                idx[b], idx[c] = jb, jc
                votes[tuple(idx)] += dedans
    return votes >= 2


def volume_maillage(co: np.ndarray, tri) -> float:
    """|volume| d'un maillage fermé (divergence, indépendant de l'orientation des faces)."""
    t = np.asarray(tri, dtype=np.int64)
    a, b, c = co[t[:, 0]], co[t[:, 1]], co[t[:, 2]]   # ordre-sommets: ok colonnes d'un tableau de triangles
    return abs(float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum()) / 6.0)


def point_dedans(bvh, p, longueur=400.0) -> bool:
    """Un point dans le maillage : parité d'un rayon par axe, vote à 2 sur 3 (comme dedans_vote)."""
    votes = 0
    for a in range(3):
        d = [0.0, 0.0, 0.0]
        d[a] = 1.0
        o = [p[0] + (DECALAGE_RAYON[0] if a != 0 else 0.0), p[1] + (DECALAGE_RAYON[1] if a != 1 else 0.0), p[2]]
        n = 0
        while n < 1000:
            r = bvh.ray_cast(o, d, longueur)
            if r[0] is None:
                break
            n += 1
            o = [r[0][0] + 1e-5 * d[0], r[0][1] + 1e-5 * d[1], r[0][2] + 1e-5 * d[2]]
        votes += n % 2
    return votes >= 2


def champ_bvh(bvh, lo, hi, h, limite, defaut=None, dedans=None, etendue=None) -> Champ:
    """Distance signée aux nœuds : module EXACT (plus proche point, arbre BVH), signe par `dedans` (vote de parité,
    `dedans_vote`) ; négative dedans. Au-delà de `limite` (si donnée) : limite. Hors de la boîte : `defaut` (limite par
    défaut ; −D pour la silhouette : dehors)."""
    ch = Champ(lo, hi, h, np.zeros(int(np.prod(np.asarray(hi) - np.asarray(lo) + 1))),
               limite if defaut is None else defaut)
    if dedans is None:
        dedans = dedans_vote(bvh, lo, hi, h, etendue)
    pts = (ch.noeuds() * h).tolist()
    out = np.empty(len(pts), np.float32)
    fn = bvh.find_nearest
    for n, p in enumerate(pts):
        r = fn(p, limite) if limite else fn(p)
        out[n] = limite if r[0] is None else r[3]
    out[dedans.ravel()] *= -1.0
    ch.v = out.reshape(ch.forme)
    ch.plat = ch.v.ravel()
    return ch


def corps_de(ch: Champ) -> Champ:
    """Le champ de la silhouette, compté POSITIF DANS le corps (« corps ≥ 0 » = dedans) ; hors boîte : −D, dehors."""
    ch.v = -ch.v
    ch.plat = ch.v.ravel()
    return ch


def boite(co: np.ndarray, h: float, marge: float):
    return np.floor((co.min(0) - marge) / h).astype(int), np.ceil((co.max(0) + marge) / h).astype(int)


# ------------------------------------------------------------------------------------------------ sites
class Site:
    def __init__(self, nom, els):
        self.nom = nom
        self.els = sorted(els, key=lambda e: e.nom)
        cos, tris, base = [], [], 0
        for e in self.els:
            co = e.monde(np.eye(4))
            cos.append(co)
            tris += [tuple(base + v for v in t) for t in e.tri]
            base += len(co)
        self.co = np.concatenate(cos)
        self.tri = tris
        self.bvh = BVHTree.FromPolygons(self.co.tolist(), tris, epsilon=0.0)
        self.d13 = sorted(e.nom for e in self.els if e.nom.startswith("D13_"))
        self.champ = {}

    def echantillon(self, pas: float) -> np.ndarray:
        """Un sommet par case de `pas` cm (le plus petit lexicographiquement : invariant à l'ordre des sommets)."""
        cles = np.floor(self.co / pas).astype(np.int64)
        ordre = np.lexsort((self.co[:, 2], self.co[:, 1], self.co[:, 0]))
        vus, out = set(), []
        for n in ordre.tolist():
            k = tuple(cles[n])
            if k not in vus:
                vus.add(k)
                out.append(n)
        return self.co[sorted(out, key=lambda n: tuple(self.co[n]))]

    def calculer_champ(self, h):
        """Champ du site : distance à l'union de ses pièces ; dedans = dans au moins une pièce (vote par pièce : des
        pièces qui se recouvrent fausseraient la parité de l'union)."""
        lo, hi = boite(self.co, h, D)
        dedans = np.zeros(tuple(int(x) for x in hi - lo + 1), bool)
        for e in self.els:
            co = e.monde(np.eye(4))
            elo = np.maximum(np.floor(co.min(0) / h).astype(int), lo)
            ehi = np.minimum(np.ceil(co.max(0) / h).astype(int), hi)
            bvh = BVHTree.FromPolygons(co.tolist(), e.tri, epsilon=0.0)
            m = dedans_vote(bvh, elo, ehi, h)
            s = tuple(slice(int(a - l), int(b - l + 1)) for a, b, l in zip(elo, ehi, lo))
            dedans[s] |= m
        self.champ[h] = champ_bvh(self.bvh, lo, hi, h, D, dedans=dedans)
        self.volumes = {"somme_des_pieces_cm3": round(sum(volume_maillage(e.monde(np.eye(4)), e.tri) for e in self.els), 2),
                        "noeuds_dedans_cm3": round(float(dedans.sum()) * h ** 3, 2)}


def construire_sites(els) -> dict:
    par = {}
    for e in els:
        s = ce.site_d_element(e.tronc, e.bras, e.jambe, e.cote, getattr(e, "os_b5", None))
        par.setdefault(s, []).append(e)
    manque = set(ce.sites()) - set(par)
    if manque:
        raise SystemExit(f"sites sans pièce : {sorted(manque)}")
    return {s: Site(s, par[s]) for s in sorted(par)}


# ------------------------------------------------------------------------------------------------ cinématique
def npm(M) -> np.ndarray:
    return np.array(M, dtype=float)


def poses_monde(cin, q, noms) -> dict:
    cache = {}
    return {s: npm(cin.monde(s, q, cache)) for s in noms}


def inv(M):
    R_ = M[:3, :3].T
    out = np.eye(4)
    out[:3, :3] = R_
    out[:3, 3] = -R_ @ M[:3, 3]
    return out


def appliquer(T, P):
    return P @ T[:3, :3].T + T[:3, 3]


def concordance(cin, butees_a1, rng) -> dict:
    """La cinématique Python (fr3d.checks.enveloppes) contre les matrices des scènes, à des poses tirées au hasard."""
    ecart = 0.0
    for _ in range(20):
        q = {i: float(rng.uniform(d["lo"], d["hi"])) for i, d in cin.ddls.items()}
        W = poses_monde(cin, q, ce.sites())
        # tronc : matrices_tronc_combinees (colonne) ; facteurs = total / somme des butées de la rotule
        mv = []
        for nom, (p, m) in (("flexion", ("flexion", "extension")), ("inclinaison", ("inclinaison_gauche", "inclinaison_droite")),
                            ("rotation", ("rotation_gauche", "rotation_droite"))):
            v = q[f"A1.{nom}"]
            d = cin.ddls[f"A1.{nom}"]
            mv.append((p, v / d["hi"]) if v >= 0 else (m, -v / -d["lo"]))
        Mt = scc.matrices_tronc_combinees("colonne", mv, butees_a1)
        ecart = max(ecart, float(np.abs(Mt["thorax"] - W["thorax"]).max()))
        for c in ce.COTES:
            def sg(i, p, m):
                v = q[i]
                return (p, v) if v >= 0 else (m, -v)
            ep = [sg(f"B2.{c}.flexion", "flexion", "extension"), ("abduction", q[f"B2.{c}.abduction"]),
                  sg(f"B2.{c}.rotation", "rotation_externe", "rotation_interne")]
            Mb = sep.matrices(c, {"epaule": ep, "coude": q[f"B3.{c}.flexion"], "prono": q[f"B4.{c}.pronation"],
                                  "flexion": q[f"B4.{c}.flexion"], "inclinaison": q[f"B4.{c}.inclinaison"]})
            for niv, s in (("humerus", "bras"), ("avant_bras", "avant_bras"), ("radius", "radius"), ("carpe", "carpe"),
                           ("main", "main")):
                ecart = max(ecart, float(np.abs(Mt["thorax"] @ Mb[niv] - W[f"{s}.{c}"]).max()))
            pj = {"hanche": [sg(f"C1.{c}.flexion", "flexion", "extension"), sg(f"C1.{c}.abduction", "abduction", "adduction"),
                             sg(f"C1.{c}.rotation", "rotation_interne", "rotation_externe")],
                  "genou": q[f"C2.{c}.flexion"],
                  "cheville": [sg(f"C3.{c}.talocrurale", "flexion_dorsale", "flexion_plantaire")],
                  "sous_talienne": [sg(f"C3.{c}.sous_talienne", "inversion", "eversion")],
                  "orteils": [sg(f"C4.{c}.extension", "extension", "flexion")]}
            Mj = jb.matrices_jambe(c, pj)
            for niv, s in (("femur", "cuisse"), ("tibia", "tibia"), ("talus", "talus"), ("pied", "pied"), ("orteils", "orteils")):
                ecart = max(ecart, float(np.abs(Mj[niv] - W[f"{s}.{c}"]).max()))
    return {"poses": 20, "ecart_max": ecart}


# ------------------------------------------------------------------------------------------------ pose de référence
def ajuster_reference(cin, sil_art) -> dict:
    """Pose de référence (doc § 1.2) : épaule (flexion, abduction) et coude ajustés sur coude et poignet de la silhouette
    en A-pose ; hanche (flexion, abduction) et genou sur genou et cheville. Grille 2° puis 0,1°, dans les butées."""
    from fr3d.articulations import b3_coude as B3
    from fr3d.articulations import b4_poignet as B4
    from fr3d.articulations import c2_genou as C2
    from fr3d.articulations import c3_cheville as C3
    ds = sil_art["details_silhouette"]
    cibles = {"bras": (("avant_bras.L", B3.centre("L"), ds["coude_apose_xyz"], "bras.L"),
                       ("main.L", B4.centre("L"), ds["poignet_apose_xyz"], "avant_bras.L")),
              "jambe": (("tibia.L", C2.centre("L"), ds["genou_xyz"], "cuisse.L"),
                        ("pied.L", C3.centre("L"), ds["cheville_xyz"], "tibia.L"))}
    ddl = {"bras": ("B2.L.flexion", "B2.L.abduction", "B3.L.flexion"),
           "jambe": ("C1.L.flexion", "C1.L.abduction", "C2.L.flexion")}
    q_ref, residus = {}, {}
    for m in ("bras", "jambe"):
        ids = ddl[m]

        def err(v):
            q = dict(zip(ids, v))
            cache = {}
            e = 0.0
            for _, p, cible, s in cibles[m]:
                x = ce.appliquer(cin.monde(s, q, cache), p)
                e += sum((x[a] - cible[a]) ** 2 for a in range(3))
            return e
        best = None
        for pas, rayon, centre in ((2.0, None, None), (0.1, 2.0, None)):
            axes = []
            for n, i in enumerate(ids):
                d = cin.ddls[i]
                lo, hi = (max(d["lo"], -30.0), min(d["hi"], 60.0)) if rayon is None else \
                    (max(d["lo"], best[1][n] - rayon), min(d["hi"], best[1][n] + rayon))
                axes.append([lo + pas * k for k in range(int(round((hi - lo) / pas)) + 1)])
            for a in axes[0]:
                for b in axes[1]:
                    for c in axes[2]:
                        e = err((a, b, c))
                        if best is None or e < best[0]:
                            best = (e, (a, b, c))
        for i, v in zip(ids, best[1]):
            q_ref[i] = round(v, 3)
            q_ref[i.replace(".L.", ".R.")] = round(v, 3)
        cache = {}
        residus[m] = {f"{s} ({lieu})": round(math.dist(ce.appliquer(cin.monde(s, q_ref, cache), p), cible), 3)
                      for (_, p, cible, s), lieu in zip(cibles[m], ("coude", "poignet") if m == "bras" else ("genou", "cheville"))}
    return {"q": q_ref, "residus_cm": residus,
            "cibles": {"coude": ds["coude_apose_xyz"], "poignet": ds["poignet_apose_xyz"], "genou": ds["genou_xyz"],
                       "cheville": ds["cheville_xyz"]},
            "source": "fr3d/exploration/mesures_silhouette.json#details_silhouette"}


# ------------------------------------------------------------------------------------------------ segments
class Segment:
    """Les nœuds candidats d'un segment de coque et leur marge d_B − d_A, par paire (min sur les poses)."""

    def __init__(self, site: Site, h, T_ref, sil: Champ):
        self.site, self.h, self.T_ref = site, h, T_ref
        ch = site.champ[h]
        idx = ch.noeuds()
        dA = ch.plat
        X = idx * h
        corps = sil.lire(appliquer(T_ref, X))
        garde = (dA >= -1.0) & (dA <= D - 0.5) & (corps >= -1.0)
        idx, X, dA, corps = idx[garde], X[garde], dA[garde], corps[garde]
        # blocs de 4 × 4 × 4 nœuds, contigus (tri par bloc puis par nœud : invariant à tout ordre d'entrée)
        bl = np.floor_divide(idx, BLOC)
        ordre = np.lexsort((idx[:, 2], idx[:, 1], idx[:, 0], bl[:, 2], bl[:, 1], bl[:, 0]))
        self.idx, self.X, self.dA, self.corps = idx[ordre], X[ordre], dA[ordre], corps[ordre]
        bl = bl[ordre]
        nouveau = np.ones(len(bl), bool)
        nouveau[1:] = np.any(bl[1:] != bl[:-1], axis=1)
        self.debut = np.nonzero(nouveau)[0]
        self.bloc = np.cumsum(nouveau) - 1
        self.centre_bloc = (bl[self.debut] * BLOC + (BLOC - 1) / 2) * h
        self.dA_max_bloc = np.maximum.reduceat(self.dA, self.debut)
        # borne de Lipschitz du champ trilinéaire (√3) × demi-diagonale du bloc
        self.rayon_bloc = math.sqrt(3) * math.sqrt(3) * (BLOC - 1) * h / 2
        self.candidat = (self.dA >= 0) & (self.corps >= 0)
        self.par_paire = {}      # voisin -> (marge min, index de pose)
        self.poses = {}          # voisin -> liste des poses évaluées (dicts)

    def marge(self, exclure=()):
        s = np.full(len(self.X), np.inf, np.float32)
        arg = np.full(len(self.X), -1, np.int32)
        for k, (v, _) in sorted(self.par_paire.items()):
            if k in exclure:
                continue
            m = v < s
            s[m] = v[m]
            arg[m] = sorted(self.par_paire).index(k)
        return s, arg

    def dense(self, valeurs, defaut):
        ch = self.site.champ[self.h]
        out = np.full(ch.forme, defaut, np.float32)
        loc = self.idx - ch.lo
        out[loc[:, 0], loc[:, 1], loc[:, 2]] = valeurs
        return Champ(ch.lo, ch.hi, self.h, out, defaut)

    def gabarit(self, seuil, exclure=()):
        s, _ = self.marge(exclure)
        return self.candidat & (s >= seuil)


def test_admissibilite(cin, sites, chemin_sites, exclusions, pts_adm, a, b):
    """La fonction q -> admissible (doc § 2.2) pour les sites du chemin : aucune ossature n'en pénètre une autre de plus
    de τ. Chaque paire de sites est testée dans un sens (les points du site qui en a le moins, dans le champ de l'autre),
    la paire (a, b) d'abord ; les paires en contact apparent au repos sont exclues."""
    tau = R["tau_cm"]
    h = R["h_cm"]
    tests = []
    for i, x in enumerate(chemin_sites):
        for y in chemin_sites[i + 1:]:
            if (x, y) in exclusions or (y, x) in exclusions:
                continue
            u, v = (x, y) if len(pts_adm[x]) <= len(pts_adm[y]) else (y, x)
            tests.append((0 if {x, y} == {a, b} else 1, u, v))
    tests.sort()

    def admissible(q):
        cle = ce.cle_pose(q)
        W = None
        for _, u, v in tests:
            k = (cle, u, v)
            if k not in CACHE_ADM:
                if W is None:
                    W = poses_monde(cin, q, chemin_sites)
                T = inv(W[v]) @ W[u]
                CACHE_ADM[k] = not bool((sites[v].champ[h].lire(appliquer(T, pts_adm[u])) < -tau).any())
            if not CACHE_ADM[k]:
                return False
        return True
    return admissible


CACHE_ADM = {}   # (pose, site u, site v) -> pas de pénétration : le même test sert à toutes les paires qui le partagent


def evaluer_poses(poses, admissible):
    """Admissibilité de chaque pose ; une pose non admissible est projetée sur le bord (bissection vers le repos, doc
    § 2.2). Renvoie (poses évaluées, admissibles, non admissibles, projetées)."""
    evaluees, n_adm, n_non, n_proj = [], 0, 0, 0
    for q in poses:
        if admissible(q):
            n_adm += 1
            evaluees.append(q)
            continue
        n_non += 1
        lo, hi = 0.0, 1.0
        for _ in range(R["bissections"]):
            mi = (lo + hi) / 2
            if admissible({k: v * mi for k, v in q.items()}):
                lo = mi
            else:
                hi = mi
        if lo > 0:
            n_proj += 1
            evaluees.append({k: v * lo for k, v in q.items()})
    return evaluees, n_adm, n_non, n_proj


def balayer(S, chB, cin, x, y, poses):
    """Marge minimale d_B − d_A (sous le plafond) des nœuds du segment S (site x) contre le site y (champ chB), sur une
    liste de poses ; et l'indice de la pose qui la donne. Les blocs qui ne peuvent rien améliorer sont sautés ; un nœud
    figé (marge < −1 cm) n'est plus suivi (doc § 3.3)."""
    mn = np.full(len(S.X), np.inf, np.float32)
    arg = np.full(len(S.X), -1, np.int32)
    utile = np.where(mn >= -1.0, np.minimum(mn, PLAFOND), -np.inf)
    smax = np.maximum.reduceat(utile, S.debut)
    for n, q in enumerate(poses):
        cache = {}
        T = inv(npm(cin.monde(y, q, cache))) @ npm(cin.monde(x, q, cache))
        borne = chB.lire(appliquer(T, S.centre_bloc)) - S.rayon_bloc - S.dA_max_bloc
        blocs = borne < smax
        if not blocs.any():
            continue
        sel = np.nonzero(blocs[S.bloc] & (mn >= -1.0))[0]
        if not len(sel):
            continue
        v = chB.lire(appliquer(T, S.X[sel])) - S.dA[sel]
        m = v < mn[sel]
        if m.any():
            mn[sel[m]] = v[m]
            arg[sel[m]] = n
            utile = np.where(mn >= -1.0, np.minimum(mn, PLAFOND), -np.inf)
            smax = np.maximum.reduceat(utile, S.debut)
    return mn, arg


# ------------------------------------------------------------------------------------------------ carte des épaisseurs
def axes_segments():
    from fr3d.articulations import a1_lombaire as A1
    from fr3d.articulations import a4_cou as A4
    from fr3d.articulations import b2_epaule as B2
    from fr3d.articulations import b3_coude as B3
    from fr3d.articulations import b4_poignet as B4
    from fr3d.articulations import c1_hanche as C1
    from fr3d.articulations import c2_genou as C2
    from fr3d.articulations import c3_cheville as C3
    from fr3d.articulations import c4_orteils as C4
    a1, a4 = [li["centre"] for li in A1.liaisons()], [li["centre"] for li in A4.liaisons()]
    hanches = (np.array(C1.centre("L")) + np.array(C1.centre("R"))) / 2
    mcp = np.mean([B5.centres_doigt(d)["mcp"] for d in B5.DOIGTS], axis=0)
    sommet = (0.0, a4[-1][1], 160.0)
    return {"bassin": (hanches, a1[0]), "thorax": (a1[-1], a4[0]), "cou": (a4[0], a4[1]), "tete": (a4[1], sommet),
            "bras.L": (B2.centre("L"), B3.centre("L")), "avant_bras.L": (B3.centre("L"), B4.centre("L")),
            "main.L": (B4.centre("L"), mcp), "cuisse.L": (C1.centre("L"), C2.centre("L")),
            "tibia.L": (C2.centre("L"), C3.centre("L")), "pied.L": (C3.centre("L"), C4.centre("L"))}


NOMS_DIR = {(0, 1): "gauche", (0, -1): "droite", (1, -1): "avant", (1, 1): "arrière", (2, 1): "haut", (2, -1): "bas"}


def nom_direction(v, segment):
    ordre = np.argsort(-np.abs(v))

    def nom(a):
        n = NOMS_DIR[(int(a), int(np.sign(v[a])))]
        if segment.endswith(".L") and a == 0:
            n = "latéral" if v[a] > 0 else "médial"
        return n
    out = nom(ordre[0])
    if abs(v[ordre[1]]) > 0.38:
        out += "-" + nom(ordre[1])
    return out


def carte(S: Segment, nom, P0, P1, seuil, sil: Champ, voisins_noms):
    """Carte des épaisseurs (doc § 1.3) : épaisseur, cause, au-dessus de l'ossature du segment."""
    s, arg = S.marge()
    ch_s = S.dense(np.where(np.isfinite(s), s, D), D)
    ch_arg = S.dense(arg.astype(np.float32), -1)
    chA = S.site.champ[S.h]
    P0, P1 = np.asarray(P0, float), np.asarray(P1, float)
    u = P1 - P0
    L = float(np.linalg.norm(u))
    u /= L
    av = np.array((0.0, -1.0, 0.0)) if abs(u[1]) < 0.9 else np.array((0.0, 0.0, 1.0))
    e1 = av - u * (av @ u)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(u, e1)
    rs = np.arange(0.0, D, R["pas_rayon_cm"])
    ep, cause, noms, rins = [], [], [], []
    for j in range(R["secteurs"]):
        th = 2 * math.pi * j / R["secteurs"]
        noms.append(nom_direction(math.cos(th) * e1 + math.sin(th) * e2, nom))
    for t in R["stations"]:
        lep, lca, lri = [], [], []
        for j in range(R["secteurs"]):
            th = 2 * math.pi * j / R["secteurs"]
            d = math.cos(th) * e1 + math.sin(th) * e2
            P = P0 + t * L * u + np.outer(rs, d)
            dA = chA.lire(P)
            os_ = np.nonzero(dA <= 0)[0]
            if len(os_) == 0:
                lep.append(None)
                lca.append("hors ossature")
                lri.append(None)
                continue
            i0 = int(os_.max())
            lri.append(round(float(rs[i0]), 3))
            corps = sil.lire(appliquer(S.T_ref, P))
            sv = ch_s.lire(P)
            dedans = (dA >= 0) & (corps >= 0) & (sv >= seuil) & (dA <= D - 0.5)
            if corps[i0] < 0:
                # l'ossature du segment sort elle-même de la silhouette : épaisseur NÉGATIVE = de combien elle dépasse
                # la peau (distance signée à la silhouette au point d'ossature le plus extérieur)
                lep.append(round(float(corps[i0]), 3))
                lca.append("ossature hors silhouette")
                continue
            hors = np.nonzero(~dedans[i0 + 1:])[0]
            i1 = i0 + 1 + (int(hors.min()) if len(hors) else len(rs) - i0 - 1)
            lep.append(round(float(rs[i1 - 1] - rs[i0]) if i1 - 1 > i0 else 0.0, 3))
            k = min(i1, len(rs) - 1)
            if corps[k] < 0:
                lca.append("silhouette")
            elif sv[k] < seuil:
                n = int(ch_arg.lire_proche(P[k:k + 1])[0])
                lca.append(voisins_noms[n] if 0 <= n < len(voisins_noms) else "voisin")
            else:
                lca.append("portée")
        ep.append(lep)
        cause.append(lca)
        rins.append(lri)
    return {"axe": [[round(float(x), 4) for x in P0], [round(float(x), 4) for x in P1]], "longueur_cm": round(L, 3),
            "noms_secteurs": noms, "epaisseur_cm": ep, "cause": cause, "r_in_cm": rins}


def resume(c, sites):
    def mini(filtre):
        best = None
        for t, (le, lc) in zip(R["stations"], zip(c["epaisseur_cm"], c["cause"])):
            if not filtre(t):
                continue
            for j, (v, ca) in enumerate(zip(le, lc)):
                if v is not None and (best is None or v < best["cm"]):
                    best = {"cm": v, "t": t, "secteur": j, "direction": c["noms_secteurs"][j], "cause": ca,
                            "provisoire": bool(ca in sites and sites[ca].d13)}
        return best
    a, b = R["corps_du_segment"]
    return {"corps": mini(lambda t: a - 1e-9 <= t <= b + 1e-9), "tout": mini(lambda t: True)}


def volume_et_carte(S, nom, axes, seuil, sil, sites):
    g = S.gabarit(seuil)
    voisins = sorted(S.par_paire)
    return int(g.sum()), carte(S, nom, *axes[nom], seuil, sil, voisins)


# ------------------------------------------------------------------------------------------------ épaisseur le long d'un rayon
def epaisseur_rayon(S, seuil, sil, p, n, depart_max=1.0, longueur=20.0):
    if getattr(S, "_ch_s", None) is None:
        s, _ = S.marge()
        S._ch_s = S.dense(np.where(np.isfinite(s), s, D), D)
    ch_s = S._ch_s
    chA = S.site.champ[S.h]
    ts = np.arange(0.0, longueur, R["pas_rayon_cm"])
    P = np.asarray(p, float) + np.outer(ts, np.asarray(n, float))
    dA, corps, sv = chA.lire(P), sil.lire(appliquer(S.T_ref, P)), ch_s.lire(P)
    dedans = (dA >= 0) & (corps >= 0) & (sv >= seuil) & (dA <= D - 0.5)
    idx = np.nonzero(dedans)[0]
    if len(idx) == 0 or ts[idx.min()] > depart_max:
        return 0.0
    i0 = int(idx.min())
    hors = np.nonzero(~dedans[i0:])[0]
    i1 = i0 + (int(hors.min()) if len(hors) else len(ts) - i0)
    return round(float(ts[i1 - 1] - ts[i0]), 3)


# ------------------------------------------------------------------------------------------------ cache (mode prep)
def site_scene(a):
    """La scène : silhouette, ossature publiée, sites (géométrie et arbres BVH)."""
    sc = ex.scene_vide()
    s_obj, _, s_info = ex.silhouette(sc, Path(a.bundle), 2)
    me_sil = s_obj.data
    me_sil.calc_loop_triangles()
    tri_sil = [tuple(t.vertices) for t in me_sil.loop_triangles]
    co_sil = np.array([tuple(v.co) for v in me_sil.vertices])
    sil_bvh = BVHTree.FromPolygons(co_sil.tolist(), tri_sil)
    gabarits, _ = ex.preparer_gabarits(Path(a.refs))
    coupes, _ = sep.preparer_coupes(gabarits)
    coupes_j, _ = jb.preparer_coupes(gabarits)
    coupes.update(coupes_j)
    mat = ex.materiau(cv.MATERIAUX["sq"]["nom"], cv.MATERIAUX["sq"]["couleur"], cv.MATERIAUX["sq"]["rugosite"])
    els = scc.elements(coupes, gabarits, mat, main="b5", droite=scc.DROITE_SCENE)
    sites = construire_sites(els)
    journal(f"{len(els)} éléments, {len(sites)} sites")
    return {"sites": sites, "sil_bvh": sil_bvh, "co_sil": co_sil, "tri_sil": tri_sil, "s_info": s_info}


def butees_a1(ddls):
    """Les butées par rotule de A1, celles de l'artefact dont part la cinématique (pas re-mesurées)."""
    return {"colonne": {mv: ddls[f"A1.{n}"]["rotules_plus" if s > 0 else "rotules_moins"]
                        for n, (mp, mm) in (("flexion", ("flexion", "extension")),
                                            ("inclinaison", ("inclinaison_gauche", "inclinaison_droite")),
                                            ("rotation", ("rotation_gauche", "rotation_droite")))
                        for mv, s in ((mp, 1), (mm, -1))}}


def mode_prep(a):
    """Tout ce que les calculs partagent, écrit une fois dans le cache (out/, non versionné)."""
    cache = Path(a.cache)
    cache.mkdir(parents=True, exist_ok=True)
    sc = site_scene(a)
    sites = sc["sites"]
    ddls = ce.ddl_depuis_artefacts(RACINE)
    cin = ce.Cinematique(ddls)
    erreurs, durees = [], {}
    conc = concordance(cin, butees_a1(ddls), np.random.default_rng(24))
    journal(f"concordance cinématique : {conc}")
    if conc["ecart_max"] > ce.TOLERANCE_CINEMATIQUE_CM:   # mathutils calcule en simple précision
        erreurs.append(f"cinématique : écart {conc['ecart_max']} aux matrices des scènes")
    h, h2 = R["h_cm"], R["h_affinage_cm"]
    t0 = time.time()
    for s in sorted(sites):
        sites[s].calculer_champ(h)
        journal(f"  champ {s} : {sites[s].volumes}")
    seg_af = R["segment_affinage"]
    voisins_af = ["thorax", seg_af.replace("bras", "avant_bras")]
    for s in [seg_af] + voisins_af:
        sites[s].calculer_champ(h2)
    durees["champs_sites_s"] = round(time.time() - t0, 1)
    sil_art = json.loads((RACINE / "fr3d/exploration/mesures_silhouette.json").read_text(encoding="utf-8"))
    ref = ajuster_reference(cin, sil_art)
    journal(f"pose de référence : {ref['q']} ; résidus {ref['residus_cm']}")
    t0 = time.time()
    co_sil = sc["co_sil"]
    lo, hi = boite(co_sil, h, 1.0)
    etendue = (co_sil.min(0), co_sil.max(0))
    sil = corps_de(champ_bvh(sc["sil_bvh"], lo, hi, h, None, defaut=-D, etendue=etendue))
    T_af = npm(cin.monde(seg_af, ref["q"]))
    lo2, hi2 = boite(appliquer(T_af, sites[seg_af].co), h2, D)
    lo2 = np.maximum(lo2, np.floor(co_sil.min(0) / h2 - 2).astype(int))
    hi2 = np.minimum(hi2, np.ceil(co_sil.max(0) / h2 + 2).astype(int))
    sil2 = corps_de(champ_bvh(sc["sil_bvh"], lo2, hi2, h2, None, defaut=-D, etendue=etendue))
    durees["champ_silhouette_s"] = round(time.time() - t0, 1)
    centre = sil.lire(np.array([[0.0, -9.7, 100.0]]))[0]   # sur l'axe de la colonne A1
    if centre <= 0:
        erreurs.append(f"silhouette : le centre du tronc n'est pas dedans ({centre})")
    n_dedans = int((sil.plat >= 0).sum())
    vol_sil = volume_maillage(co_sil, sc["tri_sil"])
    journal(f"silhouette : {n_dedans} nœuds dedans ({n_dedans * h ** 3:.0f} cm³ ; maillage {vol_sil:.0f} cm³)")
    if abs(n_dedans * h ** 3 - vol_sil) > 0.03 * vol_sil:
        erreurs.append(f"silhouette : volume des nœuds dedans {n_dedans * h ** 3:.0f} ≠ maillage {vol_sil:.0f} cm³ (± 3 %)")
    pts_adm = {s: sites[s].echantillon(1.0) for s in sites}
    pts_ci = {s: sites[s].echantillon(2.0) for s in sites}
    exclusions = [(x, y) for x in sorted(sites) for y in sorted(sites)
                  if x != y and (sites[y].champ[h].lire(pts_adm[x]) < -R["tau_cm"]).any()]
    journal(f"paires en contact apparent au repos (exclues de l'admissibilité) : {exclusions}")
    tableaux = {}
    for s, st in sites.items():
        for hh, ch in st.champ.items():
            tableaux[f"champ|{s}|{hh}|lo"], tableaux[f"champ|{s}|{hh}|hi"] = ch.lo, ch.hi
            tableaux[f"champ|{s}|{hh}|v"] = ch.v
        tableaux[f"pts_adm|{s}"], tableaux[f"pts_ci|{s}"] = pts_adm[s], pts_ci[s]
    for nom, ch in (("sil", sil), ("sil2", sil2)):
        tableaux[f"{nom}|lo"], tableaux[f"{nom}|hi"], tableaux[f"{nom}|v"], tableaux[f"{nom}|h"] = \
            ch.lo, ch.hi, ch.v, np.array([ch.h])
    np.savez(cache / "cache.npz", **tableaux)
    meta = {"ref": ref, "concordance": conc, "exclusions": exclusions, "erreurs": erreurs, "durees": durees,
            "s_info": sc["s_info"], "bundle_sha256": ex.sha256(Path(a.bundle)), "volume_silhouette_cm3": vol_sil,
            "sites": {s: {"elements": len(st.els), "sommets": len(st.co), "d13": st.d13, "volumes": st.volumes}
                      for s, st in sorted(sites.items())}}
    (cache / "cache.json").write_text(json.dumps(meta, ensure_ascii=False, default=float), encoding="utf-8")
    journal(f"cache écrit : {cache} ; erreurs {erreurs}")


class SiteCache:
    """Un site relu du cache : ses champs, ses pièces de Dummy 13."""

    def __init__(self, nom, champ, d13):
        self.nom, self.champ, self.d13 = nom, champ, d13


def charger_cache(chemin):
    cache = Path(chemin)
    meta = json.loads((cache / "cache.json").read_text(encoding="utf-8"))
    z = np.load(cache / "cache.npz")
    champs = {}
    for k in z.files:
        if k.startswith("champ|") and k.endswith("|v"):
            _, s, hh, _ = k.split("|")
            hh_f = float(hh)
            champs.setdefault(s, {})[hh_f] = Champ(z[f"champ|{s}|{hh}|lo"], z[f"champ|{s}|{hh}|hi"], hh_f, z[k], D)
    sil = {nom: Champ(z[f"{nom}|lo"], z[f"{nom}|hi"], float(z[f"{nom}|h"][0]), z[f"{nom}|v"], -D) for nom in ("sil", "sil2")}
    sites = {s: SiteCache(s, champs[s], meta["sites"][s]["d13"]) for s in sorted(champs)}
    pts_adm = {s: z[f"pts_adm|{s}"] for s in sites}
    pts_ci = {s: z[f"pts_ci|{s}"] for s in sites}
    ddls = ce.ddl_depuis_artefacts(RACINE)
    cin = ce.Cinematique(ddls)
    return {"meta": meta, "sites": sites, "sil": sil["sil"], "sil2": sil["sil2"], "pts_adm": pts_adm, "pts_ci": pts_ci,
            "ddls": ddls, "cin": cin, "ref": meta["ref"], "exclusions": {tuple(e) for e in meta["exclusions"]},
            "specs": ce.paires_calculees(cin), "segs": {}}


def segment(ctx, s, h=None):
    h = R["h_cm"] if h is None else h
    if (s, h) not in ctx["segs"]:
        sil = ctx["sil"] if h == R["h_cm"] else ctx["sil2"]
        ctx["segs"][(s, h)] = Segment(ctx["sites"][s], h, npm(ctx["cin"].monde(s, ctx["ref"]["q"])), sil)
    return ctx["segs"][(s, h)]


# ------------------------------------------------------------------------------------------------ tâches (mode travail)
def nom_fichier(cle):
    return cle.replace(" / ", "__").replace(".", "_")


def poses_de_tache(ctx, cle, k):
    spec = ctx["specs"][cle]
    ids = spec["ddl"]
    return ce.poses_nouvelles(ids, ctx["ddls"], k, ctx["ref"]["q"], ce.articulations_du_chemin(ctx["cin"], ids))


def faire_tache(ctx, t, sortie):
    """Une tâche : (paire, niveau, tranche de poses) — admissibilité, projection, marges — ou (affinage, paire, tranche
    des poses évaluées). Écrit ses minima en creux (nœuds sous le plafond) et ses comptes."""
    t0 = time.time()
    cin, cle = ctx["cin"], t["cle"]
    spec = ctx["specs"][cle]
    x, y = spec["a"], spec["b"]
    calc = set(ce.segments_calcules())
    out, meta = {}, {"tache": t, "ddl": spec["ddl"]}
    if t["type"] == "niveau":
        poses = poses_de_tache(ctx, cle, t["k"])[t["debut"]:t["fin"]]
        chemin = cin.chemin(x, y)[0]
        adm = test_admissibilite(cin, ctx["sites"], chemin, ctx["exclusions"], ctx["pts_adm"], x, y)
        if t["k"] == 0 and t["debut"] == 0:
            meta["repos_admissible"] = bool(adm({}))
        ev, na, nn, npj = evaluer_poses(poses, adm)
        meta.update({"admissibles": na, "non_admissibles": nn, "projetees": npj, "poses": poses_json(ev)})
        h = R["h_cm"]
        if t["k"] > R["niveau_max"]:
            # essai de la règle d'arrêt (révision 5) : seul le segment nommé reçoit ce niveau, l'autre bout garde le sien
            calc = calc & set(R["borne_superieure"])
    else:
        ev = poses_evaluees(Path(sortie).parent, cle, t["kmax"])[t["debut"]:t["fin"]]
        h = R["h_affinage_cm"]
        calc = {R["segment_affinage"]}
    for z, w in ((x, y), (y, x)):
        if z not in calc:
            continue
        S = segment(ctx, z, h)
        mn, arg = balayer(S, ctx["sites"][w].champ[h], cin, z, w, ev)
        garde = np.nonzero(mn < PLAFOND)[0].astype(np.int32)
        out[f"{z}|idx"], out[f"{z}|val"], out[f"{z}|arg"] = garde, mn[garde], arg[garde]
    meta["duree_s"] = round(time.time() - t0, 2)
    np.savez(sortie + ".npz", **out)
    Path(sortie + ".json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")


def poses_json(poses):
    return [{k: float(v) for k, v in sorted(q.items())} for q in poses]


def fichiers_niveau(dossier, cle, k):
    return sorted(Path(dossier).glob(f"{nom_fichier(cle)}__k{k}__t*.json"),
                  key=lambda p: int(p.stem.rsplit("__t", 1)[1]))


def poses_evaluees(dossier, cle, kmax):
    out = []
    for k in range(kmax + 1):
        for f in fichiers_niveau(dossier, cle, k):
            out += json.loads(f.read_text(encoding="utf-8"))["poses"]
    return out


def mode_travail(a):
    ctx = charger_cache(a.cache)
    taches = json.loads(Path(a.taches).read_text(encoding="utf-8"))
    for t in taches:
        sortie = str(Path(a.resultats) / (f"{nom_fichier(t['cle'])}__k{t['k']}__t{t['tranche']}" if t["type"] == "niveau"
                                          else f"{nom_fichier(t['cle'])}__affinage__t{t['tranche']}"))
        if Path(sortie + ".json").is_file():
            continue
        faire_tache(ctx, t, sortie)
        journal(f"tâche {t['type']} {t['cle']} k{t.get('k', t.get('kmax'))} t{t['tranche']} : faite")


# ------------------------------------------------------------------------------------------------ assemblage (mode final)
class Resultats:
    """Les résultats des tâches d'une paire, relus : minima par niveau (cumulés), poses évaluées, comptes."""

    def __init__(self, dossier, cle, z_tailles, ddl=None):
        self.cle, self.niveaux = cle, {}
        for k in range(NIVEAU_MAX_LU + 1):
            fs = fichiers_niveau(dossier, cle, k)
            if not fs:
                continue
            self.niveaux[k] = [(json.loads(f.read_text(encoding="utf-8")), NpzParesseux(str(f)[:-5] + ".npz"))
                               for f in fs]
            for meta, _ in self.niveaux[k]:
                if ddl is not None and meta.get("ddl", ddl) != ddl:
                    raise SystemExit(f"{cle} : résultat calculé avec d'autres DDL ({meta.get('ddl')}) que la règle ({ddl})")
        self.z_tailles = z_tailles

    def kmax(self):
        return max(self.niveaux) if self.niveaux else -1

    def minima(self, z, k):
        """(marge min, index global de pose) du segment z, poses des niveaux ≤ k."""
        n = self.z_tailles[z]
        mn = np.full(n, np.inf, np.float32)
        arg = np.full(n, -1, np.int32)
        decal = 0
        for kk in range(k + 1):
            for meta, z_ in self.niveaux.get(kk, []):
                if f"{z}|idx" in z_.files:
                    i, v, g = z_[f"{z}|idx"], z_[f"{z}|val"], z_[f"{z}|arg"]
                    m = v < mn[i]
                    mn[i[m]], arg[i[m]] = v[m], g[m] + decal
                decal += len(meta["poses"])
        return mn, arg

    def poses(self, k):
        return [q for kk in range(k + 1) for meta, _ in self.niveaux.get(kk, []) for q in meta["poses"]]

    def compte(self, k):
        c = {"admissibles": 0, "non_admissibles": 0, "projetees": 0, "evaluees": 0, "duree_s": 0.0}
        for kk in range(k + 1):
            for meta, _ in self.niveaux.get(kk, []):
                for x in ("admissibles", "non_admissibles", "projetees"):
                    c[x] += meta[x]
                c["evaluees"] += len(meta["poses"])
                c["duree_s"] += meta["duree_s"]
        return c

    def repos_admissible(self):
        return next((m["repos_admissible"] for m, _ in self.niveaux.get(0, []) if "repos_admissible" in m), None)


def plan_niveaux(ctx, res, calc):
    """La règle des niveaux (doc §§ 3.2 et 3.4, appliquée aux résultats) : criblage au niveau 0 ; niveaux 1 et 2 pour
    les paires retenues ; niveau 3 pour les paires retenues qui touchent le segment de raffinement ou un segment non
    convergé au niveau 2. Renvoie (retenues, marge de criblage, paires de niveau 3, historique de convergence)."""
    h = R["h_cm"]
    sites, sil = ctx["sites"], ctx["sil"]
    axes = axes_segments()
    specs = ctx["specs"]

    def charger(k_de):
        for s in calc:
            S = segment(ctx, s)
            S.par_paire = {}
        for cle, (k_paire) in k_de.items():
            sp = specs[cle]
            for z, w in ((sp["a"], sp["b"]), (sp["b"], sp["a"])):
                if z in calc:
                    segment(ctx, z).par_paire[w] = res[cle].minima(z, k_paire(z))
    # niveau 0, criblage
    charger({c: (lambda z: 0) for c in specs})
    seuil0 = 2 * R["marge_min_cm"]
    marges, retenues = {}, set()
    for cle, sp in sorted(specs.items()):
        mins = []
        for z, w in ((sp["a"], sp["b"]), (sp["b"], sp["a"])):
            if z not in calc:
                continue
            S = segment(ctx, z)
            autres, _ = S.marge(exclure={w})
            libres = S.candidat & (autres >= seuil0)
            mins.append(float(np.min(S.par_paire[w][0][libres])) if libres.any() else math.inf)
        marges[cle] = min(mins)
        if marges[cle] < R["crible_cm"]:
            retenues.add(cle)
    hist_plan = {s: [] for s in calc}     # seuil 0,5 cm : la règle d'origine qui a choisi les paires de niveau 3
    historique = {s: [] for s in calc}    # seuil fixe (révision 5) et stabilité du champ : ce qui juge
    champs = {}

    def instantane(k, k_de):
        charger(k_de)
        for s in calc:
            entree_plan, entree, champs[s] = instantanes_segment(ctx, s, k, axes, sil, sites, champs.get(s))
            hist_plan[s].append(entree_plan)
            historique[s].append(entree)
    for k in range(R["niveau_production"] + 1):
        instantane(k, {c: (lambda z, k=k, c=c: k if c in retenues else 0) for c in specs})
    # niveau 3 pour tout segment qui ne converge pas STRICTEMENT au niveau 2 (règle d'origine, § 3.4 ; la révision 5 ne
    # retire aucun calcul : le choix reste lu au seuil 0,5 cm, comme il a été fait)
    a_raffiner = {s for s in calc if s == R["segment_affinage"] or not ce.converge_origine(hist_plan[s])}
    niveau3 = sorted(c for c in retenues if {specs[c]["a"], specs[c]["b"]} & a_raffiner)
    touches = {z for c in niveau3 for z in (specs[c]["a"], specs[c]["b"]) if z in calc}
    return {"retenues": retenues, "marges": marges, "niveau3": niveau3, "historique": historique,
            "hist_plan": hist_plan, "champs": champs, "a_raffiner": a_raffiner, "segments_niveau3": touches}


def champ_suivi(S):
    """s = min sur les paires de d_B − d_A, lu dans [−1 cm ; plafond] (révision 5 bis, § 3.7) : sous −1 cm un nœud est
    figé et n'est plus suivi (§ 3.3), au-dessus du plafond sa marge n'est pas affinée (inf = au moins le plafond)."""
    s, _ = S.marge()
    return np.clip(np.where(np.isfinite(s), s, PLAFOND), R["champ_suivi_bas_cm"], PLAFOND).astype(np.float64)


def stabilite_champ(S, avant, apres):
    """(p99, max, nœuds) de |s_k − s_{k−1}| sur les nœuds candidats dont s est sous le plafond à l'un des deux niveaux."""
    suivis = S.candidat & (np.minimum(avant, apres) < PLAFOND)
    if not suivis.any():
        return 0.0, 0.0, 0
    d = np.abs(apres[suivis] - avant[suivis])
    return round(float(np.percentile(d, 99)), 4), round(float(d.max()), 4), int(suivis.sum())


def instantanes_segment(ctx, s, k, axes, sil, sites, champ_avant):
    """Les deux lectures d'un segment à un niveau : au seuil 0,5 cm (plan d'origine) et au seuil fixe (révision 5), avec
    la stabilité du champ par rapport au niveau précédent. Renvoie (entrée plan, entrée jugée, champ suivi)."""
    h = R["h_cm"]
    S = segment(ctx, s)
    cand = int(S.candidat.sum())
    n0, c0 = volume_et_carte(S, s, axes, 2 * R["marge_min_cm"], sil, sites)
    n, c = volume_et_carte(S, s, axes, ce.seuil_fixe(), sil, sites)
    ch = champ_suivi(S)
    entree = {"k": k, "noeuds": n, "volume_cm3": round(n * h ** 3, 3), "entame_noeuds": cand - n, "candidats": cand,
              "carte": c["epaisseur_cm"]}
    if champ_avant is not None:
        p99, mx, ns = stabilite_champ(S, champ_avant, ch)
        entree.update({"champ_p99_cm": p99, "champ_max_cm": mx, "champ_noeuds_suivis": ns})
    return ({"k": k, "noeuds": n0, "volume_cm3": round(n0 * h ** 3, 3), "entame_noeuds": cand - n0, "candidats": cand,
             "carte": c0["epaisseur_cm"]}, entree, ch)


SEGMENTS_ETAPE2 = ("cou", "pied.L", "tibia.L", "bras.L", "avant_bras.L", "thorax", "tete", "bassin")


def comparer(ctx, plan, axes, sil, sites, sortie):
    """Révision 5, étape 2 (§ 3.7) : pour chaque segment déjà stable et l'avant-bras, aux niveaux retenus par la règle
    d'origine, volume et carte au seuil couplé (2 × max(0,25 ; 2 Δt), Δt lu sur les cartes au seuil 0,5 cm comme il
    l'était ; Δ_grille écarté) contre le seuil fixe. Règle d'arrêt : un écart de volume > 1 % arrête la passe."""
    h = R["h_cm"]
    lignes, arret = {}, []
    for s in SEGMENTS_ETAPE2:
        S = segment(ctx, s)
        hp = plan["hist_plan"][s]
        dt = ce.variation_carte(hp[-2], hp[-1])
        seuil_c = 2 * ce.marge_couplee(dt)
        seuil_f = ce.seuil_fixe()
        vals = {}
        for nom, seuil in (("couple", seuil_c), ("fixe", seuil_f)):
            n, c = volume_et_carte(S, s, axes, seuil, sil, sites)
            vals[nom] = {"seuil_cm": round(seuil, 4), "noeuds": n, "volume_cm3": round(n * h ** 3, 3),
                         "carte": c["epaisseur_cm"]}
        a_, b_ = vals["couple"], vals["fixe"]
        paires = [(x, y) for la, lb in zip(a_["carte"], b_["carte"]) for x, y in zip(la, lb)
                  if x is not None and y is not None]
        pos = [(x, y) for x, y in paires if x > 0 or y > 0]
        moy_a = sum(max(x, 0.0) for x, _ in pos) / max(len(pos), 1)
        moy_b = sum(max(y, 0.0) for _, y in pos) / max(len(pos), 1)
        dv = (b_["volume_cm3"] - a_["volume_cm3"]) / max(a_["volume_cm3"], 1e-9)
        r = {"niveau": hp[-1]["k"], "delta_t_seuil_0_5_cm": round(dt, 4), **{f"{k}_{x}": v[x] for k, v in vals.items()
                                                                            for x in ("seuil_cm", "volume_cm3")},
             "ecart_volume": round(dv, 6), "carte_ecart_max_cm": round(max((abs(y - x) for x, y in paires), default=0.0), 4),
             "carte_moyenne_couple_cm": round(moy_a, 4), "carte_moyenne_fixe_cm": round(moy_b, 4),
             "ecart_carte_moyenne": round((moy_b - moy_a) / max(moy_a, 1e-9), 6)}
        lignes[s] = r
        journal(f"étape 2 — {s} (niveau {r['niveau']}) : seuil couplé {r['couple_seuil_cm']} cm -> {r['couple_volume_cm3']} "
                f"cm³ ; seuil fixe {r['fixe_seuil_cm']} cm -> {r['fixe_volume_cm3']} cm³ ; volume {dv:+.3%} ; carte "
                f"max {r['carte_ecart_max_cm']} cm, moyenne {r['ecart_carte_moyenne']:+.3%}")
        if abs(dv) > R["ecart_decouplage_max"]:
            arret.append(s)
    # le bon test (révision 5, point 2) : convergence entre les deux derniers niveaux retenus, AU SEUIL FIXE ; la
    # comparaison couplé / fixe ci-dessus ne documente plus que le biais du seuil couplé
    conv = {}
    for s in SEGMENTS_ETAPE2:
        nv = plan["historique"][s]
        ok, dv, dt = ce.converge(nv)
        a_, b_ = nv[-2], nv[-1]
        cf = carte(segment(ctx, s), s, *axes[s], ce.seuil_fixe(), sil, sorted(segment(ctx, s).par_paire))
        noms = cf["noms_secteurs"]
        cause = {(t, j): cf["cause"][i][j] for i, t in enumerate(R["stations"]) for j in range(R["secteurs"])}
        cases = sorted(((abs((y or 0.0) - (x or 0.0)), t, j, x, y)
                        for t, la, lb in zip(R["stations"], a_["carte"], b_["carte"])
                        for j, (x, y) in enumerate(zip(la, lb)) if x is not None or y is not None), reverse=True)[:3]
        conv[s] = {"pas": [a_["k"], b_["k"]], "volumes_cm3": [x["volume_cm3"] for x in nv],
                   "variation_carte_cm": round(dt, 4), "champ_p99_cm": b_.get("champ_p99_cm"),
                   "champ_max_cm": b_.get("champ_max_cm"), "champ_noeuds_suivis": b_.get("champ_noeuds_suivis"),
                   "variation_volume": round(dv, 6), "converge": ok,
                   "cases_qui_bougent": [{"ecart_cm": round(e, 4), "t": t, "secteur": j, "direction": noms[j],
                                          "avant_cm": x, "apres_cm": y, "cause_au_dernier_niveau": cause[(t, j)]}
                                         for e, t, j, x, y in cases]}
        journal(f"convergence au seuil fixe — {s} (niveau {a_['k']} -> {b_['k']}) : carte {dt:.3f} cm, champ p99 "
                f"{b_.get('champ_p99_cm')} cm (max {b_.get('champ_max_cm')}, {b_.get('champ_noeuds_suivis')} nœuds) -> "
                f"{'CONVERGÉ' if ok else 'NON CONVERGÉ'} ; cases {conv[s]['cases_qui_bougent']}")
    out = {"convergence_seuil_fixe": conv, "non_convergents": [s for s in SEGMENTS_ETAPE2 if not conv[s]["converge"]],
           "documentation_du_biais": {"segments": lignes, "note": "seuil couplé contre seuil fixe : ne juge plus "
                                      "(le seuil couplé était lui-même biaisé, § 7)"}}
    Path(sortie).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    journal(f"comparaison écrite : {sortie} ; non convergés au seuil fixe : {out['non_convergents'] or 'aucun'} "
            f"(biais couplé / fixe > 1 % : {arret})")


PAIRES_COINS = ("avant_bras.L / bassin", "avant_bras.L / cuisse.L")
DDL_COINS = ("B2.L.flexion", "B2.L.abduction", "B2.L.rotation", "B3.L.flexion")


def classer_pose(q, ids, ddls, k):
    """Où est une pose dans la boîte de ses DDL : nombre de DDL en butée, et si elle est sur la grille du niveau k
    (sinon : projetée sur le bord de l'admissible, § 2.2)."""
    en_butee, sur_grille = 0, True
    for i in ids:
        v, lo, hi = q.get(i, 0.0), ddls[i]["lo"], ddls[i]["hi"]
        en_butee += abs(v - lo) < 1e-6 or abs(v - hi) < 1e-6
        n = ce.intervalles(ddls[i], k)
        if n:
            u = (v - lo) / ((hi - lo) / n)
            sur_grille &= abs(u - round(u)) < 1e-6
    return {"ddl_en_butee": int(en_butee), "sur_la_grille": bool(sur_grille)}


def coins_amplitude(ctx, plan, res, axes, sil, sites, sortie):
    """Mesure (brief du 2026-12-08, coins d'amplitude), sans rien changer à l'artefact :
    1. diagnostic : pour les cases de la carte d'avant_bras.L qui bougent du niveau 2 au niveau 3, la pose qui donne la
       marge minimale des nœuds du rayon, aux niveaux 2 et 3, et où elle est dans la boîte de ses DDL ;
    2. expérience : les 16 coins épaule (3 DDL) × coude, admissibilité testée et projection comptée, ajoutés aux poses
       des paires avant_bras.L / bassin et / cuisse.L ; carte au seuil fixe et convergence 2 -> 3 avant / après."""
    h = R["h_cm"]
    s = "avant_bras.L"
    cin, specs, ddls = ctx["cin"], ctx["specs"], ctx["ddls"]
    S = segment(ctx, s)
    seuil = ce.seuil_fixe()

    def niveau_paire(c, k):
        sp = specs[c]
        if c not in plan["retenues"]:
            return 0
        return min(k, 3 if c in plan["niveau3"] else 2)

    def charger_s(k, extra=None):
        S.par_paire = {}
        for c, sp in specs.items():
            if s not in (sp["a"], sp["b"]):
                continue
            w = sp["b"] if sp["a"] == s else sp["a"]
            mn, arg = res[c].minima(s, niveau_paire(c, k))
            if extra and c in extra:
                mn = np.minimum(mn, extra[c])
            S.par_paire[w] = (mn, arg)
        S._ch_s = None

    def instant(k, extra=None):
        charger_s(k, extra)
        n, c = volume_et_carte(S, s, axes, seuil, sil, sites)
        return n, c, champ_suivi(S)

    # --- avant (doit redonner la variation de 1,10 cm du tour précédent)
    n2, c2, ch2 = instant(2)
    n3, c3, ch3 = instant(3)
    var0 = ce.variation_carte({"carte": c2["epaisseur_cm"]}, {"carte": c3["epaisseur_cm"]})
    p990, mx0, ns0 = stabilite_champ(S, ch2, ch3)
    cases = sorted(((abs((y or 0.0) - (x or 0.0)), t, j, x, y)
                    for t, la, lb in zip(R["stations"], c2["epaisseur_cm"], c3["epaisseur_cm"])
                    for j, (x, y) in enumerate(zip(la, lb)) if x is not None or y is not None), reverse=True)[:3]

    # --- 1. diagnostic : les poses qui entaillent les nœuds des rayons des cases qui bougent
    index = {tuple(int(v) for v in n): i for i, n in enumerate(S.idx)}
    P0, P1 = np.asarray(axes[s][0], float), np.asarray(axes[s][1], float)
    u = P1 - P0
    L = float(np.linalg.norm(u))
    u /= L
    av = np.array((0.0, -1.0, 0.0)) if abs(u[1]) < 0.9 else np.array((0.0, 0.0, 1.0))
    e1 = av - u * (av @ u)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(u, e1)
    diag = []
    for e, t, j, x, y in cases:
        i_st = R["stations"].index(t)
        r_in = c3["r_in_cm"][i_st][j] or 0.0
        th = 2 * math.pi * j / R["secteurs"]
        d = math.cos(th) * e1 + math.sin(th) * e2
        rs = np.arange(r_in, r_in + max(x or 0.0, y or 0.0) + 1.0, h / 2)
        noeuds = sorted({index[k_] for k_ in (tuple(int(v) for v in np.rint((P0 + t * L * u + r * d) / h)) for r in rs)
                         if k_ in index})
        par_paire = []
        for c in PAIRES_COINS:
            ids = specs[c]["ddl"]
            for k in (2, 3):
                mn, arg = res[c].minima(s, niveau_paire(c, k))
                poses = res[c].poses(niveau_paire(c, k))
                sel = [i for i in noeuds if arg[i] >= 0]
                if not sel:
                    continue
                i_min = min(sel, key=lambda i: mn[i])
                q = poses[int(arg[i_min])]
                par_paire.append({"paire": c, "niveau": k, "marge_min_cm": round(float(mn[i_min]), 4),
                                  "pose": {kk: round(v, 3) for kk, v in sorted(q.items())},
                                  **classer_pose(q, ids, ddls, niveau_paire(c, k))})
        diag.append({"t": t, "secteur": j, "direction": c3["noms_secteurs"][j], "niveau2_cm": x, "niveau3_cm": y,
                     "noeuds_du_rayon": len(noeuds), "poses_qui_entaillent": par_paire})
        journal(f"coins — diagnostic case t={t} secteur {j} ({x} -> {y} cm) : {par_paire}")

    # --- 2. expérience : 16 coins épaule × coude
    coins = [dict(zip(DDL_COINS, v)) for v in itertools.product(*[(ddls[i]["lo"], ddls[i]["hi"]) for i in DDL_COINS])]
    extra, comptes = {}, {}
    for c in PAIRES_COINS:
        sp = specs[c]
        w = sp["b"] if sp["a"] == s else sp["a"]
        chemin = cin.chemin(s, w)[0]
        adm = test_admissibilite(cin, ctx["sites"], chemin, ctx["exclusions"], ctx["pts_adm"], s, w)
        ev, na, nn, npj = evaluer_poses(coins, adm)
        mn, _ = balayer(S, ctx["sites"][w].champ[h], cin, s, w, ev)
        extra[c] = mn
        mn_avant, _ = res[c].minima(s, niveau_paire(c, 3))
        comptes[c] = {"coins": len(coins), "admissibles": na, "non_admissibles": nn, "projetes": npj,
                      "evalues": len(ev),
                      "noeuds_entailles_plus_profond": int(((mn < mn_avant) & S.candidat & (mn < seuil)).sum())}
        journal(f"coins — {c} : {comptes[c]}")
    m2, d2, k2 = instant(2, extra)
    m3, d3, k3 = instant(3, extra)
    var1 = ce.variation_carte({"carte": d2["epaisseur_cm"]}, {"carte": d3["epaisseur_cm"]})
    p991, mx1, ns1 = stabilite_champ(S, k2, k3)
    out = {"segment": s, "paires": list(PAIRES_COINS), "ddl_des_coins": list(DDL_COINS),
           "ddl_des_paires": {c: specs[c]["ddl"] for c in PAIRES_COINS},
           "avant": {"variation_carte_cm": round(var0, 4), "champ_p99_cm": p990, "champ_max_cm": mx0,
                     "noeuds_suivis": ns0, "volumes_cm3": [round(n2 * h ** 3, 3), round(n3 * h ** 3, 3)],
                     "converge": var0 <= R["seuil_carte_cm"] and p990 <= R["seuil_champ_p99_cm"]},
           "apres_coins": {"variation_carte_cm": round(var1, 4), "champ_p99_cm": p991, "champ_max_cm": mx1,
                           "noeuds_suivis": ns1, "volumes_cm3": [round(m2 * h ** 3, 3), round(m3 * h ** 3, 3)],
                           "converge": var1 <= R["seuil_carte_cm"] and p991 <= R["seuil_champ_p99_cm"]},
           "coins": comptes, "diagnostic_cases": diag}
    Path(sortie).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    journal(f"coins — avant : carte {var0:.3f} cm, p99 {p990} ; après coins : carte {var1:.3f} cm, p99 {p991} ; "
            f"écrit {sortie}")


# ------------------------------------------------------------------------------------------------ révision 6 : preuve
TOL_FEUILLE = 0.05        # L · r ≤ 0,05 cm : feuille (§ 3.8)
BUDGET_CELLULES = 3_000_000
BUDGET_S = 40 * 60


def lipschitz_champ(ch: Champ) -> float:
    """K du champ tel qu'il est lu (trilinéaire) : √(Kx² + Ky² + Kz²), Ki = plus grand écart entre nœuds voisins selon
    l'axe i, / h, bord de la boîte compris (au-delà, la valeur par défaut)."""
    v = np.pad(ch.v.astype(np.float64), 1, constant_values=float(ch.defaut))
    k = [float(np.abs(np.diff(v, axis=i)).max()) / ch.h for i in range(3)]
    return math.sqrt(sum(x * x for x in k))


def niveau_de(plan, essais, c, k, z):
    """Le niveau lu pour la paire c, côté z, dans l'instantané k (mêmes règles que l'historique)."""
    if c not in plan["retenues"]:
        return 0
    if k > R["niveau_max"]:
        return k if (c in essais.get(z, ())) else (3 if c in plan["niveau3"] else 2)
    return min(k, 3 if c in plan["niveau3"] else 2)


def noeuds_des_cases(S, s, s_n, c_n, axes, cases):
    """Les nœuds d'une case (§§ 3.8, 3.9) : les 8 voisins trilinéaires de chaque échantillon du rayon, de r_in au bord
    de la case au dernier niveau, qui sont dans l'enveloppe à ce niveau (s_n ≥ seuil). ({case: [indices]}, tous)."""
    h, seuil = R["h_cm"], ce.seuil_fixe()
    index = {tuple(int(v) for v in n): i for i, n in enumerate(S.idx)}
    P0, P1 = np.asarray(axes[s][0], float), np.asarray(axes[s][1], float)
    u = P1 - P0
    L = float(np.linalg.norm(u))
    u /= L
    av = np.array((0.0, -1.0, 0.0)) if abs(u[1]) < 0.9 else np.array((0.0, 0.0, 1.0))
    e1 = av - u * (av @ u)
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(u, e1)
    noeuds_case = {}
    for t, j in cases:
        i_st = R["stations"].index(t)
        r_in, e_n = c_n["r_in_cm"][i_st][j], c_n["epaisseur_cm"][i_st][j]
        if r_in is None or e_n is None:
            noeuds_case[(t, j)] = []
            continue
        th = 2 * math.pi * j / R["secteurs"]
        d = math.cos(th) * e1 + math.sin(th) * e2
        rs = np.arange(r_in, r_in + max(e_n, 0.0) + 1e-9, R["pas_rayon_cm"])
        ns = set()
        for r in rs:
            f = np.floor((P0 + t * L * u + r * d) / h).astype(int)
            for a_ in (0, 1):
                for b_ in (0, 1):
                    for c_ in (0, 1):
                        i = index.get((f[0] + a_, f[1] + b_, f[2] + c_))
                        if i is not None and s_n[i] >= seuil:
                            ns.add(i)
        noeuds_case[(t, j)] = sorted(ns)
    tous = np.array(sorted({i for v in noeuds_case.values() for i in v}), dtype=np.int64)
    return noeuds_case, tous


def pose_de_table(cle, e, ddls):
    """La pose d'une entrée de la table des dégagements, dans les DDL du modèle (§ 2.1), ou None si elle sort du modèle
    (doigts hors repos, B5 : le site « doigts » est solidaire de la paume, § 2.1)."""
    mod, c, mv, _ = cle.split("/", 3)
    p = e.get("pose") or {}
    q = {}

    def mettre(art, nom, val, cote=c):
        pre = f"{art}.{cote}." if cote in ("L", "R") else f"{art}."
        for i in (pre + "flexion", pre + "abduction", pre + "rotation", pre + "pronation", pre + "inclinaison"):
            if i in ddls and ddls[i]["plus"] == nom:
                q[i] = float(val)
                return
            if i in ddls and ddls[i]["moins"] == nom:
                q[i] = -float(val)
                return
        raise SystemExit(f"{cle} : mouvement {nom} introuvable dans les DDL de {art}")
    if mod in ("A1_lombaire", "A4_cou") and isinstance(p.get("mouvements"), dict):
        # A1, A4 : {"mouvements": {nom: valeur totale}, "bras": "pendants (repos)" ou {"B2.L": "abduction 13.0°"}}
        for nom, val in p["mouvements"].items():
            mettre(mod[:2], nom, val, cote=None)
        bras = p.get("bras")
        if isinstance(bras, dict):
            for art_c, txt in bras.items():
                art, cote = art_c.split(".")
                nom, val = txt.split()
                mettre(art, nom, val.rstrip("°"), cote=cote)
        elif bras not in (None, "pendants (repos)"):
            raise SystemExit(f"{cle} : pose des bras non lue : {bras!r}")
        return q
    pb = p.get("pose_a_la_butee")
    if not isinstance(pb, dict) or mod not in ("B2_epaule", "B3_coude", "B4_poignet"):
        return None
    ep = pb.get("epaule", [])
    for nom, val in ([ep] if ep and isinstance(ep[0], str) else ep):
        mettre("B2", nom, val)
    if "coude" in pb:
        q[f"B3.{c}.flexion"] = float(pb["coude"])
    # B3 / B4 : valeurs déjà signées dans la convention des DDL (extension = flexion négative, etc.)
    for k, i in (("prono", f"B4.{c}.pronation"), ("flexion", f"B4.{c}.flexion"), ("inclinaison", f"B4.{c}.inclinaison")):
        if k in pb:
            q[i] = float(pb[k])
    inconnues = set(pb) - {"epaule", "coude", "prono", "flexion", "inclinaison"}
    if inconnues:
        raise SystemExit(f"{cle} : clés de pose non lues : {sorted(inconnues)}")
    return q


def classer_recoupement(ctx, entrees):
    """Contrôle 8, les 9 contradictions classées une par une (§ 7.5, règle de Pepper) : pose dans le modèle, butées,
    pénétration au test d'admissibilité (§ 2.2), paire de compression ou non (révision 3), pose dans le domaine balayé
    ou non ; et pour une pose admissible non couverte, la marge OBSERVÉE de chaque nœud du segment à cette pose."""
    h = R["h_cm"]
    cin, specs, ddls = ctx["cin"], ctx["specs"], ctx["ddls"]
    table = json.loads((RACINE / "fr3d/articulations/degagements.json").read_text(encoding="utf-8"))
    sortie, observe = [], {}
    for cle, seg in entrees:
        mod, c, mv, paire = cle.split("/", 3)
        e = table["table"][mod][c][mv][paire]
        autres = sorted({ce.os_vers_site(t["os"]) for t in e["temoins"]} - {None, seg})
        if not autres:
            sortie.append({"entree": cle, "segment": seg, "cas": 3, "decision": "l'autre témoin n'est sur aucun site du "
                           "modèle : pas de paire à poser"})
            continue
        w = autres[0]
        cle_paire = " / ".join(sorted((seg, w)))
        q = pose_de_table(cle, e, ddls)
        r = {"entree": cle, "segment": seg, "voisin": w, "paire": cle_paire, "degagement_cm": e["cm"],
             "pose_table": e.get("pose"), "pose_modele": q}
        if q is None:
            r.update({"cas": 3, "decision": "hors du modèle de poses de cette passe : doigts hors repos (B5, « bec ») — "
                      "le site doigts est solidaire de la paume au repos (§ 2.1) ; relève de main.L, reporté ; sorti du "
                      "contrôle 8, dette à rejouer avec main.L"})
            sortie.append(r)
            continue
        butees = [{"ddl": i, "valeur": v, "lo": ddls[i]["lo"], "hi": ddls[i]["hi"],
                   "en_butee": abs(v - ddls[i]["hi"]) < 1e-6 or abs(v - ddls[i]["lo"]) < 1e-6,
                   "depassee": v > ddls[i]["hi"] + 1e-6 or v < ddls[i]["lo"] - 1e-6} for i, v in sorted(q.items())]
        chemin, ids_chemin = cin.chemin(seg, w)
        hors_chemin = sorted(set(q) - set(ids_chemin))
        # pénétration (§ 2.2) : chaque paire de sites du chemin, sauf les exclusions du repos
        W = poses_monde(cin, q, chemin)
        pire, pire_paire = math.inf, None
        for i, x in enumerate(chemin):
            for y in chemin[i + 1:]:
                if (x, y) in ctx["exclusions"] or (y, x) in ctx["exclusions"]:
                    continue
                for u, v in ((x, y), (y, x)):
                    T = inv(W[v]) @ W[u]
                    m = float(ctx["sites"][v].champ[h].lire(appliquer(T, ctx["pts_adm"][u])).min())
                    if m < pire:
                        pire, pire_paire = m, f"{u} dans {v}"
        admissible = not any(b["depassee"] for b in butees) and pire >= -R["tau_cm"]
        compression = cle_paire in specs
        couverte = compression and set(q) - set(hors_chemin) <= set(specs[cle_paire]["ddl"])
        r.update({"butees": butees, "ddl_hors_du_chemin": hors_chemin, "chemin": chemin,
                  "penetration_min_cm": round(pire, 4), "penetration_paire": pire_paire,
                  "admissible": bool(admissible), "paire_de_compression": bool(compression),
                  "zone": specs[cle_paire]["zone"] if compression else None, "dans_le_domaine_balaye": bool(couverte)})
        if not admissible:
            r.update({"cas": 1, "decision": "pose inadmissible : " + ("butée dépassée" if any(b["depassee"] for b in butees)
                      else f"pénétration {pire:.3f} cm > τ ({pire_paire}, § 2.2)") + " — le contrôle 8 ne la tire pas"})
        elif couverte:
            # cas 0 : la pose est dans le domaine balayé ; elle ne doit rien retirer (vérifié dans l'assemblage)
            S = segment(ctx, seg)
            mn, _ = balayer(S, ctx["sites"][w].champ[h], cin, seg, w, [q])
            OBSERVE_CAS0[(seg, cle)] = mn
            r.update({"cas": 0, "decision": "admissible et couverte par le balayage (paire de compression, pose dans "
                      "la boîte de ses DDL) : ne doit rien retirer"})
        else:
            S = segment(ctx, seg)
            mn, _ = balayer(S, ctx["sites"][w].champ[h], cin, seg, w, [q])
            observe[seg] = np.minimum(observe.get(seg, np.full(len(S.X), np.inf, np.float32)), mn)
            OBSERVE_PAR_ENTREE[(seg, cle)] = (cle_paire, mn)
            r.update({"cas": 2, "decision": "admissible, non couverte par le balayage (paire hors zones de compression, "
                      "révision 3) : l'enveloppe paie — règle prudente, la marge observée à cette pose entre dans la "
                      "valeur prudente des nœuds (§ 3.9)",
                      "noeuds_sous_le_seuil": int((S.candidat & (mn < ce.seuil_fixe())).sum())})
        sortie.append(r)
        journal(f"recoupement — {cle} : cas {r['cas']}, admissible {r.get('admissible')}, pénétration "
                f"{r.get('penetration_min_cm')} ({r.get('penetration_paire')}), compression {r.get('paire_de_compression')}, "
                f"balayée {r.get('dans_le_domaine_balaye')}, nœuds sous le seuil {r.get('noeuds_sous_le_seuil')}")
    return sortie, observe


OBSERVE_PAR_ENTREE = {}   # (segment, entrée de la table) -> (paire, marge observée par nœud) : traçabilité § 7.6
OBSERVE_CAS0 = {}         # (segment, entrée) -> marge observée, pour vérifier qu'un cas 0 ne retire rien (§ 7.7)


def unites_de_la_table(table, calc):
    """Les unités du § 7.7 : (entrée de la table, segment calculé qui porte un de ses témoins), comme le recoupement."""
    out = set()
    for mod, par_cote in sorted(table["table"].items()):
        for c, par_mv in sorted(par_cote.items()):
            for mv, par_paire in sorted(par_mv.items()):
                for paire, e in sorted(par_paire.items()):
                    tem = e.get("temoins")
                    if not isinstance(tem, list) or e.get("cm") is None:
                        continue
                    for t in tem:
                        seg = ce.os_vers_site(t["os"])
                        if seg in calc:
                            out.add((f"{mod}/{c}/{mv}/{paire}", seg))
    return sorted(out)

ENTREES_CONTROLE_8 = (   # les 9 contradictions du contrôle 8 sur l'artefact 7617a21 (§ 7.5)
    ("A1_lombaire/centre/inclinaison_gauche/FR2_sq_main_index_ipd_bec_flexion.L / D13_thigh.L", "cuisse.L"),
    ("B2_epaule/L/abduction+rotation_externe/D13_forearm.L / D13_head", "tete"),
    ("B2_epaule/L/flexion+rotation_interne/D13_forearm.L / D13_head", "tete"),
    ("B2_epaule/R/abduction+rotation_externe/D13_forearm.R / D13_head", "tete"),
    ("B2_epaule/R/flexion+rotation_interne/D13_forearm.R / D13_head", "tete"),
    ("B3_coude/L/flexion/D13_forearm.L / D13_chest", "thorax"),
    ("B3_coude/L/flexion+pronation/D13_forearm.L / D13_chest", "thorax"),
    ("B3_coude/R/flexion/D13_forearm.R / D13_chest", "thorax"),
    ("B3_coude/R/flexion+pronation/D13_forearm.R / D13_chest", "thorax"),
)


def statut_de_poche(s, e_n, cause_n, t, j, preuve):
    """Les deux statuts distincts d'une poche (§ 7.4, demande de Pepper, lecture stricte) :
    - « contact mesuré » : la case est à 0,00 cm dans la grille du dernier niveau ; sa pose témoin est admissible et
      entame jusqu'à l'ossature : le contact est OBSERVÉ, pas déduit ;
    - « non prouvée, retirée par prudence » : tout le reste, avec la raison tirée de la preuve (quelle qu'en soit la
      version) : paire jamais évaluée, recherche interrompue (feuilles abaissées par une recherche non finie, qui ne
      borne rien), valeur d'initialisation (rien d'abaissé, recherche interrompue), ou aucune preuve calculée."""
    if e_n is not None and e_n <= 1e-9:
        return {"statut_poche": ce.POCHE_CONTACT, "raison": "épaisseur 0,00 cm dans la grille du dernier niveau : "
                                                             "pose témoin admissible, contact observé"}
    if not isinstance(preuve, dict):
        return {"statut_poche": ce.POCHE_PRUDENCE, "raison": "aucune preuve calculée"}
    case = next((c for c in preuve.get("cases", []) if round(c["t"], 1) == round(t, 1) and c["secteur"] == j), None)
    paire = " / ".join(sorted((s, cause_n))) if cause_n else None
    d = (preuve.get("paires") or {}).get(paire)
    if case is None:
        raison = "case absente de la preuve"
    elif d is None or d.get("non_evaluee") or d.get("cellules_evaluees", 0) == 0:
        raison = f"paire {paire} jamais évaluée (budget épuisé sur une paire précédente)"
    elif not d.get("finie", False):
        b = case.get("s_bas_min_cm", case.get("borne_basse_min_cm"))
        raison = (f"recherche interrompue sur {paire} : {b} cm est le minimum des feuilles examinées, il ne borne rien"
                  if b is not None and b < ce.seuil_fixe() - 1e-9 else
                  f"valeur d'initialisation : la recherche sur {paire}, interrompue, n'a rien abaissé ; rien n'est prouvé")
    else:
        raison = "nœud(s) sans borne réelle"
    return {"statut_poche": ce.POCHE_PRUDENCE, "raison": raison}


def prudence(ctx, S, s, axes, sil, niveaux, preuve):
    """Règle prudente (§ 3.9, Pepper, sans marge ajoutée) sur l'état COURANT de S (dernier niveau) : chaque case qui
    perd plus de 0,25 cm entre les deux derniers niveaux est une poche ; ses nœuds prennent la valeur prudente
    min(observé, borne basse réelle), et « non prouvé » sans borne calculée ; un nœud non prouvé ou sous le seuil SORT
    de l'enveloppe. Renvoie (champ s modifié, dossier de la prudence)."""
    seuil = ce.seuil_fixe()
    sv, _ = S.marge()
    c_n = carte(S, s, *axes[s], seuil, sil, sorted(S.par_paire))
    cases = ce.cases_qui_bougent(niveaux)
    noeuds_case, tous = noeuds_des_cases(S, s, sv, c_n, axes, cases)
    detail = {}
    if isinstance(preuve, dict) and preuve.get("version") == 2 and preuve.get("niveau") == niveaux[-1]["k"]:
        for c in preuve.get("cases", []):
            for n in c.get("noeuds_detail", []):
                detail[tuple(n["noeud"])] = n
    s_mod = sv.copy()
    poches = []
    for (t, j), ns in sorted(noeuds_case.items()):
        noeuds = []
        for i in ns:
            n = detail.get(tuple(int(v) for v in S.idx[i]), {})
            b, o = n.get("borne_basse_cm"), n.get("observe_cm")
            val = None if b is None else (b if o is None else min(b, o))      # min(observé, borne basse réelle)
            sort = val is None or val < seuil
            if sort:
                s_mod[i] = R["champ_suivi_bas_cm"] if val is None else min(s_mod[i], val)
            noeuds.append({"noeud": [int(v) for v in S.idx[i]], "s_n_cm": round(float(sv[i]), 4),
                           "observe_cm": o, "borne_basse_cm": b, "valeur_prudente_cm": val,
                           "statut": "non prouvé" if val is None else ("sous le seuil" if val < seuil else "prouvé"),
                           "sort": bool(sort)})
        i_st = R["stations"].index(t)
        e_n = c_n["epaisseur_cm"][i_st][j]
        cause_n = c_n["cause"][i_st][j]
        poches.append({"t": t, "secteur": j, "direction": c_n["noms_secteurs"][j],
                       "e_prec_cm": niveaux[-2]["carte"][i_st][j], "e_n_cm": e_n, "cause_n": cause_n,
                       **statut_de_poche(s, e_n, cause_n, t, j, preuve), "noeuds": noeuds})
    par = S.par_paire
    S.par_paire = {"prudence": (s_mod.astype(np.float32), np.zeros(len(s_mod), np.int32))}
    S._ch_s = None
    c_p = carte(S, s, *axes[s], seuil, sil, ["prudence"])
    S.par_paire = par
    S._ch_s = None
    for p in poches:
        p["e_prudente_cm"] = c_p["epaisseur_cm"][R["stations"].index(p["t"])][p["secteur"]]
    return s_mod, c_p, {"regle": "§ 3.9 : valeur prudente = min(observé, borne basse réelle) ; non prouvé ou sous le seuil : "
                            "le nœud sort de l'enveloppe", "niveau": niveaux[-1]["k"], "poches": poches,
                   "preuve_utilisee": bool(detail)}


def certifier(ctx, plan, res, s, k_n, essais, axes, sil, sites, sortie):
    """Révision 6 (§ 3.8) : preuve, par branch-and-bound sur la borne de Lipschitz, que la carte de s au niveau k_n est
    la vraie sur les cases qui bougent entre k_n − 1 (ou le niveau précédent retenu) et k_n."""
    t_debut = time.time()
    h = R["h_cm"]
    seuil = ce.seuil_fixe()
    cin, specs, ddls = ctx["cin"], ctx["specs"], ctx["ddls"]
    S = segment(ctx, s)
    paires = sorted(c for c, sp in specs.items() if s in (sp["a"], sp["b"]))
    voisin = {c: (specs[c]["b"] if specs[c]["a"] == s else specs[c]["a"]) for c in paires}
    k_prec = plan["historique"][s][-2]["k"] if k_n <= R["niveau_max"] else plan["historique"][s][-1]["k"]

    def etat(k):
        S.par_paire = {voisin[c]: res[c].minima(s, niveau_de(plan, essais, c, k, s)) for c in paires}
        S._ch_s = None
        sv, _ = S.marge()
        return sv, carte(S, s, *axes[s], seuil, sil, sorted(S.par_paire))
    s_prec, c_prec = etat(k_prec)
    s_n, c_n = etat(k_n)
    par_paire_n = dict(S.par_paire)
    cases = [(t, j) for t, j in ce.cases_qui_bougent([{"carte": c_prec["epaisseur_cm"]}, {"carte": c_n["epaisseur_cm"]}])]
    journal(f"preuve {s} : niveaux {k_prec} -> {k_n}, {len(cases)} case(s) qui bougent : {cases}")

    # --- les nœuds à prouver : voisins trilinéaires des échantillons du rayon, dans l'enveloppe au niveau k_n
    noeuds_case, tous = noeuds_des_cases(S, s, s_n, c_n, axes, cases)
    journal(f"preuve {s} : {len(tous)} nœuds à prouver ({ {k: len(v) for k, v in noeuds_case.items()} })")
    X, dA = S.X[tous], S.dA[tous].astype(np.float64)
    # Correction (Tony, 2026-12-08) : une borne n'existe que si elle a été CALCULÉE. Par défaut, un nœud est « non
    # prouvé » (NaN), jamais « au seuil » : la valeur par défaut ne doit pas ressembler à une garantie.
    borne_paire = {}        # paire -> plus basse borne des feuilles indécises (inf : aucune), valable si la paire a fini
    paires_finies = set()
    contre = np.zeros(len(tous), np.int64)
    observe = np.full(len(tous), np.nan)     # plus basse marge admissible OBSERVÉE (contre-exemples), NaN : aucune
    exemples = []
    stats = {}
    budget_depasse = False

    for c in paires:
        ids = specs[c]["ddl"]
        w = voisin[c]
        if not ids or not len(tous):
            paires_finies.add(c)        # pas de DDL : la seule pose est le repos, déjà dans la grille
            continue
        bp = np.full(len(tous), np.inf)
        borne_paire[c] = bp
        t0 = time.time()
        chW = ctx["sites"][w].champ[h]
        K = lipschitz_champ(chW)
        G = np.array(ce.leviers(cin, s, w, ids, X.tolist()))
        Lx = K * np.linalg.norm(G, axis=1)
        # test d'admissibilité de la paire elle-même (§ 2.2) : élagage des cellules certifiées non admissibles
        chemin = cin.chemin(s, w)[0]
        adm = test_admissibilite(cin, ctx["sites"], chemin, ctx["exclusions"], ctx["pts_adm"], s, w)
        if (s, w) in ctx["exclusions"] or (w, s) in ctx["exclusions"]:
            uv = None
        else:
            uu, vv = (s, w) if len(ctx["pts_adm"][s]) <= len(ctx["pts_adm"][w]) else (w, s)
            pts_u = ctx["pts_adm"][uu]
            Kv = lipschitz_champ(ctx["sites"][vv].champ[h])
            Lg = Kv * float(np.linalg.norm(np.array(ce.leviers(cin, uu, vv, ids, pts_u.tolist())), axis=1).max())
            uv = (uu, vv, pts_u, ctx["sites"][vv].champ[h], Lg)
        lo = np.array([ddls[i]["lo"] for i in ids], float)
        hi = np.array([ddls[i]["hi"] for i in ids], float)
        n0 = [max(1, ce.intervalles(ddls[i], 0)) for i in ids]
        pile = []
        for m in itertools.product(*[range(n) for n in n0]):
            a0 = lo + (hi - lo) * np.array(m) / np.array(n0)
            b0 = lo + (hi - lo) * (np.array(m) + 1) / np.array(n0)
            pile.append((a0, b0, np.arange(len(tous))))
        st = {"K_champ": round(K, 4), "L_max_cm_par_rad": round(float(Lx.max()), 2), "cellules_evaluees": 0,
              "noeuds_elagues_f": 0, "cellules_non_admissibles": 0, "feuilles": 0, "feuilles_indecises": 0,
              "contre_exemples": 0, "L_g_cm_par_rad": round(uv[4], 2) if uv else None}
        while pile:
            a0, b0, act = pile.pop()
            st["cellules_evaluees"] += 1
            if st["cellules_evaluees"] > BUDGET_CELLULES or time.time() - t_debut > BUDGET_S:
                budget_depasse = True
                break
            cq = (a0 + b0) / 2
            q = {i: float(v) for i, v in zip(ids, cq)}
            r = float(np.linalg.norm(np.radians((b0 - a0) / 2)))
            cache = {}
            T = inv(npm(cin.monde(w, q, cache))) @ npm(cin.monde(s, q, cache))
            f = chW.lire(appliquer(T, X[act])).astype(np.float64) - dA[act]
            lb = f - Lx[act] * r
            reste = lb < seuil
            st["noeuds_elagues_f"] += int((~reste).sum())
            if not reste.any():
                continue
            act, f, lb = act[reste], f[reste], lb[reste]
            if uv is not None:
                uu, vv, pts_u, chV, Lg = uv
                Tuv = inv(npm(cin.monde(vv, q, cache))) @ npm(cin.monde(uu, q, cache))
                g = float(chV.lire(appliquer(Tuv, pts_u)).min())
                if g + Lg * r < -R["tau_cm"]:
                    st["cellules_non_admissibles"] += 1
                    continue
            feuille = Lx[act] * r <= TOL_FEUILLE
            if feuille.any():
                st["feuilles"] += 1
                ok_adm = adm(q)
                for i_loc in np.nonzero(feuille)[0]:
                    n = act[i_loc]
                    if ok_adm and f[i_loc] < seuil:
                        contre[n] += 1
                        st["contre_exemples"] += 1
                        observe[n] = f[i_loc] if np.isnan(observe[n]) else min(observe[n], f[i_loc])
                        if len(exemples) < 20:
                            exemples.append({"paire": c, "noeud": int(tous[n]), "pose": {k: round(v, 4) for k, v in q.items()},
                                             "marge_cm": round(float(f[i_loc]), 4)})
                    else:
                        st["feuilles_indecises"] += 1
                        bp[n] = min(bp[n], lb[i_loc])
                act = act[~feuille]
                if not len(act):
                    continue
            mi = (a0 + b0) / 2
            for m in itertools.product((0, 1), repeat=len(ids)):
                m = np.array(m)
                pile.append((np.where(m, mi, a0), np.where(m, b0, mi), act))
        st["duree_s"] = round(time.time() - t0, 1)
        st["finie"] = not budget_depasse      # pile vidée : seulement alors les feuilles indécises bornent quelque chose
        if st["finie"]:
            paires_finies.add(c)
        stats[c] = st
        journal(f"preuve {s} — {c} : {st}")
        if budget_depasse:
            break
    stats.update({c: {"finie": False, "cellules_evaluees": 0, "non_evaluee": True} for c in paires
                  if c not in stats and c not in paires_finies})

    # --- borne basse par nœud : seulement si TOUTES les paires ont fini (sinon : non prouvé, NaN)
    toutes_finies = set(paires) <= paires_finies
    s_bas = np.full(len(tous), np.nan)
    if toutes_finies:
        s_bas = np.full(len(tous), seuil)       # prouvé ≥ seuil … sauf là où une feuille indécise borne plus bas
        for bp in borne_paire.values():
            s_bas = np.minimum(s_bas, bp)
    prudent = np.where(np.isnan(s_bas), np.nan, np.fmin(s_bas, observe))   # règle prudente (§ 3.9)

    # --- verdict par case : e_n contre e_bas (champ où un nœud non prouvé ou sous le seuil sort de l'enveloppe)
    s_mod = s_n.copy()
    s_mod[tous] = np.where(np.isnan(prudent), R["champ_suivi_bas_cm"], np.minimum(s_mod[tous], prudent))
    S.par_paire = {"preuve": (s_mod.astype(np.float32), np.zeros(len(s_mod), np.int32))}
    S._ch_s = None
    c_bas = carte(S, s, *axes[s], seuil, sil, ["preuve"])
    S.par_paire = par_paire_n
    S._ch_s = None
    sortie_cases = []
    for t, j in cases:
        i_st = R["stations"].index(t)
        pos = [n for n, i in enumerate(tous) if i in set(noeuds_case[(t, j)])]
        e_n, e_b = c_n["epaisseur_cm"][i_st][j], c_bas["epaisseur_cm"][i_st][j]
        nce = int(contre[pos].sum()) if pos else 0
        nnp = int(np.isnan(s_bas[pos]).sum()) if pos else 0
        ok = nce == 0 and nnp == 0 and e_n is not None and e_b is not None and \
            e_n - e_b <= R["seuil_carte_cm"] + 1e-9
        verdict = ("non prouvée : budget dépassé ou paire non évaluée" if nnp else
                   "certification échouée : contre-exemple (pose admissible plus profonde)" if nce else
                   ("carte certifiée — contact réel (épaisseur nulle)" if ok and (e_n or 0) == 0 else
                    "carte certifiée" if ok else "certification échouée : intervalle trop large"))
        prouvees = [float(v) for v in s_bas[pos] if not np.isnan(v)]
        obs = [float(v) for v in observe[pos] if not np.isnan(v)]
        sortie_cases.append({"t": t, "secteur": j, "direction": c_n["noms_secteurs"][j],
                             "e_prec_cm": c_prec["epaisseur_cm"][i_st][j], "e_n_cm": e_n, "e_bas_cm": e_b,
                             "cause_n": c_n["cause"][i_st][j], "noeuds": len(pos), "contre_exemples": nce,
                             "noeuds_non_prouves": nnp,
                             "borne_basse_min_cm": round(min(prouvees), 4) if prouvees else None,
                             "observe_min_cm": round(min(obs), 4) if obs else None,
                             "certifiee": bool(ok), "verdict": verdict,
                             "noeuds_detail": [{"noeud": [int(v) for v in S.idx[tous[n]]], "s_n_cm": round(float(s_n[tous[n]]), 4),
                                                "borne_basse_cm": None if np.isnan(s_bas[n]) else round(float(s_bas[n]), 4),
                                                "observe_cm": None if np.isnan(observe[n]) else round(float(observe[n]), 4)}
                                               for n in pos]})
        journal(f"preuve {s} — case t={t} secteur {j} : {sortie_cases[-1]}")
    out = {"segment": s, "niveau": k_n, "niveau_precedent": k_prec, "methode": "révision 6 (§ 3.8) : branch-and-bound, "
           "borne de Lipschitz K_champ · ‖G‖, feuille L·r ≤ 0,05 cm, élagage des cellules non admissibles",
           "seuil_cm": seuil, "tolerance_feuille_cm": TOL_FEUILLE, "budget": {"cellules": BUDGET_CELLULES,
                                                                            "secondes": BUDGET_S},
           "version": 2, "toutes_paires_finies": toutes_finies,
           "budget_depasse": budget_depasse, "duree_s": round(time.time() - t_debut, 1), "paires": stats,
           "cases": sortie_cases, "exemples_de_contre_exemples": exemples, "noeuds_prouves": int(len(tous))}
    Path(sortie).parent.mkdir(parents=True, exist_ok=True)
    Path(sortie).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    journal(f"preuve {s} écrite : {sortie} ; {sum(c['certifiee'] for c in sortie_cases)}/{len(sortie_cases)} cases "
            f"certifiées ; {out['duree_s']} s")


def mode_final(a):
    """Assemble les résultats selon la règle ; --decision : n'écrit que le plan (paires de niveau 3), sinon l'artefact."""
    ctx = charger_cache(a.cache)
    calc = ce.segments_calcules()
    specs, cin, ddls, ref = ctx["specs"], ctx["cin"], ctx["ddls"], ctx["ref"]
    h = R["h_cm"]
    tailles = {s: len(segment(ctx, s).X) for s in calc}
    res = {c: Resultats(a.resultats, c, tailles, specs[c]["ddl"]) for c in sorted(specs)}
    manquent = [c for c in specs if res[c].kmax() < R["niveau_production"]]
    if manquent:
        raise SystemExit(f"résultats manquants (niveaux 0 à 2) : {manquent[:5]}")
    plan = plan_niveaux(ctx, res, calc)
    journal(f"criblage : {len(plan['retenues'])} / {len(specs)} retenues ; à raffiner {sorted(plan['a_raffiner'])} ; "
            f"niveau 3 : {len(plan['niveau3'])} paires")
    for s in calc:
        ok, dv, dt = ce.converge(plan["historique"][s])
        journal(f"  {s} : " + " ; ".join(f"k{x['k']} {x['noeuds']}" for x in plan["historique"][s]) +
                f" ; dernier pas {dv:.4%} / {dt:.3f} cm")
    if a.decision:
        Path(a.plan).write_text(json.dumps({"niveau3": plan["niveau3"], "retenues": sorted(plan["retenues"])},
                                           ensure_ascii=False), encoding="utf-8")
        journal(f"plan écrit : {a.plan}")
        return
    manquent = [c for c in plan["niveau3"] if res[c].kmax() < 3]
    if manquent:
        raise SystemExit(f"résultats de niveau 3 manquants : {manquent[:5]}")
    hist, hist_plan, champs = plan["historique"], plan["hist_plan"], plan["champs"]
    sites, sil = ctx["sites"], ctx["sil"]
    axes = axes_segments()

    def charger(k_de):
        for s in calc:
            segment(ctx, s).par_paire = {}
        for cle, f in k_de.items():
            sp = specs[cle]
            for z, w in ((sp["a"], sp["b"]), (sp["b"], sp["a"])):
                if z in calc:
                    segment(ctx, z).par_paire[w] = res[cle].minima(z, f(z))

    # niveau 3 : instantané des segments touchés par une paire de niveau 3 (les deux bouts)
    k_de = {c: (lambda z, c=c: (3 if c in plan["niveau3"] else 2) if c in plan["retenues"] else 0) for c in specs}
    charger(k_de)
    for s in sorted(plan["segments_niveau3"]):
        e0, e, champs[s] = instantanes_segment(ctx, s, 3, axes, sil, sites, champs[s])
        hist_plan[s].append(e0)
        hist[s].append(e)
        ok, dv, dt = ce.converge(hist[s])
        journal(f"  {s} niveau 3 : {e['noeuds']} nœuds au seuil fixe ; variation {dv:.4%} / carte {dt:.3f} cm / "
                f"champ p99 {e.get('champ_p99_cm')} cm")

    if a.comparer:
        comparer(ctx, plan, axes, sil, sites, a.comparer)
        return
    dossier_preuves = Path(a.cache) / "preuves"
    if a.certifier and a.certifier not in R["borne_superieure"]:
        certifier(ctx, plan, res, a.certifier, hist[a.certifier][-1]["k"], {}, axes, sil, sites,
                  str(dossier_preuves / f"{a.certifier}.json"))
        return
    if a.coins:
        coins_amplitude(ctx, plan, res, axes, sil, sites, a.coins)
        return

    # --- essai de la règle d'arrêt (révision 5, § 3.7) : le niveau de l'essai pour les paires retenues des segments
    # nommés (« borne_superieure »), de leur côté seulement ; l'autre bout garde son niveau
    # FR3DV2-32 : l'essai passe par CHAQUE niveau entre le dernier niveau du plan et le niveau nommé (borne 5 : niveaux 4
    # puis 5), pour que le p99 du dernier pas soit bien |s_k − s_{k−1}| et que les minima du niveau k contiennent toutes
    # les poses des niveaux emboîtés (un niveau ne porte que ses poses nouvelles)
    essais = {}
    for s, k_essai in sorted(R["borne_superieure"].items()):
        paires = sorted(c for c in plan["retenues"] if s in (specs[c]["a"], specs[c]["b"]))
        # chaque TRANCHE de chaque niveau 0..k_essai, comptée comme le lanceur la crée (un niveau dont une seule tranche
        # existe figure déjà dans res[c].niveaux : ce n'était pas une preuve de complétude)
        attendues = el.taches_niveau(cin, ref, specs, {c: range(k_essai + 1) for c in paires})
        manquent = el.tranches_manquantes(a.resultats, attendues)
        if manquent:
            raise SystemExit(f"{s} : essai de la règle d'arrêt, {len(manquent)} tranche(s) manquante(s) des niveaux 0 "
                             f"à {k_essai} : {manquent[:5]}")
        essais[s] = {"k": k_essai, "paires": paires}
        k_base = k_de
        for kk in range(hist[s][-1]["k"] + 1, k_essai + 1):
            k_de = {c: (lambda z, c=c, s=s, kk=kk, f=k_base[c]: kk if (z == s and c in paires) else f(z))
                    for c in specs}
            charger(k_de)
            e0, e, champs[s] = instantanes_segment(ctx, s, kk, axes, sil, sites, champs[s])
            hist_plan[s].append(e0)
            hist[s].append(e)
            ok, dv, dt = ce.converge(hist[s])
            journal(f"  {s} niveau {kk} (essai, borne {k_essai}) : {e['noeuds']} nœuds ; variation {dv:.4%} / carte "
                    f"{dt:.3f} cm / champ p99 {e.get('champ_p99_cm')} cm")
        if a.certifier == s:
            certifier(ctx, plan, res, s, k_essai, {s: set(paires)}, axes, sil, sites, str(dossier_preuves / f"{s}.json"))
            return

    # --- raffinement spatial (§ 3.6) : ne nourrit plus aucune marge et n'est pas refait dans cette passe (révision 5,
    # § 3.7 point 4) ; il est seulement déclaré
    affinage = {"segment": R["segment_affinage"], "statut": "non refait (révision 5, § 3.7 point 4)",
                "taches_presentes": len(list(Path(a.resultats).glob("*__affinage__t*.json")))}

    # --- contrôle 8 : les poses de la table qui le contredisaient, classées (§ 7.5) ; une pose admissible non couverte
    # par le balayage fait payer l'enveloppe (règle prudente : marge observée à cette pose)
    # § 7.7 : TOUTES les unités (entrée, segment) de la table, pas seulement les 9 du contrôle 8 (sans asymétrie)
    table_deg = json.loads((RACINE / "fr3d/articulations/degagements.json").read_text(encoding="utf-8"))
    unites = unites_de_la_table(table_deg, set(calc))
    classement, observe_table = classer_recoupement(ctx, unites)
    neuf = set(ENTREES_CONTROLE_8)
    for r in classement:
        r["controle_8_initial"] = (r["entree"], r["segment"]) in neuf
    contradictions_cas0 = []

    # --- marges, gabarits, cartes
    sortie_segs = {}
    masques = {}     # gabarit publié de chaque segment (après la règle prudente s'il y a lieu)
    champs_publies = {}   # champ s publié, quand il diffère de celui des paires (prudence, poses de la table)
    for s in calc:
        S = segment(ctx, s)
        ok, dv, dt = ce.converge(hist[s])
        f_preuve = dossier_preuves / f"{s}.json"
        preuve = json.loads(f_preuve.read_text(encoding="utf-8")) if f_preuve.is_file() else None
        st = ce.statut(s, hist[s], preuve)
        if preuve is not None and st != "convergé sur preuve":
            journal(f"{s} : preuve présente mais non valide : {ce.preuve_valide(hist[s], preuve)[1]}")
        m = ce.marge()
        seuil = ce.seuil_fixe()
        if seuil + 0.5 > PLAFOND:
            raise SystemExit(f"{s} : seuil 2 m = {seuil} trop près du plafond {PLAFOND} des marges suivies")
        g = S.gabarit(seuil)
        c = carte(S, s, *axes[s], seuil, sil, sorted(S.par_paire))
        dossier_prudence = None
        if st is None and ce.prudence_admise(hist[s]):
            # règle prudente (§ 3.9) : les poches sortent de l'enveloppe ; la carte publiée est celle du champ prudent,
            # la cause d'une case changée par la prudence est la zone de compression
            s_mod, c_p, dossier_prudence = prudence(ctx, S, s, axes, sil, hist[s], preuve)
            g = S.candidat & (s_mod >= seuil)
            c = dict(c)
            c["cause"] = [[ca if ep == epp else "zone de compression (règle prudente)" for ca, ep, epp in zip(lc, le, lp)]
                          for lc, le, lp in zip(c["cause"], c["epaisseur_cm"], c_p["epaisseur_cm"])]
            c["epaisseur_cm"] = c_p["epaisseur_cm"]
            st = ce.statut(s, hist[s], preuve, dossier_prudence)
            journal(f"{s} : règle prudente — " + "; ".join(
                f"t={p['t']} s{p['secteur']} {p['e_n_cm']} -> {p['e_prudente_cm']} cm "
                f"({sum(n['sort'] for n in p['noeuds'])}/{len(p['noeuds'])} nœuds sortent)" for p in dossier_prudence["poches"]))
        if st is None:
            raise SystemExit(f"{s} : ne converge pas (carte {dt:.3f} cm, champ p99 {hist[s][-1].get('champ_p99_cm')} cm) "
                             f"et n'a de statut admis ni sur preuve, ni par la règle prudente, ni « reporté »")
        poses_table = None
        if s in observe_table:
            # cas 2 du § 7.5 : valeur prudente = min(champ publié, marge observée aux poses de la table) ; un nœud
            # sous le seuil sort ; la carte est relue sur ce champ
            s_cur = s_mod if dossier_prudence is not None else S.marge()[0]
            s_new = np.minimum(s_cur, observe_table[s])
            g_new = S.candidat & (s_new >= seuil) & g
            retires = g & ~g_new
            par = S.par_paire
            S.par_paire = {"table": (s_new.astype(np.float32), np.zeros(len(s_new), np.int32))}
            S._ch_s = None
            c_t = carte(S, s, *axes[s], seuil, sil, ["table"])
            S.par_paire = par
            S._ch_s = None
            c = dict(c)
            c["cause"] = [[ca if ep == ept else "pose de la table hors balayage (règle prudente)"
                           for ca, ep, ept in zip(lc, le, lt)] for lc, le, lt in zip(c["cause"], c["epaisseur_cm"],
                                                                                    c_t["epaisseur_cm"])]
            c["epaisseur_cm"] = c_t["epaisseur_cm"]
            # § 7.6 : par entrée, les nœuds qu'elle retire (dans le gabarit d'avant, marge observée sous le seuil) ; par
            # nœud, les entrées qui le retirent, sa case (t, secteur) sur l'axe de la carte, le statut de la case
            entrees, par_noeud = [], {}
            for r in classement:
                if r.get("cas") != 2 or r["segment"] != s:
                    continue
                paire_r, mn = OBSERVE_PAR_ENTREE[(s, r["entree"])]
                sel = np.nonzero(g & S.candidat & (mn < seuil))[0]
                coords = [[int(v) for v in S.idx[i]] for i in sel]
                cases = sorted({ce.case_du_noeud(n, h, c["axe"]) for n in coords} - {None})
                entrees.append({"entree": r["entree"], "paire": paire_r, "noeuds": coords,
                                "cases": [list(x) for x in cases], "nombre_de_noeuds": len(coords)})
                for n in coords:
                    par_noeud.setdefault(tuple(n), []).append(r["entree"])
            noeuds = []
            for i in np.nonzero(retires)[0]:
                n = tuple(int(v) for v in S.idx[i])
                cs = ce.case_du_noeud(n, h, c["axe"])
                noeuds.append({"noeud": list(n), "entrees": par_noeud.get(n, []), "case": list(cs) if cs else None,
                               "statut_case": ce.POCHE_TABLE})
            g = g_new
            poses_table = {"regle": "§ 7.5 cas 2, § 7.6 : pose admissible non couverte par le balayage ; la marge "
                                    "observée à cette pose entre dans la valeur prudente (§ 3.9) ; case « "
                                    + ce.POCHE_TABLE + " »",
                           "entrees": entrees, "noeuds_retires": noeuds}
            journal(f"{s} : poses de la table hors balayage — {int(retires.sum())} nœuds retirés")
            champs_publies[s] = s_new
        elif dossier_prudence is not None:
            champs_publies[s] = s_mod
        masques[s] = g
        # § 7.7 : un cas 0 (pose couverte par le balayage) ne doit retirer aucun nœud du gabarit publié
        for (seg0, cle0), mn0 in OBSERVE_CAS0.items():
            if seg0 == s:
                n0 = int((g & S.candidat & (mn0 < seuil)).sum())
                for r in classement:
                    if r["entree"] == cle0 and r["segment"] == s:
                        r["noeuds_retires"] = n0
                if n0:
                    contradictions_cas0.append({"entree": cle0, "segment": s, "noeuds": n0})
        r = resume(c, sites)
        prov = sorted(set(sites[s].d13) | {d for x in (r["corps"], r["tout"]) if x and x["cause"] in sites
                                           for d in sites[x["cause"]].d13})
        sortie_segs[s] = {
            "statut": st, **({"raison": R["reportes"][s]} if st == "reporté" else {}),
            **({"preuve_de_completude": R["preuves_de_completude"][s]} if st == "borne supérieure" else {}),
            **({"preuve_de_completude": preuve} if st == "convergé sur preuve" else {}),
            **({"prudence": dossier_prudence} if dossier_prudence is not None else {}),
            **({"poses_hors_balayage": poses_table} if poses_table is not None else {}),
            "prudence_appliquee": " + ".join(
                ([ce.PRUDENCE_POCHES] if dossier_prudence is not None else []) +
                ([ce.PRUDENCE_TABLE] if poses_table is not None and poses_table["noeuds_retires"] else [])) or "aucune",
            "gabarit": {"plages": ce.rle([tuple(int(v) for v in n) for n in S.idx[g]]), "noeuds": int(g.sum()),
                        "seuil_cm": round(seuil, 4), "repere": "os au repos (repère squelette), nœuds h·(i, j, k)"},
            "volume_cm3": round(float(g.sum()) * h ** 3, 2), "marge_cm": m,
            "convergence": {"niveaux": hist[s], "niveaux_plan_seuil_0_5": hist_plan[s], "converge": ok,
                            "variation_volume": dv, "variation_carte_cm": dt},
            "carte": c, "resume": r, "provisoire": prov,
            "pose_reference": [[round(float(x), 6) for x in l] for l in S.T_ref.tolist()]}
        journal(f"{s} : {st}, m = {m} cm, {int(g.sum())} nœuds, corps {r['corps']}, tout {r['tout']}")

    Path(a.cache, "classement_table.json").write_text(json.dumps(
        {"classement": classement, "contradictions_cas0": contradictions_cas0}, ensure_ascii=False, indent=1,
        default=float), encoding="utf-8")
    if contradictions_cas0:
        raise SystemExit(f"cas 0 qui retirent des nœuds (pose couverte par le balayage qui entaille l'enveloppe "
                         f"publiée) : {contradictions_cas0}")

    # --- paires : comptes, poses témoins
    rec_paires = {}
    for cle, sp in sorted(specs.items()):
        ids = sp["ddl"]
        arts = ce.articulations_du_chemin(cin, ids)
        kp = (3 if cle in plan["niveau3"] else 2) if cle in plan["retenues"] else 0
        kp = max([kp] + [e["k"] for e in essais.values() if cle in e["paires"]])
        niveaux = []
        for k in range(kp + 1):
            cpt = res[cle].compte(k)
            pm = ce.pas_max_deg(ids, ddls, k)
            niveaux.append({"k": k, "echantillons": len(ce.poses_paire(ids, ddls, k, ref["q"], arts)),
                            "distinctes": len(ce.poses_distinctes(ids, ddls, k, ref["q"], arts)), **cpt,
                            "duree_s": round(cpt["duree_s"], 1), "pas_max_deg": None if pm is None else round(pm, 4)})
        r = {"a": sp["a"], "b": sp["b"], "zone": sp["zone"], "ddl": ids, "chemin": cin.chemin(sp["a"], sp["b"])[0],
             "methode": ce.methode(len(ids)) if ids else "repos", "niveaux": niveaux,
             "repos_admissible": res[cle].repos_admissible(), "retenue": cle in plan["retenues"],
             "marge_min_criblage_cm": round(plan["marges"][cle], 4) if math.isfinite(plan["marges"][cle]) else 1e9,
             "niveaux_calcules_non_utilises": [k for k in res[cle].niveaux if k > kp], "temoins": []}
        if r["retenue"]:
            poses = res[cle].poses(kp)
            temoins = []
            for z, w in ((sp["a"], sp["b"]), (sp["b"], sp["a"])):
                if z not in calc:
                    continue
                S = segment(ctx, z)
                mn, arg = S.par_paire[w]
                proches = S.candidat & (mn <= 2 * sortie_segs[z]["marge_cm"] + 1.0) & (arg >= 0)
                if proches.any():
                    cnt = np.bincount(arg[proches])
                    for i in np.argsort(-cnt, kind="stable")[:R["temoins_par_paire"]]:
                        if cnt[i] > 0 and poses[int(i)] not in temoins:
                            temoins.append(poses[int(i)])
            r["temoins"] = [{k: round(v, 6) for k, v in sorted(q.items())} for q in temoins]
        rec_paires[cle] = r

    # --- vérification EXACTE aux poses témoins (arbres BVH de l'ossature posée, pas les champs)
    t0 = time.time()
    scene = site_scene(a)["sites"]
    verif, erreurs = [], list(ctx["meta"]["erreurs"])
    for cle, r in sorted(rec_paires.items()):
        for z, w in ((r["a"], r["b"]), (r["b"], r["a"])):
            if z not in calc or not r["temoins"]:
                continue
            S = segment(ctx, z)
            Xg = S.X[masques[z]]
            for q in r["temoins"]:
                cache = {}
                Wz, Ww = npm(cin.monde(z, q, cache)), npm(cin.monde(w, q, cache))
                P = appliquer(Wz, Xg)
                cow = appliquer(Ww, scene[w].co)
                sel = np.all((P >= cow.min(0) - 2.0) & (P <= cow.max(0) + 2.0), axis=1)
                if not sel.any():
                    continue
                bvh = BVHTree.FromPolygons(cow.tolist(), scene[w].tri, epsilon=0.0)
                dmin = math.inf
                for p in P[sel].tolist():
                    rr = bvh.find_nearest(p, 2.0)
                    if rr[0] is not None:
                        dmin = min(dmin, -rr[3] if point_dedans(bvh, p) else rr[3])
                if math.isfinite(dmin):
                    verif.append({"paire": cle, "enveloppe": z, "voisin": w, "pose": q, "distance_min_cm": round(dmin, 4)})
                    if dmin <= 0:
                        erreurs.append(f"vérification exacte : {z} / ossature de {w} à {q} : {dmin:.4f} cm")
    duree_verif = round(time.time() - t0, 1)
    journal(f"vérification exacte : {len(verif)} mesures, min {min((v['distance_min_cm'] for v in verif), default=None)} cm")

    # --- recoupement avec la table des dégagements, sur le champ PUBLIÉ de chaque segment
    for s, sv in champs_publies.items():
        S = segment(ctx, s)
        S._ch_s = S.dense(np.where(np.isfinite(sv), sv, D).astype(np.float32), D)
    table = json.loads((RACINE / "fr3d/articulations/degagements.json").read_text(encoding="utf-8"))
    rec = []
    for mod, par_cote in sorted(table["table"].items()):
        for c, par_mv in sorted(par_cote.items()):
            for mv, par_paire in sorted(par_mv.items()):
                for paire, e in sorted(par_paire.items()):
                    tem = e.get("temoins")
                    if not isinstance(tem, list) or e.get("cm") is None:
                        continue
                    for t in tem:
                        seg = ce.os_vers_site(t["os"])
                        if seg not in calc:
                            continue
                        rec.append({"cle": f"{mod}/{c}/{mv}/{paire}", "role": t["role"], "segment": seg,
                                    "point_local": t["point_local"], "normale_local": t["normale_local"], "cm": e["cm"],
                                    "moitie_cm": round(e["cm"] / 2, 4), "provisoire": bool(e.get("provisoire")),
                                    "epaisseur_cm": epaisseur_rayon(segment(ctx, seg), sortie_segs[seg]["gabarit"]["seuil_cm"],
                                                                    sil, t["point_local"], t["normale_local"])})
    contra = [r for r in rec if r["epaisseur_cm"] is not None and r["epaisseur_cm"] > r["moitie_cm"] + h / 2]
    journal(f"recoupement : {len(rec)} témoins, {len(contra)} contradiction(s)")

    # --- artefact
    sil_noeuds = {tuple(int(x) for x in n) for n in sil.noeuds()[sil.plat >= 0]}
    meta = ctx["meta"]
    durees_taches = {"niveaux_s": round(sum(res[c].compte(res[c].kmax())["duree_s"] for c in specs), 1)}
    art = {
        "ticket": "FR3DV2-24", "phase": 1, "blender": bpy.app.version_string, "script": "fr3d/blender/enveloppes.py",
        "regle": {k: (list(v) if isinstance(v, tuple) else v) for k, v in R.items()}, "h_cm": h,
        "silhouette": {"bundle_sha256": meta["bundle_sha256"], "hauteur_mesuree_cm": meta["s_info"]["hauteur_mesuree_cm"],
                       "volume_maillage_cm3": round(meta["volume_silhouette_cm3"], 1),
                       "noeuds": len(sil_noeuds), "plages": ce.rle(sil_noeuds),
                       "repere": "pose de référence (A-pose de la silhouette), nœuds h·(i, j, k)"},
        "ddl": ddls, "pose_reference": ref, "concordance_cinematique": meta["concordance"],
        "sites": {s: {**meta["sites"][s], "segment_de_coque": ce.est_segment(s)} for s in sorted(meta["sites"])},
        "ossature_points": {s: [[round(float(x), 3) for x in p] for p in ctx["pts_ci"][s]] for s in sorted(ctx["pts_ci"])},
        "exclusions_admissibilite": [list(e) for e in sorted(ctx["exclusions"])],
        "plan": {"a_raffiner": sorted(plan["a_raffiner"]), "niveau3": plan["niveau3"],
                 "segments_niveau3": sorted(plan["segments_niveau3"]), "essais_regle_d_arret": essais},
        "paires": rec_paires, "segments": sortie_segs, "affinage_spatial": affinage,
        "verification_exacte": {"mesures": len(verif),
                                "distance_min_cm": min((v["distance_min_cm"] for v in verif), default=None),
                                "par_paire": verif},
        "recoupement": {"entrees": rec, "contradictions": len(contra), "classement_controle_8": classement},
        "durees": {**meta["durees"], **durees_taches, "verification_s": duree_verif,
                   "assemblage_s": round(time.time() - DEBUT, 1)},
        "erreurs": erreurs,
    }
    # FR3DV2-30 : les paramètres de charnière de B5 avec lesquels l'ossature de la main a été posée (contrôlé au build)
    ce.tamponner(art, ce.PRODUCTEUR_VOLUMIQUE, B5.PARAMS)
    Path(a.mesures).parent.mkdir(parents=True, exist_ok=True)
    Path(a.mesures).write_text(json.dumps(art, ensure_ascii=False, separators=(",", ":"), default=float) + "\n",
                               encoding="utf-8")
    journal(f"artefact écrit : {a.mesures} ; erreurs : {erreurs}")
    if erreurs:
        raise SystemExit("contrôles en échec :\n  - " + "\n  - ".join(erreurs))


def main():
    a = arguments()
    {"prep": mode_prep, "travail": mode_travail, "final": mode_final}[a.mode](a)


if __name__ == "__main__":
    main()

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
from fr3d.blender import scene_epaule_poignet as sep  # noqa: E402
from fr3d.checks import enveloppes as ce  # noqa: E402

R = ce.REGLE
D = R["portee_cm"]
BLOC = 4   # nœuds par côté d'un bloc d'élagage (évaluation seulement : le résultat n'en dépend pas)
# plafond de la marge utile : au-delà, un nœud est « libre » pour cette paire (criblage à 4 cm, seuil 2 m bien
# en dessous) ; les marges sous le plafond sont exactes, celles au-dessus ne sont pas affinées
PLAFOND = R["crible_cm"] + 0.5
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
        for k in range(R["niveau_max"] + 1):
            fs = fichiers_niveau(dossier, cle, k)
            if not fs:
                continue
            self.niveaux[k] = [(json.loads(f.read_text(encoding="utf-8")), np.load(str(f)[:-5] + ".npz")) for f in fs]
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
    historique = {s: [] for s in calc}

    def instantane(k, k_de):
        charger(k_de)
        for s in calc:
            S = segment(ctx, s)
            n, c = volume_et_carte(S, s, axes, 2 * R["marge_min_cm"], sil, sites)
            historique[s].append({"k": k, "noeuds": n, "volume_cm3": round(n * h ** 3, 3),
                                  "entame_noeuds": int(S.candidat.sum()) - n, "candidats": int(S.candidat.sum()),
                                  "carte": c["epaisseur_cm"]})
    for k in range(R["niveau_production"] + 1):
        instantane(k, {c: (lambda z, k=k, c=c: k if c in retenues else 0) for c in specs})
    # niveau 3 pour tout segment qui ne converge pas STRICTEMENT au niveau 2 (règle d'origine, § 3.4)
    a_raffiner = {s for s in calc if s == R["segment_affinage"] or ce.mode_convergence(historique[s]) != "stricte"}
    niveau3 = sorted(c for c in retenues if {specs[c]["a"], specs[c]["b"]} & a_raffiner)
    touches = {z for c in niveau3 for z in (specs[c]["a"], specs[c]["b"]) if z in calc}
    return {"retenues": retenues, "marges": marges, "niveau3": niveau3, "historique": historique,
            "a_raffiner": a_raffiner, "segments_niveau3": touches}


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
    # niveau 3 : instantané des segments touchés par une paire de niveau 3 (les deux bouts)
    k_de = {c: (lambda z, c=c: (3 if c in plan["niveau3"] else 2) if c in plan["retenues"] else 0) for c in specs}
    hist = plan["historique"]
    sites, sil = ctx["sites"], ctx["sil"]
    axes = axes_segments()
    for s in calc:
        S = segment(ctx, s)
        S.par_paire = {}
    for cle, f in k_de.items():
        sp = specs[cle]
        for z, w in ((sp["a"], sp["b"]), (sp["b"], sp["a"])):
            if z in calc:
                segment(ctx, z).par_paire[w] = res[cle].minima(z, f(z))
    for s in sorted(plan["segments_niveau3"]):
        S = segment(ctx, s)
        n, c = volume_et_carte(S, s, axes, 2 * R["marge_min_cm"], sil, sites)
        hist[s].append({"k": 3, "noeuds": n, "volume_cm3": round(n * h ** 3, 3), "entame_noeuds": int(S.candidat.sum()) - n,
                        "candidats": int(S.candidat.sum()), "carte": c["epaisseur_cm"]})
        ok, dv, dt = ce.converge(hist[s])
        journal(f"  {s} niveau 3 : {n} nœuds ; variation {dv:.4%} / {dt:.3f} cm")

    # --- raffinement spatial (doc § 3.6) : mêmes poses, champs à h / 2
    seg_af = R["segment_affinage"]
    h2 = R["h_affinage_cm"]
    voisins = sorted(["thorax", seg_af.replace("bras", "avant_bras")])
    S1 = Segment(ctx["sites"][seg_af], h, segment(ctx, seg_af).T_ref, sil)
    S2 = segment(ctx, seg_af, h2)
    affinage = {"segment": seg_af, "paires": []}
    for v in voisins:
        cle = " / ".join(sorted((seg_af, v)))
        S1.par_paire[v] = segment(ctx, seg_af).par_paire[v]
        mn = np.full(len(S2.X), np.inf, np.float32)
        fs = sorted(Path(a.resultats).glob(f"{nom_fichier(cle)}__affinage__t*.json"))
        if not fs:
            raise SystemExit(f"résultats d'affinage manquants : {cle}")
        for f in fs:
            z_ = np.load(str(f)[:-5] + ".npz")
            i, val = z_[f"{seg_af}|idx"], z_[f"{seg_af}|val"]
            mn[i] = np.minimum(mn[i], val)
        S2.par_paire[v] = (mn, np.zeros(len(S2.X), np.int32))
        affinage["paires"].append({"voisin": v, "poses": len(res[cle].poses(k_de[cle](seg_af))),
                                   "tranches": len(fs)})
    c1 = carte(S1, seg_af, *axes[seg_af], 2 * R["marge_min_cm"], sil, voisins)
    c2 = carte(S2, seg_af, *axes[seg_af], 2 * R["marge_min_cm"], ctx["sil2"], voisins)
    # écart de la carte entre h et h / 2, case par case, là où les deux grilles voient l'ossature du segment au même
    # rayon (± h / 2) : ailleurs, c'est la résolution de l'OSSATURE (une pièce fine vue à h / 2 seulement) qui change le
    # point de départ du rayon, pas l'enveloppe (doc § 3.6, révision 4)
    cases, ecartees = [], []
    for t, l1, l2, r1, r2 in zip(R["stations"], c1["epaisseur_cm"], c2["epaisseur_cm"], c1["r_in_cm"], c2["r_in_cm"]):
        for j, (x, y, a_, b_) in enumerate(zip(l1, l2, r1, r2)):
            if x is None and y is None:
                continue
            ent = {"t": t, "secteur": j, "h": x, "h_affinage": y, "r_in_h": a_, "r_in_h_affinage": b_,
                   "ecart": abs((x or 0.0) - (y or 0.0))}
            (cases if a_ is not None and b_ is not None and abs(a_ - b_) <= h / 2 else ecartees).append(ent)
    cases.sort(key=lambda e: -e["ecart"])
    ecartees.sort(key=lambda e: -e["ecart"])
    journal(f"raffinement spatial : 5 plus grands écarts {cases[:5]} ; hors comparaison (départ différent) "
            f"{len(ecartees)} cases, les 3 plus grandes {ecartees[:3]}")
    affinage.update({"delta_grille_cm": round(cases[0]["ecart"], 4) if cases else 0.0,
                     "cases_comparees": len(cases), "cases_ecartees": len(ecartees),
                     "plus_grands_ecarts": cases[:5], "ecartees_plus_grands_ecarts": ecartees[:5],
                     "carte_h": c1["epaisseur_cm"],
                     "carte_h_affinage": c2["epaisseur_cm"],
                     "volume_h_cm3": round(float(S1.gabarit(2 * R["marge_min_cm"]).sum()) * h ** 3, 2),
                     "volume_h_affinage_cm3": round(float(S2.gabarit(2 * R["marge_min_cm"]).sum()) * h2 ** 3, 2)})
    journal(f"raffinement spatial : Δ_grille = {affinage['delta_grille_cm']} cm ; volumes {affinage['volume_h_cm3']} / "
            f"{affinage['volume_h_affinage_cm3']} cm³")

    # --- marges, gabarits, cartes
    sortie_segs = {}
    for s in calc:
        S = segment(ctx, s)
        ok, dv, dt = ce.converge(hist[s])
        m = ce.marge(dt, affinage["delta_grille_cm"])
        if 2 * m + 0.5 > PLAFOND:
            raise SystemExit(f"{s} : seuil 2 m = {2 * m} trop près du plafond {PLAFOND} des marges suivies")
        seuil = 2 * m
        g = S.gabarit(seuil)
        c = carte(S, s, *axes[s], seuil, sil, sorted(S.par_paire))
        r = resume(c, sites)
        prov = sorted(set(sites[s].d13) | {d for x in (r["corps"], r["tout"]) if x and x["cause"] in sites
                                           for d in sites[x["cause"]].d13})
        sortie_segs[s] = {
            "gabarit": {"plages": ce.rle([tuple(int(v) for v in n) for n in S.idx[g]]), "noeuds": int(g.sum()),
                        "seuil_cm": round(seuil, 4), "repere": "os au repos (repère squelette), nœuds h·(i, j, k)"},
            "volume_cm3": round(float(g.sum()) * h ** 3, 2), "marge_cm": m,
            "convergence": {"niveaux": hist[s], "converge": ok, "variation_volume": dv, "variation_carte_cm": dt},
            "carte": c, "resume": r, "provisoire": prov,
            "pose_reference": [[round(float(x), 6) for x in l] for l in S.T_ref.tolist()]}
        journal(f"{s} : m = {m} cm, {int(g.sum())} nœuds, corps {r['corps']}, tout {r['tout']}")

    # --- paires : comptes, poses témoins
    rec_paires = {}
    for cle, sp in sorted(specs.items()):
        ids = sp["ddl"]
        arts = ce.articulations_du_chemin(cin, ids)
        kp = (3 if cle in plan["niveau3"] else 2) if cle in plan["retenues"] else 0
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
            Xg = S.X[S.gabarit(sortie_segs[z]["gabarit"]["seuil_cm"])]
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

    # --- recoupement avec la table des dégagements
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
                 "segments_niveau3": sorted(plan["segments_niveau3"])},
        "paires": rec_paires, "segments": sortie_segs, "affinage_spatial": affinage,
        "verification_exacte": {"mesures": len(verif),
                                "distance_min_cm": min((v["distance_min_cm"] for v in verif), default=None),
                                "par_paire": verif},
        "recoupement": {"entrees": rec, "contradictions": len(contra)},
        "durees": {**meta["durees"], **durees_taches, "verification_s": duree_verif,
                   "assemblage_s": round(time.time() - DEBUT, 1)},
        "erreurs": erreurs,
    }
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

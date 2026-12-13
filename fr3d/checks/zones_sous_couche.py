"""FR3DV2-24, phase 2, § 9.1 de docs/FR3DV2-24-sous-couche.md — l'étendue des zones de la sous-couche, LUE dans le cache
du balayage de la phase 1. Sans Blender, sans balayage : lecture de résultats déjà calculés.

    python -m fr3d.checks.zones_sous_couche --cache <dossier du cache> [--ecrire] [--temoin-cuisse] [--niveau K]

LECTURE PUBLIÉE : « attribuee » (LECTURE_PUBLIEE, décision de Pepper du 13/12/2026, § 9.1 bis). La lecture
« litterale » est publiée aussi, marquée `diagnostic: true`, comme diagnostic seulement. `--niveau K` lit les zones à
un autre niveau que le niveau publié (sans --ecrire) ; la largeur minimale des zones étroites (genou, coude) à chaque
niveau depuis 2 est toujours publiée (`largeur_min_par_niveau`, contrainte 5).

`--cache` est OBLIGATOIRE (aucun chemin par défaut) : le dossier `env_cache` d'un balayage (cache.json, cache.npz,
resultats/). Le module ne l'écrit jamais.

Ce qu'il fait, dans l'ordre :
1. RECOUPEMENT — avant tout chiffre, prouve que ce cache est celui qui a produit `fr3d/articulations/enveloppes.json`
   publié : (a) nombres de poses évaluées par niveau des quatre paires ; (b) témoins par paire recalculés depuis les
   minima du cache ; (c) gabarit publié de `tibia.L` (convergé, aucune prudence : gabarit = candidats ∩ s ≥ 2 m) refait
   nœud pour nœud ; (d) pose de référence des six segments ; (option `--temoin-cuisse`) nœuds de `cuisse.L` au niveau
   5 (historique de convergence publié). Un seul écart : arrêt, rien n'est publié.
2. ZONES — pour chaque paire (A, B), le champ par paire s_AB(x) = min sur les poses évaluées de la paire (tous les
   niveaux qu'utilise l'artefact publié) de d_B(T_AB(q) x) − d_A(x), tel que le balayage l'a écrit (minima sous le
   plafond) ; la zone = nœuds de PEAU (candidats du segment dont la profondeur dans la silhouette est < h) avec
   s_AB < 2 m, des deux côtés ; m = REGLE["marge_fixe_cm"] (non modifié).
3. ANNEAU — les nœuds des deux côtés, ramenés au repos dans le repère de l'os du segment DISTAL de la paire, sur l'axe
   de sa carte des épaisseurs publiée (§ 5 de FR3DV2-24-enveloppes.md, mêmes 16 secteurs, même secteur 0) : par
   secteur, nombre de nœuds, étendue axiale, largeur ; fermeture = les 16 secteurs occupés ; trous = secteurs vides et
   coupures axiales (deux nœuds consécutifs d'un secteur, le long de l'axe, écartés de plus de 2 h).

Les fonctions de lecture (`Champ.lire`, `Segment`, `minima`) reproduisent celles de fr3d/blender/enveloppes.py, qui
importe `bpy` et ne se charge pas hors Blender ; le recoupement (c) est ce qui prouve qu'elles lisent comme lui.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[2]
if str(RACINE) not in sys.path:
    sys.path.insert(0, str(RACINE))

from fr3d.blender.resultats_npz import NpzParesseux  # noqa: E402  (sans bpy)
from fr3d.checks import enveloppes as ce  # noqa: E402

R = ce.REGLE
D = R["portee_cm"]
BLOC = 4
PLAFOND = R["crible_cm"] + 0.5
ARTEFACT_ENVELOPPES = RACINE / "fr3d/articulations/enveloppes.json"
ARTEFACT = RACINE / "fr3d/articulations/zones_sous_couche.json"

# les quatre zones de la méthode (§ 1.1 de docs/FR3DV2-24-sous-couche.md), côté gauche calculé ; le segment distal porte
# l'axe sur lequel l'anneau est lu (centre de l'articulation = début de son axe)
ZONES = ("aisselle.L", "coude.L", "aine.L", "genou.L")
DISTAL = {"aisselle.L": "bras.L", "coude.L": "avant_bras.L", "aine.L": "cuisse.L", "genou.L": "tibia.L"}
SEGMENT_RECOUPE = "tibia.L"
COUPURE_AXIALE_CM = 2 * R["h_cm"]
# deux lectures du « corps de A » du § 1.2 (la règle, m et le seuil sont les mêmes) :
# - "attribuee" : LA LECTURE PUBLIÉE. Le point est en plus attribué à A au repos (d_B − d_A ≥ 0 à la pose de
#   référence, « un point de chair appartient à l'os le plus proche ») ;
# - "litterale" : DIAGNOSTIC SEULEMENT. Le corps de A est la silhouette entière posée sur A ; la zone y prend la chair
#   de B à portée de A, mesure la portée du champ (±17 cm) et empiète sur l'enveloppe publiée de l'autre segment.
LECTURES = ("litterale", "attribuee")
LECTURE_PUBLIEE = "attribuee"
DECISION_LECTURE = ("FR3DV2-24 § 9.1 bis, décision de Pepper du 13/12/2026 : la lecture attribuée (d_B − d_A ≥ 0 à la "
                    "pose de référence) est la lecture publiée des quatre zones, genou compris ; la lecture littérale "
                    "mesure la portée du champ (±17 cm), pas l'articulation, et empiète sur l'enveloppe publiée de "
                    "l'autre segment dans 3 zones sur 4 — elle reste dans l'artefact comme diagnostic seulement")
# contrainte 5 (§ 6 de docs/FR3DV2-24-sous-couche.md) : les secteurs étroits (rotule, olécrane), suivis à chaque niveau
ZONES_ETROITES = ("genou.L", "coude.L")
NIVEAU_MIN_SUIVI = 2


# ------------------------------------------------------------------------------------------------ lecture
class Champ:
    """Champ scalaire aux nœuds h·(i, j, k), boîte [lo, hi] ; lecture trilinéaire (copie de fr3d/blender/enveloppes.py)."""

    def __init__(self, lo, hi, h, valeurs, defaut):
        self.lo, self.hi, self.h, self.defaut = np.asarray(lo), np.asarray(hi), h, defaut
        self.forme = tuple(int(x) for x in (self.hi - self.lo + 1))
        self.v = valeurs.reshape(self.forme).astype(np.float32)
        self.plat = self.v.ravel()

    def noeuds(self) -> np.ndarray:
        g = np.stack(np.meshgrid(*[np.arange(a, b + 1) for a, b in zip(self.lo, self.hi)], indexing="ij"), -1)
        return g.reshape(-1, 3)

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


def appliquer(T, P):
    return P @ T[:3, :3].T + T[:3, 3]


def inv(M):
    R_ = M[:3, :3].T
    out = np.eye(4)
    out[:3, :3] = R_
    out[:3, 3] = -R_ @ M[:3, 3]
    return out


class Segment:
    """Les nœuds candidats d'un segment, dans l'ordre exact du balayage (fr3d/blender/enveloppes.Segment)."""

    def __init__(self, champ: Champ, h, T_ref, sil: Champ):
        self.h, self.T_ref = h, T_ref
        idx = champ.noeuds()
        dA = champ.plat
        X = idx * h
        corps = sil.lire(appliquer(T_ref, X))
        garde = (dA >= -1.0) & (dA <= D - 0.5) & (corps >= -1.0)
        idx, X, dA, corps = idx[garde], X[garde], dA[garde], corps[garde]
        bl = np.floor_divide(idx, BLOC)
        ordre = np.lexsort((idx[:, 2], idx[:, 1], idx[:, 0], bl[:, 2], bl[:, 1], bl[:, 0]))
        self.idx, self.X, self.dA, self.corps = idx[ordre], X[ordre], dA[ordre], corps[ordre]
        self.candidat = (self.dA >= 0) & (self.corps >= 0)


def nom_fichier(cle):
    return cle.replace(" / ", "__").replace(".", "_")


class Cache:
    """Un cache de balayage, en lecture seule."""

    def __init__(self, dossier):
        self.dossier = Path(dossier)
        for f in ("cache.json", "cache.npz", "resultats"):
            if not (self.dossier / f).exists():
                raise FileNotFoundError(f"cache illisible : {self.dossier / f} absent")
        self.meta = json.loads((self.dossier / "cache.json").read_text(encoding="utf-8"))
        self.resultats = self.dossier / "resultats"
        self.cin = ce.Cinematique(ce.ddl_depuis_artefacts(RACINE))
        self.specs = ce.paires_calculees(self.cin)
        self.q_ref = self.meta["ref"]["q"]
        h = R["h_cm"]
        with np.load(self.dossier / "cache.npz") as z:
            self.sil = Champ(z["sil|lo"], z["sil|hi"], float(z["sil|h"][0]), z["sil|v"], -D)
            self._champs = {}
            for k in z.files:
                if k.startswith("champ|") and k.endswith(f"|{h}|v"):
                    s = k.split("|")[1]
                    self._champs[s] = Champ(z[f"champ|{s}|{h}|lo"], z[f"champ|{s}|{h}|hi"], h, z[k], D)
        self._segs, self._fichiers = {}, {}

    def T_ref(self, s):
        return np.array(self.cin.monde(s, self.q_ref), dtype=float)

    def segment(self, s) -> Segment:
        if s not in self._segs:
            self._segs[s] = Segment(self._champs[s], R["h_cm"], self.T_ref(s), self.sil)
        return self._segs[s]

    def fichiers(self, cle, k):
        if (cle, k) not in self._fichiers:
            fs = sorted(self.resultats.glob(f"{nom_fichier(cle)}__k{k}__t*.json"),
                        key=lambda p: int(p.stem.rsplit("__t", 1)[1]))
            self._fichiers[(cle, k)] = [(json.loads(f.read_text(encoding="utf-8")), f) for f in fs]
        return self._fichiers[(cle, k)]

    def minima(self, cle, z, kmax):
        """(marge min, index global de pose) du segment z contre l'autre site de la paire, poses des niveaux ≤ kmax
        (fr3d/blender/enveloppes.Resultats.minima)."""
        n = len(self.segment(z).X)
        mn = np.full(n, np.inf, np.float32)
        arg = np.full(n, -1, np.int32)
        decal = 0
        for k in range(kmax + 1):
            for meta, f in self.fichiers(cle, k):
                z_ = NpzParesseux(str(f)[:-5] + ".npz")
                if f"{z}|idx" in z_.files:
                    i, v, g = z_[f"{z}|idx"], z_[f"{z}|val"], z_[f"{z}|arg"]
                    m = v < mn[i]
                    mn[i[m]], arg[i[m]] = v[m], g[m] + decal
                decal += len(meta["poses"])
        return mn, arg

    def poses(self, cle, kmax):
        return [q for k in range(kmax + 1) for meta, _ in self.fichiers(cle, k) for q in meta["poses"]]

    def evaluees(self, cle, k):
        return sum(len(meta["poses"]) for kk in range(k + 1) for meta, _ in self.fichiers(cle, kk))


def niveau_publie(art, cle) -> int:
    return len(art["paires"][cle]["niveaux"]) - 1


# ------------------------------------------------------------------------------------------------ recoupement
def recouper(cache: Cache, art: dict, temoin_cuisse=False) -> dict:
    """Le cache est-il celui de l'artefact publié ? Chaque comparaison est publiée ; `ok` est leur conjonction."""
    out, ok = {}, True
    m = ce.marge()
    # (a) poses évaluées et (b) témoins, pour les quatre paires
    paires = {}
    for zone in ZONES:
        cle = cle_de_zone(zone)
        r = art["paires"][cle]
        kp = niveau_publie(art, cle)
        ev = [{"k": n["k"], "publie": n["evaluees"], "cache": cache.evaluees(cle, n["k"])} for n in r["niveaux"]]
        poses = cache.poses(cle, kp)
        temoins = []
        for z in (r["a"], r["b"]):
            S = cache.segment(z)
            mn, arg = cache.minima(cle, z, kp)
            proches = S.candidat & (mn <= 2 * m + 1.0) & (arg >= 0)
            if proches.any():
                cnt = np.bincount(arg[proches])
                for i in np.argsort(-cnt, kind="stable")[:R["temoins_par_paire"]]:
                    if cnt[i] > 0 and poses[int(i)] not in temoins:
                        temoins.append(poses[int(i)])
        temoins = [{k: round(v, 6) for k, v in sorted(q.items())} for q in temoins]
        egal_ev = all(e["publie"] == e["cache"] for e in ev)
        egal_t = temoins == r["temoins"]
        ok &= egal_ev and egal_t
        paires[cle] = {"niveau": kp, "poses_evaluees": ev, "poses_evaluees_egales": egal_ev,
                       "temoins_publies": len(r["temoins"]), "temoins_recalcules": len(temoins), "temoins_egaux": egal_t}
    out["paires"] = paires
    # (c) gabarit publié d'un segment convergé sans prudence, nœud pour nœud
    s = SEGMENT_RECOUPE
    pub = art["segments"][s]
    if pub["prudence_appliquee"] != "aucune":
        raise SystemExit(f"{s} : prudence « {pub['prudence_appliquee']} » — il ne peut plus servir de recoupement exact")
    S = cache.segment(s)
    smin = np.full(len(S.X), np.inf, np.float32)
    for cle, sp in sorted(cache.specs.items()):
        if s in (sp["a"], sp["b"]):
            mn, _ = cache.minima(cle, s, niveau_publie(art, cle))
            smin = np.minimum(smin, mn)
    g = S.candidat & (smin >= ce.seuil_fixe())
    rle = ce.rle([tuple(int(v) for v in n) for n in S.idx[g]])
    egal_g = rle == pub["gabarit"]["plages"]
    ok &= egal_g
    out["gabarit"] = {"segment": s, "noeuds_publies": pub["gabarit"]["noeuds"], "noeuds_recalcules": int(g.sum()),
                      "plages_egales": egal_g}
    # (d) pose de référence (l'artefact l'arrondit à 1e-6)
    ecart = max(float(np.abs(cache.T_ref(x) - np.array(art["segments"][x]["pose_reference"])).max())
                for x in sorted({z for zn in ZONES for z in paires_de(zn)}))
    ok &= ecart < 1e-5
    out["pose_reference_ecart_max"] = ecart
    # (option) cuisse.L au niveau 5 : le témoin nommé par la demande (historique de convergence publié)
    if temoin_cuisse:
        s = "cuisse.L"
        S = cache.segment(s)
        smin = np.full(len(S.X), np.inf, np.float32)
        for cle, sp in sorted(cache.specs.items()):
            if s in (sp["a"], sp["b"]):
                smin = np.minimum(smin, cache.minima(cle, s, niveau_publie(art, cle))[0])
        n5 = int((S.candidat & (smin >= ce.seuil_fixe())).sum())
        pub5 = next(e["noeuds"] for e in art["segments"][s]["convergence"]["niveaux"] if e["k"] == 5)
        ok &= n5 == pub5
        out["cuisse_niveau_5"] = {"noeuds_publies": pub5, "noeuds_recalcules": n5, "egal": n5 == pub5}
    out["ok"] = bool(ok)
    return out


# ------------------------------------------------------------------------------------------------ zones et anneaux
def cle_de_zone(zone) -> str:
    cles = [c for c, p in ce.paires_de_compression().items() if p["zone"] == zone]
    if len(cles) != 1:
        raise SystemExit(f"{zone} : {len(cles)} paires dans zones_de_compression (la méthode en veut exactement une)")
    return cles[0]


def paires_de(zone):
    a, b = cle_de_zone(zone).split(" / ")
    return a, b


def repere_axe(axe):
    """(P0, u, L, e1, e2) : même repère que ce.case_du_noeud (secteur 0 vers l'avant −Y, sens direct)."""
    P0, P1 = np.array(axe[0], float), np.array(axe[1], float)
    u = P1 - P0
    L = float(np.linalg.norm(u))
    u = u / L
    av = np.array((0.0, -1.0, 0.0)) if abs(u[1]) < 0.9 else np.array((0.0, 0.0, 1.0))
    e1 = av - np.dot(av, u) * u
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(u, e1)
    return P0, u, L, e1, e2


def bandes(sec: dict) -> list[tuple[float, float]]:
    """Les intervalles axiaux d'un secteur, coupés aux coupures axiales."""
    if not sec["noeuds"]:
        return []
    bornes = [sec["s_min_cm"]] + [x for c in sec["coupures_axiales"] for x in c] + [sec["s_max_cm"]]
    return [(bornes[i], bornes[i + 1]) for i in range(0, len(bornes), 2)]


def fermeture(secteurs: list[dict]) -> bool:
    """L'anneau est fermé s'il existe une bande par secteur, du secteur 0 au secteur 15 et retour au 0, chacune
    recouvrant (à la coupure axiale près) celle du secteur voisin : un chemin continu de peau qui fait le tour."""
    tol = COUPURE_AXIALE_CM
    bs = [bandes(s) for s in secteurs]
    if any(not b for b in bs):
        return False

    def touche(x, y):
        return x[0] <= y[1] + tol and y[0] <= x[1] + tol
    for depart in bs[0]:
        atteintes = [depart]
        for k in range(1, len(bs)):
            atteintes = [b for b in bs[k] if any(touche(a, b) for a in atteintes)]
            if not atteintes:
                break
        if any(touche(a, depart) for a in atteintes):
            return True
    return False


def anneau(points: np.ndarray, axe, noms=None) -> dict:
    P0, u, L, e1, e2 = repere_axe(axe)
    noms = noms or [None] * R["secteurs"]
    x = points - P0
    s = x @ u
    r = x - np.outer(s, u)
    c1, c2 = r @ e1, r @ e2
    n_sect = R["secteurs"]
    j = np.rint(np.arctan2(c2, c1) / (2 * math.pi / n_sect)).astype(int) % n_sect
    secteurs, trous = [], []
    for k in range(n_sect):
        sk = np.sort(s[j == k])
        if not len(sk):
            secteurs.append({"secteur": k, "nom": noms[k], "noeuds": 0})
            trous.append({"secteur": k, "nom": noms[k], "type": "secteur vide"})
            continue
        sauts = np.diff(sk)
        coupures = [[round(float(a), 3), round(float(b), 3)] for a, b, d in zip(sk[:-1], sk[1:], sauts)
                    if d > COUPURE_AXIALE_CM]
        for cp in coupures:
            trous.append({"secteur": k, "nom": noms[k], "type": "coupure axiale", "entre_cm": cp})
        secteurs.append({"secteur": k, "nom": noms[k], "noeuds": int(len(sk)), "s_min_cm": round(float(sk[0]), 3),
                         "s_max_cm": round(float(sk[-1]), 3), "largeur_cm": round(float(sk[-1] - sk[0]), 3),
                         "t_min": round(float(sk[0] / L), 3), "t_max": round(float(sk[-1] / L), 3),
                         "coupures_axiales": coupures})
        # la bande du pli : celle qui contient le centre de l'articulation (s = 0), sinon la plus proche ; les autres
        # bandes du secteur sont des îlots séparés par une coupure axiale
        bs = bandes(secteurs[-1])
        b0 = min(bs, key=lambda b: 0.0 if b[0] <= 0.0 <= b[1] else min(abs(b[0]), abs(b[1])))
        secteurs[-1]["bande_du_pli_cm"] = [b0[0], b0[1]]
        secteurs[-1]["largeur_bande_du_pli_cm"] = round(b0[1] - b0[0], 3)
    larg = [x["largeur_cm"] for x in secteurs if x["noeuds"]]
    lp = [x["largeur_bande_du_pli_cm"] for x in secteurs if x["noeuds"]]
    vides = [t for t in trous if t["type"] == "secteur vide"]
    return {"axe": [[round(float(v), 4) for v in p] for p in axe], "longueur_axe_cm": round(L, 3),
            "secteur_0": [round(float(v), 4) for v in e1], "secteur_4": [round(float(v), 4) for v in e2],
            "secteurs": secteurs, "tour_complet": not vides, "ferme": fermeture(secteurs), "trous": trous,
            "largeur_min_cm": min(larg) if larg else None, "largeur_max_cm": max(larg) if larg else None,
            "ferme_par_la_bande_du_pli": not vides and all(
                secteurs[k]["bande_du_pli_cm"][0] <= secteurs[(k + 1) % n_sect]["bande_du_pli_cm"][1] + COUPURE_AXIALE_CM
                and secteurs[(k + 1) % n_sect]["bande_du_pli_cm"][0] <= secteurs[k]["bande_du_pli_cm"][1] + COUPURE_AXIALE_CM
                for k in range(n_sect)),
            "largeur_bande_du_pli_min_cm": min(lp) if lp else None,
            "largeur_bande_du_pli_max_cm": max(lp) if lp else None}


def zones(cache: Cache, art: dict, niveau: int | None = None) -> dict:
    """Les quatre zones, dans les deux lectures, au niveau publié de chaque paire (ou au niveau `niveau`)."""
    out = {}
    for zone in ZONES:
        cle = cle_de_zone(zone)
        kp = niveau_publie(art, cle)
        k = kp if niveau is None else niveau
        if not 0 <= k <= kp:
            raise SystemExit(f"{zone} : niveau {k} demandé, le cache n'en porte que 0 à {kp} pour {cle}")
        lectures = {lc: lire_zone(cache, art, zone, k, lc) for lc in LECTURES}
        out[zone] = {"paire": cle, "ddl": cache.specs[cle]["ddl"], "niveau_lu": k, "niveau_publie": kp,
                     "poses_evaluees": cache.evaluees(cle, k), "lecture_publiee": LECTURE_PUBLIEE, **lectures}
    return out


def lire_zone(cache: Cache, art: dict, zone: str, k: int, lecture: str) -> dict:
    """Une zone, lue au niveau k (minima des poses des niveaux ≤ k), dans une lecture."""
    h, seuil = R["h_cm"], ce.seuil_fixe()
    cle = cle_de_zone(zone)
    a, b = paires_de(zone)
    distal = DISTAL[zone]
    T_d_inv = inv(cache.T_ref(distal))
    gab = {x: ce.de_rle(art["segments"][x]["gabarit"]["plages"]) for x in (a, b)}
    cotes, pts = {}, []
    for z, w in ((a, b), (b, a)):
        S = cache.segment(z)
        mn, _ = cache.minima(cle, z, k)
        peau = S.candidat & (S.corps < h)
        dans = peau & (mn < seuil)
        T_zw = inv(cache.T_ref(w)) @ S.T_ref
        # marge au repos (pose de référence) d_B(T x) − d_A(x) : ≥ 0 = le point est attribué à A au repos
        repos = cache._champs[w].lire(appliquer(T_zw, S.X)) - S.dA
        if lecture == "attribuee":
            dans &= repos >= 0
        pts.append(appliquer(T_d_inv @ S.T_ref, S.X[dans]))
        fin = mn[dans]
        # ce que la règle d'étendue recouvre des enveloppes PUBLIÉES (doc § 1.2 : « à vérifier, pas à supposer »)
        propre = sum(tuple(int(v) for v in n) in gab[z] for n in S.idx[dans])
        Y = appliquer(T_zw, S.X[dans])
        autre = sum(tuple(int(v) for v in n) in gab[w] for n in np.rint(Y / h).astype(int))
        cotes[z] = {"noeuds_peau": int(peau.sum()), "noeuds_zone": int(dans.sum()),
                    "noeuds_zone_attribues_a_l_autre_au_repos": int((dans & (repos < 0)).sum()),
                    "dans_enveloppe_publiee_propre": int(propre),
                    f"dans_enveloppe_publiee_de_{w}": int(autre),
                    "s_min_cm": round(float(fin.min()), 4) if len(fin) else None,
                    "s_mediane_cm": round(float(np.median(fin)), 4) if len(fin) else None,
                    "plages": ce.rle([tuple(int(v) for v in n) for n in S.idx[dans]]),
                    "repere": f"os de {z} au repos, nœuds h·(i, j, k)"}
    return {"diagnostic": lecture != LECTURE_PUBLIEE, "cotes": cotes, "anneau": {
        "lu_dans_le_repere_de": distal,
        **anneau(np.concatenate(pts), art["segments"][distal]["carte"]["axe"],
                 art["segments"][distal]["carte"]["noms_secteurs"])}}


def largeurs_par_niveau(cache: Cache, art: dict) -> dict:
    """Contrainte 5 : la largeur minimale de l'anneau publié des zones étroites (genou, coude), à chaque niveau que le
    cache porte depuis le niveau 2, avec le secteur qui la réalise et la largeur de chaque secteur."""
    out = {}
    for zone in ZONES_ETROITES:
        cle = cle_de_zone(zone)
        niveaux = []
        for k in range(NIVEAU_MIN_SUIVI, niveau_publie(art, cle) + 1):
            an = lire_zone(cache, art, zone, k, LECTURE_PUBLIEE)["anneau"]
            occupes = [s for s in an["secteurs"] if s["noeuds"]]
            etroit = min(occupes, key=lambda s: (s["largeur_cm"], s["secteur"]))
            deux = sorted(occupes, key=lambda s: (s["largeur_cm"], s["secteur"]))[:2]
            niveaux.append({"k": k, "poses_evaluees": cache.evaluees(cle, k),
                            "largeur_min_cm": etroit["largeur_cm"], "secteur": etroit["secteur"], "nom": etroit["nom"],
                            "noeuds_du_secteur": etroit["noeuds"],
                            "deux_plus_etroits": [{"secteur": s["secteur"], "nom": s["nom"], "largeur_cm": s["largeur_cm"],
                                                   "noeuds": s["noeuds"]} for s in deux],
                            "largeur_par_secteur_cm": [s.get("largeur_cm") for s in an["secteurs"]],
                            "secteurs_vides": [s["secteur"] for s in an["secteurs"] if not s["noeuds"]]})
        out[zone] = {"paire": cle, "lecture": LECTURE_PUBLIEE, "niveaux": niveaux}
    return out


def calculer(dossier_cache, temoin_cuisse=False, niveau=None) -> dict:
    art = json.loads(ARTEFACT_ENVELOPPES.read_text(encoding="utf-8"))
    cache = Cache(dossier_cache)
    rec = recouper(cache, art, temoin_cuisse)
    out = {"ticket": "FR3DV2-24", "phase": 2, "section": "§ 9.1 de docs/FR3DV2-24-sous-couche.md",
           "module": "fr3d/checks/zones_sous_couche.py",
           "regle": {"marge_fixe_cm": R["marge_fixe_cm"], "seuil_cm": ce.seuil_fixe(), "h_cm": R["h_cm"],
                     "peau": "candidat du segment (d_A ≥ 0, dans la silhouette) à moins de h sous la surface",
                     "coupure_axiale_cm": COUPURE_AXIALE_CM, "secteurs": R["secteurs"]},
           "cache": {"dossier": str(Path(dossier_cache)), "bundle_sha256": cache.meta.get("bundle_sha256")},
           "recoupement": rec,
           "lecture_publiee": LECTURE_PUBLIEE, "decision_lecture": DECISION_LECTURE,
           "lectures_diagnostic": [lc for lc in LECTURES if lc != LECTURE_PUBLIEE]}
    if not rec["ok"]:
        return out
    out["zones"] = zones(cache, art, niveau)
    out["largeur_min_par_niveau"] = largeurs_par_niveau(cache, art)
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--cache", required=True, help="dossier env_cache d'un balayage (lu, jamais écrit)")
    p.add_argument("--ecrire", action="store_true", help=f"écrire {ARTEFACT.relative_to(RACINE)}")
    p.add_argument("--temoin-cuisse", action="store_true", help="recouper aussi cuisse.L au niveau 5 (plus long)")
    p.add_argument("--niveau", type=int, help="lire les zones à ce niveau (≤ niveau publié de chaque paire) au lieu "
                                              "du niveau publié ; incompatible avec --ecrire")
    a = p.parse_args(argv)
    if a.niveau is not None and a.ecrire:
        p.error("--niveau et --ecrire : l'artefact publié est lu au niveau publié de chaque paire")
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):
            flux.reconfigure(encoding="utf-8")
    out = calculer(a.cache, a.temoin_cuisse, a.niveau)
    print(json.dumps(out["recoupement"], ensure_ascii=False, indent=1))
    if not out["recoupement"]["ok"]:
        print("RECOUPEMENT ÉCHOUÉ : ce cache n'est pas celui de l'artefact publié ; rien n'est écrit", file=sys.stderr)
        return 1
    for zone, lecture in ((zn, lc) for zn in out["zones"] for lc in LECTURES):
        zz = out["zones"][zone]
        z = zz[lecture]
        an = z["anneau"]
        etat = "PUBLIÉE" if lecture == LECTURE_PUBLIEE else "diagnostic"
        print(f"{zone} [{lecture}, {etat}] ({zz['paire']}, niveau {zz['niveau_lu']}) : " +
              "; ".join(f"{c} {v['noeuds_zone']} nœuds (à l'autre au repos {v['noeuds_zone_attribues_a_l_autre_au_repos']}) " +
                        str({k: x for k, x in v.items() if k.startswith("dans_")}) for c, v in z["cotes"].items()) +
              f" ; tour complet {an['tour_complet']} ; fermé {an['ferme']} ; largeur {an['largeur_min_cm']} à "
              f"{an['largeur_max_cm']} cm ; secteurs vides {[t['secteur'] for t in an['trous'] if t['type'] == 'secteur vide']}"
              f" ; coupures axiales {sum(t['type'] == 'coupure axiale' for t in an['trous'])}")
    for zone, zl in out["largeur_min_par_niveau"].items():
        for n in zl["niveaux"]:
            print(f"{zone} [{LECTURE_PUBLIEE}] niveau {n['k']} : largeur min {n['largeur_min_cm']} cm, secteur "
                  f"{n['secteur']} {n['nom']} ({n['noeuds_du_secteur']} nœuds) ; deux plus étroits "
                  f"{[(s['secteur'], s['largeur_cm']) for s in n['deux_plus_etroits']]} ; vides {n['secteurs_vides']}")
    if a.ecrire:
        ARTEFACT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"écrit : {ARTEFACT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

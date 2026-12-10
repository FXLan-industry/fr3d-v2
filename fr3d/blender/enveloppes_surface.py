"""FR3DV2-26 — enveloppes de main.L et des doigts par échantillonnage de surface (docs/FR3DV2-26-main-doigts.md).

    blender -b --factory-startup --python-exit-code 1 --python fr3d/blender/enveloppes_surface.py -- \
        --refs C:/Sessions/_refs/fr3dv2-dummy13 --bundle <dossier>/human_base_meshes_bundle.blend \
        --cache <out/enveloppes de FR3DV2-24> --resultats <out/enveloppes/resultats> \
        --segment doigts.L --sortie out/surface/doigts_L.json

Un segment par processus (les deux tournent en parallèle). Aucun balayage neuf : les poses sont celles que FR3DV2-24 a
évaluées (admissibilité, projection), relues niveau par niveau. `--assembler` réunit les sorties dans l'artefact.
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

from fr3d.checks import enveloppes as ce  # noqa: E402

RS = ce.REGLE_SURFACE
DEBUT = time.time()


def journal(msg):
    print(f"[surface {time.time() - DEBUT:7.1f} s] {msg}", flush=True)


def arguments():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--refs")
    p.add_argument("--bundle")
    p.add_argument("--cache")
    p.add_argument("--resultats")
    p.add_argument("--segment")
    p.add_argument("--sortie")
    p.add_argument("--surface", action="store_true", help="§ 2.9 : surfaces et planchers seuls (avant les chiffres)")
    p.add_argument("--assembler", nargs="*", help="sorties à réunir dans l'artefact (Python pur)")
    p.add_argument("--artefact", default=str(RACINE / ce.ARTEFACT))
    return p.parse_args(argv)


# ------------------------------------------------------------------------------------------------ peau (§ 2.1)
def echantillons(site, pas, rng):
    """Points de peau : tirés par aire sur chaque pièce, un par case de `pas`, normale sortante ; un point qui tombe dans
    une autre pièce du site (à 0,02 cm le long de sa normale) n'est pas de la peau."""
    from mathutils.bvhtree import BVHTree
    pieces = []
    for e in site.els:
        co = e.monde(np.eye(4))
        tri = np.array(e.tri, dtype=np.int64)
        pieces.append((e.nom, co, tri, BVHTree.FromPolygons(co.tolist(), e.tri, epsilon=0.0), co.min(0), co.max(0)))
    P, N, piece = [], [], []
    for ip, (nom, co, tri, _, _, _) in enumerate(pieces):
        a, b, c = co[tri[:, 0]], co[tri[:, 1]], co[tri[:, 2]]
        cr = np.cross(b - a, c - a)
        aire = np.linalg.norm(cr, axis=1) / 2
        ok = aire > 1e-12
        a, b, c, cr, aire = a[ok], b[ok], c[ok], cr[ok], aire[ok]
        n_pts = int(math.ceil(aire.sum() / pas ** 2 * RS["sur_echantillonnage"]))
        f = rng.choice(len(aire), size=n_pts, p=aire / aire.sum())
        r1, r2 = rng.random(n_pts), rng.random(n_pts)
        s = np.sqrt(r1)
        pts = a[f] * (1 - s)[:, None] + b[f] * (s * (1 - r2))[:, None] + c[f] * (s * r2)[:, None]
        nn = cr[f] / np.linalg.norm(cr[f], axis=1)[:, None]
        P.append(pts)
        N.append(nn)
        piece.append(np.full(n_pts, ip))
    P, N, piece = np.concatenate(P), np.concatenate(N), np.concatenate(piece)
    aires = np.array([float(np.linalg.norm(np.cross(co[tri[:, 1]] - co[tri[:, 0]], co[tri[:, 2]] - co[tri[:, 0]]),
                                           axis=1).sum() / 2) for (_, co, tri, _, _, _) in pieces])
    peau_tir = est_peau(P, N, piece, pieces)
    # § 2.9 : surface du segment = Σ aire de la pièce × part des tirages (uniformes par aire) qui sont de la peau
    frac = np.array([peau_tir[piece == j].mean() if (piece == j).any() else 0.0 for j in range(len(pieces))])
    surface = float((aires * frac).sum())
    # un par case : le plus proche du centre
    cle = np.floor(P / pas).astype(np.int64)
    centre = (cle + 0.5) * pas
    d2 = ((P - centre) ** 2).sum(1)
    ordre = np.lexsort((d2, cle[:, 2], cle[:, 1], cle[:, 0]))
    cs = cle[ordre]
    prem = np.ones(len(cs), bool)
    prem[1:] = np.any(cs[1:] != cs[:-1], axis=1)
    garde = ordre[prem]
    peau = peau_tir[garde]
    P, N, piece = P[garde], N[garde], piece[garde]
    journal(f"  {site.nom} : {len(P)} cases, {int(peau.sum())} points de peau, {len(pieces)} pièces, "
            f"surface {surface:.2f} cm² (aire brute {aires.sum():.2f})")
    info = {"surface_cm2": round(surface, 3), "aire_brute_cm2": round(float(aires.sum()), 3),
            "tirages": int(len(peau_tir)), "tirages_peau": int(peau_tir.sum())}
    return P[peau], N[peau], piece[peau], [p[0] for p in pieces], info


def est_peau(P, N, piece, pieces):
    """Peau, pas soudure : un point qui tombe dans une autre pièce du site (à 0,02 cm le long de sa normale) est écarté."""
    from mathutils import Vector
    peau = np.ones(len(P), bool)
    Q = P + 0.02 * N
    for j, (_, _, _, bvh, lo, hi) in enumerate(pieces):
        dans_boite = np.all((Q >= lo - 1e-6) & (Q <= hi + 1e-6), axis=1) & (piece != j)
        for i in np.nonzero(dans_boite)[0]:
            r = bvh.find_nearest(Vector(Q[i]))
            if r[0] is not None and (Vector(Q[i]) - r[0]).dot(r[1]) < 0:
                peau[i] = False
    return peau


# ------------------------------------------------------------------------------------------------ silhouette par BVH (§ 2.8)
class SilhouetteBVH:
    """Le corps lu sur son MAILLAGE (révision 1, § 2.8) : pour chaque échantillon de peau p (repère de la référence),
    dedans/dehors en p par parité de rayons parallèles aux axes (vote à 2 sur 3, comme `dedans_vote`), puis les
    croisements EXACTS du maillage le long de la normale n jusqu'au plafond. Un point p + t n est dans le corps si
    dedans(p) XOR (nombre de croisements dans ]0 ; t] impair). Aucun champ, aucune maille."""

    def __init__(self, bvh, P, N, T_ref, portee):
        from mathutils import Vector
        from fr3d.blender.enveloppes import DECALAGE_RAYON
        R, o = T_ref[:3, :3], T_ref[:3, 3]
        Pr, Nr = P @ R.T + o, N @ R.T
        from fr3d.blender.enveloppes import point_dedans
        self.bvh, self.Pr, self.Nr = bvh, Pr, Nr
        self.dedans0 = np.zeros(len(P), bool)
        self.unanime = np.zeros(len(P), bool)
        self.crois = []
        self.corriges, self.par_vote = 0, set()
        for i in range(len(P)):
            p = Pr[i].tolist()
            votes = 0
            for a in range(3):
                d = [0.0, 0.0, 0.0]
                d[a] = 1.0
                q = [p[0] + (DECALAGE_RAYON[0] if a != 0 else 0.0), p[1] + (DECALAGE_RAYON[1] if a != 1 else 0.0), p[2]]
                n = 0
                while n < 1000:
                    r = bvh.ray_cast(q, d, 400.0)
                    if r[0] is None:
                        break
                    n += 1
                    q = [r[0][0] + 1e-5 * d[0], r[0][1] + 1e-5 * d[1], r[0][2] + 1e-5 * d[2]]
                votes += n % 2
            self.dedans0[i] = votes >= 2
            self.unanime[i] = votes in (0, 3)
            # croisements le long de la normale ; contrôle au bout du rayon : la parité prédite doit être celle du vote
            # à 3 axes en p + portée·n. Un rayon qui passe par une arête ou un sommet peut manquer un croisement et
            # inverser tout le reste du rayon (diagnostic de la passe 2, § 7) : on le relance décalé de 1e-4 cm
            # perpendiculairement (comme DECALAGE_RAYON) ; sans accord, l'échantillon est lu par vote nœud par nœud.
            nv = Nr[i]
            fin_dedans = point_dedans(bvh, (Pr[i] + portee * nv).tolist())
            u = np.cross(nv, [1.0, 0.0, 0.0] if abs(nv[0]) < 0.9 else [0.0, 1.0, 0.0])
            u /= np.linalg.norm(u)
            w = np.cross(nv, u)
            ts, essai = None, 0
            for essai, dec in enumerate((np.zeros(3), 1e-4 * u, 1e-4 * w, -1e-4 * (u + w))):
                cand = self._rayon(bvh, (Pr[i] + dec).tolist(), nv.tolist(), portee, Vector)
                if (self.dedans0[i] ^ (len(cand) % 2 == 1)) == fin_dedans:
                    ts = cand
                    break
            if ts is None:
                self.par_vote.add(i)
                ts = np.zeros(0)
            elif essai:
                self.corriges += 1
            self.crois.append(np.asarray(ts))
        # profondeur de l'ossature hors de la peau, au point de peau (dimensionnement de B5, § 2.8) : distance exacte
        self.dist_peau = np.array([bvh.find_nearest(Vector(x))[3] for x in Pr.tolist()], np.float32)

    @staticmethod
    def _rayon(bvh, q, d, portee, Vector):
        ts, t = [], 0.0
        while t < portee and len(ts) < 1000:
            r = bvh.ray_cast(q, d, portee - t)
            if r[0] is None:
                break
            t += (r[0] - Vector(q)).length
            ts.append(t)
            q = [r[0][0] + 1e-5 * d[0], r[0][1] + 1e-5 * d[1], r[0][2] + 1e-5 * d[2]]
            t += 1e-5
        return ts

    def dedans(self, i, t):
        """Statut corps des points p_i + t n_i (i : indices d'échantillons, t : abscisses)."""
        from fr3d.blender.enveloppes import point_dedans
        out = np.empty(len(i), bool)
        for j, (e, tt) in enumerate(zip(i.tolist(), np.broadcast_to(t, len(i)).tolist())):
            if e in self.par_vote:
                out[j] = point_dedans(self.bvh, (self.Pr[e] + tt * self.Nr[e]).tolist())
                continue
            c = self.crois[e]
            out[j] = self.dedans0[e] ^ (int(np.searchsorted(c, tt, side="right")) % 2 == 1)
        return out


def conditions_fixes(P, N, site_bvh, silB, dr, sil_champ=None, T_ref=None):
    """Conditions 1 et 2 du § 2.2, indépendantes de la pose : premier rang k1 non libre (ossature propre ou corps)."""
    kmax = int(round(RS["plafond_cm"] / dr))
    actif = np.ones(len(P), bool)
    k1 = np.full(len(P), kmax + 1, np.int32)
    cause = np.full(len(P), "portée", object)
    lignes, desacc, sur = [], 0, 0
    for k in range(1, kmax + 1):
        i = np.nonzero(actif)[0]
        if not len(i):
            break
        X = P[i] + k * dr * N[i]
        dA = distance_signee(site_bvh, X)
        corps_ok = silB.dedans(i, k * dr)
        if sil_champ is not None:
            v = sil_champ.lire(X @ T_ref[:3, :3].T + T_ref[:3, 3])
            sur_ = np.abs(v) >= sil_champ.h
            sur += int(sur_.sum())
            desacc += int((sur_ & ((v >= 0) != corps_ok)).sum())
        bad_os, bad_sil = dA < 0, ~corps_ok
        bad = bad_os | bad_sil
        k1[i[bad]] = k
        cause[i[bad & bad_os]] = "ossature propre"
        cause[i[bad & ~bad_os]] = "silhouette"
        actif[i[bad]] = False
        ok = i[~bad]
        lignes.append((ok, np.full(len(ok), k, np.int32), X[~bad], dA[~bad]))
    return k1, cause, lignes, {"noeuds_champ_sur": sur, "desaccords_champ_sur": desacc}


def distance_signee(bvh, X):
    from mathutils import Vector
    out = np.empty(len(X), np.float32)
    for i, x in enumerate(X):
        v = Vector(x)
        co, n, _, d = bvh.find_nearest(v, 1e9)
        out[i] = d if (v - co).dot(n) >= 0 else -d
    return out


# ------------------------------------------------------------------------------------------------ nœuds radiaux
class Noeuds:
    """Les nœuds radiaux x = p + t n d'un segment, tronqués au premier nœud hors du corps ou dans l'ossature propre
    (conditions 1 et 2 du § 2.2, indépendantes de la pose) — duck-typing de Segment pour enveloppes.balayer."""

    def __init__(self, P, N, site_bvh, silB, T_ref, sil_champ):
        dr = RS["pas_radial_cm"]
        # premier rang non libre pour une raison fixe ; le corps est lu sur son maillage (silB), le champ à 0,5 cm ne
        # sert qu'au critère (a) du § 2.8 (accord là où il est sûr)
        self.k1_fixe, self.cause_fixe, lignes, self.accord = conditions_fixes(P, N, site_bvh, silB, dr, sil_champ, T_ref)
        self.ech = np.concatenate([l[0] for l in lignes]) if lignes else np.zeros(0, np.int64)
        self.rang = np.concatenate([l[1] for l in lignes]) if lignes else np.zeros(0, np.int32)
        X = np.concatenate([l[2] for l in lignes]) if lignes else np.zeros((0, 3))
        dA = np.concatenate([l[3] for l in lignes]) if lignes else np.zeros(0, np.float32)
        # blocs de 1 cm (élagage de balayer : le résultat n'en dépend pas)
        bl = np.floor(X / RS["bloc_cm"]).astype(np.int64)
        ordre = np.lexsort((self.rang, self.ech, bl[:, 2], bl[:, 1], bl[:, 0]))
        self.ech, self.rang, self.X, self.dA, bl = self.ech[ordre], self.rang[ordre], X[ordre], dA[ordre], bl[ordre]
        nouveau = np.ones(len(bl), bool)
        nouveau[1:] = np.any(bl[1:] != bl[:-1], axis=1)
        self.debut = np.nonzero(nouveau)[0]
        self.bloc = np.cumsum(nouveau) - 1
        self.centre_bloc = (bl[self.debut] + 0.5) * RS["bloc_cm"]
        self.dA_max_bloc = np.maximum.reduceat(self.dA, self.debut) if len(self.dA) else np.zeros(0)
        # borne : Lipschitz du champ trilinéaire (√3) × demi-diagonale du bloc
        self.rayon_bloc = math.sqrt(3) * math.sqrt(3) * RS["bloc_cm"] / 2
        self.n_ech = len(P)


def longueur_libre(nd: Noeuds, s, seuil, retires=None):
    """ℓ par échantillon (§ 2.2) : t du dernier nœud libre avant le premier non libre ; cause."""
    dr = RS["pas_radial_cm"]
    k1 = nd.k1_fixe.copy()
    cause = nd.cause_fixe.copy()
    non = s < seuil
    if retires is not None:
        non = non | retires
    i = np.nonzero(non)[0]
    if len(i):
        e, r = nd.ech[i], nd.rang[i]
        o = np.lexsort((r, e))
        e, r, i = e[o], r[o], i[o]
        prem = np.ones(len(e), bool)
        prem[1:] = e[1:] != e[:-1]
        e, r, i = e[prem], r[prem], i[prem]
        m = r < k1[e]
        k1[e[m]] = r[m]
        cause[e[m]] = "voisin"
    return np.round((k1 - 1) * dr, 4), k1, cause


# ------------------------------------------------------------------------------------------------ poses relues
def poses_par_niveau(env, dossier, cle):
    out = {}
    for k in range(4):
        fs = env.fichiers_niveau(dossier, cle, k)
        if fs:
            out[k] = [q for f in fs for q in json.loads(f.read_text(encoding="utf-8"))["poses"]]
    return out


def voisins(seg):
    """Paires du § 2.3 : (voisin, clé de paire dont on relit les poses)."""
    out = []
    for zone, (paires, arts) in sorted(ce.zones_de_compression().items()):
        for a, b in paires:
            if seg in (a, b):
                w = b if a == seg else a
                out.append((w, zone))
    return sorted(set(out))


def calcul_segment(a):
    import bpy  # noqa: F401
    from mathutils.bvhtree import BVHTree
    from fr3d.blender import enveloppes as env
    seg = a.segment
    ctx = env.charger_cache(a.cache)
    cin = ctx["cin"]
    sc = env.site_scene(a)
    site = sc["sites"][seg]
    T_ref = env.npm(cin.monde(seg, ctx["ref"]["q"]))
    pas = RS["pas_peau_cm"][seg]
    P, N, piece, noms_pieces, info_peau = echantillons(site, pas, np.random.default_rng(RS["graine"]))
    t0 = time.time()
    silB = SilhouetteBVH(sc["sil_bvh"], P, N, T_ref, RS["plafond_cm"] + 0.1)
    journal(f"{seg} : silhouette BVH lue en {time.time() - t0:.0f} s ; {int((~silB.dedans0).sum())} points de peau hors "
            f"du corps, vote unanime {silB.unanime.mean():.4f}")
    t0 = time.time()
    nd = Noeuds(P, N, site.bvh, silB, T_ref, ctx["sil"])
    # critère (b) du § 2.8 : δ_r / 2 sur les conditions fixes
    dr = RS["pas_radial_cm"]
    k1_demi = conditions_fixes(P, N, site.bvh, silB, dr / 2)[0]
    ecart = np.abs((nd.k1_fixe - 1) * dr - (k1_demi - 1) * dr / 2)
    hors = ~silB.dedans0
    lecture = {"silhouette": RS["lecture_silhouette"], **nd.accord,
               "vote_unanime_fraction": round(float(silB.unanime.mean()), 5),
               "rayons_relances_decales": silB.corriges, "echantillons_lus_par_vote_au_noeud": len(silB.par_vote),
               "l_fixe_ecart_demi_pas_max_cm": round(float(ecart.max()), 4),
               "l_fixe_ecart_demi_pas_p99_cm": round(float(np.percentile(ecart, 99)), 4),
               "echantillons_hors_du_corps": int(hors.sum()),
               "ossature_hors_peau_cm": ({"moyen": round(float(silB.dist_peau[hors].mean()), 4),
                                          "p50": round(float(np.percentile(silB.dist_peau[hors], 50)), 4),
                                          "max": round(float(silB.dist_peau[hors].max()), 4)} if hors.any() else None),
               "ossature_sous_peau_cm": ({"moyen": round(float(silB.dist_peau[~hors].mean()), 4),
                                          "p50": round(float(np.percentile(silB.dist_peau[~hors], 50)), 4)}
                                         if (~hors).any() else None)}
    lecture["tenue"] = ce.critere_lecture(lecture)
    journal(f"{seg} : {len(P)} échantillons, {len(nd.X)} nœuds radiaux libres des conditions fixes "
            f"({time.time() - t0:.0f} s) ; lecture {lecture}")
    seuil = ce.seuil_fixe()
    dossier = Path(a.resultats)
    par_paire, comptes = {}, {}
    for w, zone in voisins(seg):
        cle = " / ".join(sorted((seg, w)))
        if seg in ("main.L", "doigts.L") and {seg, w} == {"main.L", "doigts.L"}:
            # 0 DDL entre paume et doigts : une pose, le repos ; voisin lu EXACTEMENT (BVH)
            dB = distance_signee(sc["sites"][w].bvh, nd.X)
            mn = (dB - nd.dA).astype(np.float32)
            par_paire[w] = {k: mn for k in range(4)}
            comptes[w] = {"zone": zone, "poses_de": "repos (0 DDL)", "lecture": "BVH exact", "poses": {k: 1 for k in range(4)}}
            continue
        poses = poses_par_niveau(env, dossier, cle)
        source = cle
        if not poses:
            source = " / ".join(sorted(("main.L", w)))
            poses = poses_par_niveau(env, dossier, source)
        if not poses:
            raise SystemExit(f"{cle} : aucune pose évaluée (ni {source})")
        chB = ctx["sites"][w].champ[ce.REGLE["h_cm"]]
        cumul = np.full(len(nd.X), np.inf, np.float32)
        niv, t1 = {}, time.time()
        for k in range(4):
            if k in poses:
                mn, _ = env.balayer(nd, chB, cin, seg, w, poses[k])
                cumul = np.minimum(cumul, mn)
            niv[k] = cumul.copy()
        par_paire[w] = niv
        comptes[w] = {"zone": zone, "poses_de": source, "lecture": "champ 0,5 cm (cache FR3DV2-24)",
                      "poses": {k: len(poses.get(k, [])) for k in range(4)}, "duree_s": round(time.time() - t1, 1)}
        journal(f"  {cle} (poses de {source}) : {comptes[w]['poses']} en {comptes[w]['duree_s']} s")
    # recoupement : unités de la table qui touchent ce segment (§ 2.7)
    table = json.loads((RACINE / "fr3d/articulations/degagements.json").read_text(encoding="utf-8"))
    unites = [u for u in env.unites_de_la_table(table, {seg})]
    classes, _ = env.classer_recoupement(ctx, unites)
    observe = {}
    for r in classes:
        if r["cas"] in (0, 2):
            w = r["voisin"]
            if {seg, w} == {"main.L", "doigts.L"}:
                m = (distance_signee(sc["sites"][w].bvh, nd.X) - nd.dA).astype(np.float32)
            else:
                m, _ = env.balayer(nd, ctx["sites"][w].champ[ce.REGLE["h_cm"]], cin, seg, w, [r["pose_modele"]])
            observe[r["entree"]] = m
    np.savez(a.sortie + ".npz", P=P, N=N, piece=piece, ech=nd.ech, rang=nd.rang, k1_fixe=nd.k1_fixe,
             cause_fixe=nd.cause_fixe.astype(str),
             **{f"paire|{w}|{k}": v for w, niv in par_paire.items() for k, v in niv.items()},
             **{f"obs|{i}": v for i, v in enumerate(observe.values())})
    Path(a.sortie + ".json").write_text(json.dumps({
        "segment": seg, "pas_peau_cm": pas, "noms_pieces": noms_pieces, "paires": comptes, "classement": classes,
        "peau_info": info_peau, "lecture": lecture,
        "observe": list(observe.keys()), "duree_s": round(time.time() - DEBUT, 1)}, ensure_ascii=False, default=float),
        encoding="utf-8")
    journal(f"{seg} : écrit {a.sortie}")


# ------------------------------------------------------------------------------------------------ assemblage (Python pur)
def zone_main(nom_piece: str) -> str:
    """Zone de la main lue sur la pièce porteuse (remplace la case de la carte)."""
    n = nom_piece.replace("FR2_sq_main_", "").replace("D13_", "")
    for d in ("pouce", "index", "majeur", "annulaire", "auriculaire"):
        if d in n:
            for ph in ("p1", "p2", "p3", "mcp", "ipp", "ipd", "ip", "mc", "cmc"):
                if f"_{ph}" in n or n.startswith(f"{d}_{ph}"):
                    return f"{d} {ph}"
            return d
    return "paume" if "paume" in n else n.rsplit(".", 1)[0]


def assembler(sorties, chemin_artefact):
    seuil = ce.seuil_fixe()
    dr = RS["pas_radial_cm"]
    out, stops = {}, {}
    for s in sorties:
        meta = json.loads(Path(s + ".json").read_text(encoding="utf-8"))
        z = np.load(s + ".npz", allow_pickle=False)
        seg = meta["segment"]

        class _N:
            pass
        nd = _N()
        nd.ech, nd.rang, nd.k1_fixe = z["ech"], z["rang"], z["k1_fixe"]
        nd.cause_fixe = z["cause_fixe"].astype(object)
        voisins_ = sorted(meta["paires"])

        def champ(k):
            v = np.full(len(nd.ech), np.inf, np.float32)
            arg = np.full(len(nd.ech), -1, np.int32)
            for j, w in enumerate(voisins_):
                x = z[f"paire|{w}|{k}"]
                m = x < v
                v[m], arg[m] = x[m], j
            return v, arg
        niveaux, L, S = [], {}, {}
        for k in range(4):
            s_k, arg = champ(k)
            l_k, k1, cause = longueur_libre(nd, s_k, seuil)
            L[k], S[k] = l_k, s_k
            niveaux.append({"niveau": k, "volume_cm3": round(float(l_k.sum()) * meta["pas_peau_cm"] ** 2, 3),
                            "l_moyen_cm": round(float(l_k.mean()), 4), "l_max_cm": round(float(l_k.max()), 4),
                            "l_nul": int((l_k == 0).sum())})
        plaf = RS["plafond_cm"]

        bas = ce.REGLE["champ_suivi_bas_cm"]   # révision 5 bis : s lu dans [−1 ; plafond] (nœud figé en dessous)

        def pas_(n):
            dl = np.abs(L[n + 1] - L[n])
            a_, b_ = np.clip(S[n], bas, plaf), np.clip(S[n + 1], bas, plaf)
            suivi = (a_ < plaf) | (b_ < plaf)
            ds = np.abs(b_ - a_)[suivi]
            v0, v1 = niveaux[n]["volume_cm3"], niveaux[n + 1]["volume_cm3"]
            return {"pas": f"{n} -> {n + 1}", "l_variation_max_cm": round(float(dl.max()), 4),
                    "champ_p99_cm": round(float(np.percentile(ds, 99)) if len(ds) else 0.0, 4),
                    "champ_max_cm": round(float(ds.max()) if len(ds) else 0.0, 4), "noeuds_suivis": int(suivi.sum()),
                    "volume_ecart_relatif": round((v1 - v0) / v0, 5) if v0 else 0.0,
                    "volume_ecart_absolu_cm3": round(v1 - v0, 4),
                    "l_moyen_cm": [niveaux[n]["l_moyen_cm"], niveaux[n + 1]["l_moyen_cm"]],
                    "l_max_cm": [niveaux[n]["l_max_cm"], niveaux[n + 1]["l_max_cm"]],
                    "l_nul": [niveaux[n]["l_nul"], niveaux[n + 1]["l_nul"]],
                    "echantillons_qui_bougent": int((dl > ce.REGLE["seuil_carte_cm"] + 1e-9).sum())}
        conv = [pas_(1), pas_(2)]
        n_der = 2 if ce.converge_surface(conv[0]) else 3
        # causes, niveau par niveau : le voisin qui arrête ℓ au premier nœud non libre de chaque échantillon
        causes = []
        for k in range(4):
            s_k, arg_k = champ(k)
            _, k1, c = longueur_libre(nd, s_k, seuil)
            prem = (nd.rang == k1[nd.ech]) & (s_k < seuil)
            vz = {}
            for i in np.nonzero(prem)[0].tolist():
                w = voisins_[int(arg_k[i])]
                vz[w] = vz.get(w, 0) + 1
            causes.append({"niveau": k, "l_positif": int((L[k] > 0).sum()),
                           "cause": {x: int((c == x).sum()) for x in sorted(set(c.tolist()))},
                           "voisin_qui_arrete": dict(sorted(vz.items(), key=lambda t: -t[1]))})
        juges = conv[:n_der - 1]
        surface = meta["peau_info"]["surface_cm2"]
        plancher = round(ce.plancher_volume(surface, meta["pas_peau_cm"]), 6)
        for p in conv:
            p["volume_converge"] = ce.volume_converge(p, plancher)
        arret = [p for p in juges if not ce.volume_converge(p, plancher)]
        commun = {"surface_cm2": surface, "plancher_volume_cm3": plancher, "lecture": meta["lecture"],
                  "peau_info": meta["peau_info"]}
        if arret or not ce.critere_lecture(meta["lecture"]):
            stops[seg] = {"regle": ("§ 2.5 + § 2.9 : volume > 1 % ET > plancher entre n et n+1 — le segment s'arrête"
                                    if arret else "§ 2.8 : critère de finesse de la lecture non tenu — le segment s'arrête"),
                          **commun,
                          "pas_qui_arretent": arret, "niveaux": niveaux, "convergence": conv, "causes": causes,
                          "echantillons": int(len(z["P"])), "noeuds_radiaux": int(len(nd.ech)),
                          "pas_peau_cm": meta["pas_peau_cm"], "paires": meta["paires"],
                          "classement_table": [{k: r.get(k) for k in ("entree", "voisin", "paire", "cas", "admissible",
                                                                       "dans_le_domaine_balaye", "pose_modele")}
                                               for r in meta["classement"]],
                          "marge_observee_table": {}}
            s_n2 = champ(2)[0]
            l2 = L[2]
            for nom in meta["observe"]:
                m = z[f"obs|{meta['observe'].index(nom)}"]
                sous = np.nonzero(m < seuil)[0]
                dans = sous[nd.rang[sous] * dr <= l2[nd.ech[sous]] + 1e-9]
                stops[seg]["marge_observee_table"][nom] = {
                    "noeuds_sous_le_seuil": int(len(sous)), "dans_l_enveloppe_du_niveau_2": int(len(dans)),
                    "echantillons_touches": len({int(nd.ech[i]) for i in dans.tolist()}),
                    "marge_min_cm": round(float(m.min()), 4) if len(m) else None}
            del s_n2
            continue
        dernier = conv[0] if n_der == 2 else conv[1]
        statut = "convergé" if ce.converge_surface(dernier) else ce.STATUT_NON_CONVERGE
        s_n, arg_n = champ(n_der)
        l_n, k1_n, cause_n = longueur_libre(nd, s_n, seuil)
        l_prec = L[n_der - 1]
        bouge = np.nonzero(np.abs(l_n - l_prec) > ce.REGLE["seuil_carte_cm"] + 1e-9)[0]
        retires = np.zeros(len(nd.ech), bool)
        poches = []
        if statut != "convergé":
            if not ce.prudence_admise_surface(dernier):
                raise SystemExit(f"{seg} : non convergé et champ instable — aucun statut admis")
            for e in bouge.tolist():
                m = (nd.ech == e)
                retires |= m
                poches.append({"echantillon": e, "l_precedent_cm": float(l_prec[e]), "l_dernier_cm": float(l_n[e]),
                               "statut": ce.POCHE_CONTACT if l_n[e] == 0 else ce.POCHE_PRUDENCE,
                               "noeuds": int(m.sum())})
        # poses de la table (§ 2.7)
        z_obs = {nom: z[f"obs|{i}"] for i, nom in enumerate(meta["observe"])}
        entrees, par_noeud = [], {}
        for r in meta["classement"]:
            if r["cas"] not in (0, 2):
                continue
            m = z_obs[r["entree"]]
            l_avant = longueur_libre(nd, s_n, seuil, retires)[0]
            sous = np.nonzero(m < seuil)[0]
            # un nœud ne compte que s'il est dans l'enveloppe (rang ≤ ℓ avant ces retraits)
            dans = sous[nd.rang[sous] * dr <= l_avant[nd.ech[sous]] + 1e-9]
            if r["cas"] == 0:
                r["noeuds_retires"] = int(len(dans))
                if len(dans):
                    raise SystemExit(f"{seg} : cas 0 {r['entree']} retire {len(dans)} nœuds — arrêt (§ 2.7)")
                continue
            for i in dans.tolist():
                par_noeud.setdefault(i, []).append(r["entree"])
            entrees.append({"entree": r["entree"], "paire": r["paire"], "pose_modele": r["pose_modele"],
                            "noeuds": [[int(nd.ech[i]), int(nd.rang[i])] for i in dans.tolist()],
                            "echantillons": sorted({int(nd.ech[i]) for i in dans.tolist()}),
                            "zones": sorted({zone_main(meta["noms_pieces"][int(z["piece"][nd.ech[i]])]) for i in dans.tolist()}),
                            "statut": ce.POCHE_TABLE})
        avant_table = longueur_libre(nd, s_n, seuil, retires)[0]
        if par_noeud:
            retires[np.array(sorted(par_noeud), dtype=np.int64)] = True
        l_pub, _, cause_pub = longueur_libre(nd, s_n, seuil, retires)
        for e in bouge.tolist() if poches else []:
            l_pub[e] = 0.0
        prudence = ([ce.PRUDENCE_POCHES] if poches else []) + ([ce.PRUDENCE_TABLE] if par_noeud else [])
        P, Nn, piece = z["P"], z["N"], z["piece"]
        zones = [zone_main(meta["noms_pieces"][int(i)]) for i in piece]
        par_zone = {}
        for zz, l in zip(zones, l_pub.tolist()):
            par_zone.setdefault(zz, []).append(l)
        out[seg] = {
            "methode": "échantillonnage de surface (FR3DV2-26)", "pas_peau_cm": meta["pas_peau_cm"],
            "pas_radial_cm": dr, "marge_cm": ce.marge(), "seuil_cm": seuil, "plafond_cm": plaf, **commun,
            "causes": causes,
            "echantillons": len(P), "noeuds_radiaux": int(len(nd.ech)), "paires": meta["paires"],
            "niveaux": niveaux, "convergence": conv, "niveau_retenu": n_der, "statut": statut,
            "prudence_appliquee": " + ".join(prudence) if prudence else "aucune",
            "poches": poches,
            "poses_hors_balayage": {"entrees": entrees,
                                    "noeuds_retires": [{"noeud": [int(nd.ech[i]), int(nd.rang[i])], "entrees": v,
                                                        "zone": zones[int(nd.ech[i])]} for i, v in sorted(par_noeud.items())],
                                    "par_plusieurs_poses": sum(1 for v in par_noeud.values() if len(v) > 1)},
            "classement_table": [{k: r.get(k) for k in ("entree", "segment", "voisin", "paire", "cas", "decision",
                                                         "admissible", "dans_le_domaine_balaye", "penetration_min_cm",
                                                         "noeuds_retires", "pose_modele")} for r in meta["classement"]],
            "volume_publie_cm3": round(float(l_pub.sum()) * meta["pas_peau_cm"] ** 2, 3),
            "l_par_zone": {k: {"n": len(v), "min_cm": round(min(v), 3), "moyen_cm": round(float(np.mean(v)), 3),
                               "max_cm": round(max(v), 3)} for k, v in sorted(par_zone.items())},
            "peau": {"P": np.round(P, 3).tolist(), "N": np.round(Nn, 3).tolist(), "piece": piece.tolist(),
                     "pieces": meta["noms_pieces"], "l_dernier_cm": l_n.tolist(), "l_avant_table_cm": avant_table.tolist(),
                     "l_cm": l_pub.tolist(), "cause": [str(c) for c in cause_pub.tolist()]},
        }
    if stops:
        # règle d'arrêt (§ 2.5) : rien n'est publié dans l'artefact ; les chiffres bruts vont à part
        f = RACINE / RS["artefact_arret"]
        f.write_text(json.dumps({"ticket": "FR3DV2-26", "regle_surface": RS, "arretes": stops,
                                 "publies_ailleurs_non": sorted(out)}, ensure_ascii=False, indent=1, default=float),
                     encoding="utf-8")
        for seg, e in stops.items():
            print(seg, "ARRÊT", [(p["pas"], p["volume_ecart_relatif"], p["l_variation_max_cm"], p["champ_p99_cm"])
                                 for p in e["convergence"]], [n["volume_cm3"] for n in e["niveaux"]])
            for c in e["causes"]:
                print("   ", c)
            for k, v in e["marge_observee_table"].items():
                print("   table", k[:90], v)
        return
    art = json.loads(Path(chemin_artefact).read_text(encoding="utf-8"))
    art["segments_surfaciques"] = out
    art["regle_surface"] = {k: v for k, v in RS.items()}
    ce.tamponner(art, ce.PRODUCTEUR_SURFACIQUE)   # FR3DV2-30 : paramètres de charnière de B5 de cette passe
    Path(chemin_artefact).write_text(json.dumps(art, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    for seg, e in out.items():
        print(seg, e["statut"], e["prudence_appliquee"], e["volume_publie_cm3"], e["convergence"], len(e["poches"]),
              [(x["entree"][:60], len(x["noeuds"])) for x in e["poses_hors_balayage"]["entrees"]])


def mode_surface(a):
    """§ 2.9 : surface de peau de chaque segment (et le plancher qui en découle), AVANT tout chiffre d'enveloppe. Ne lit
    ni le cache, ni les poses, ni la silhouette : la géométrie B5 seule."""
    from fr3d.blender import enveloppes as env
    sc = env.site_scene(a)
    out = {}
    for seg in RS["segments"]:
        pas = RS["pas_peau_cm"][seg]
        P, _, _, _, info = echantillons(sc["sites"][seg], pas, np.random.default_rng(RS["graine"]))
        out[seg] = {**info, "pas_peau_cm": pas, "echantillons": int(len(P)),
                    "plancher_volume_cm3": round(ce.plancher_volume(info["surface_cm2"], pas), 4)}
    Path(a.sortie).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    journal(f"surfaces : {out}")


def main():
    a = arguments()
    if a.surface:
        mode_surface(a)
    elif a.assembler:
        assembler(a.assembler, a.artefact)
    else:
        calcul_segment(a)


if __name__ == "__main__":
    main()

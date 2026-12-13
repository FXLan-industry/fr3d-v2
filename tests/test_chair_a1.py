"""FR3DV2-39 A1 : solveur ARAP de surface, découpe des volets, jacobien des triangles (numpy, sans Blender)."""
import math

import numpy as np

from fr3d.checks import chair_a1 as a1


def grille(n=12, m=8, h=0.25):
    xs, ys = np.meshgrid(np.arange(n) * h, np.arange(m) * h, indexing="ij")
    V = np.stack([xs.ravel(), ys.ravel(), np.zeros(n * m)], 1)
    T = []
    for i in range(n - 1):
        for j in range(m - 1):
            a, b, c, d = i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1
            T += [(a, b, c), (a, c, d)]
    return V, np.array(T)


def rot_z(t):
    c, s = math.cos(t), math.sin(t)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])


def test_repos_point_fixe():
    V, T = grille()
    libre = (V[:, 0] > 0.6) & (V[:, 0] < 2.0)
    s = a1.ARAP(V, T, libre)
    R = s.rotations(V)
    assert np.allclose(R, np.eye(3), atol=1e-12)
    Y = s.pas_global(V, R)
    assert np.abs(Y - V).max() < 1e-10
    assert s.energie(Y, R) < 1e-20


def test_mouvement_rigide_reproduit():
    V, T = grille()
    libre = (V[:, 0] > 0.6) & (V[:, 0] < 2.0)
    s = a1.ARAP(V, T, libre)
    Rg = rot_z(0.7)
    X = V @ Rg.T + np.array([1.0, -2.0, 0.5])
    X0 = X.copy()
    X[libre] = V[libre] @ rot_z(0.5).T + np.array([1.0, -2.0, 0.5])   # état initial faux (20° de moins)
    for _ in range(400):
        X = s.pas_global(X, s.rotations(X))
    assert np.abs(X - X0).max() < 1e-6
    d = a1.det_triangles(X, V, T, np.tile(Rg, (len(T), 1, 1)))
    assert np.allclose(d, 1.0, atol=1e-6)


def test_det_signe_d_un_retournement():
    V, T = grille(3, 3)
    X = V.copy()
    X[:, 1] *= -1                                       # miroir : tous les triangles retournés
    d = a1.det_triangles(X, V, T, np.tile(np.eye(3), (len(T), 1, 1)))
    assert np.all(d < 0)


def test_decoupe_volets():
    V, T = grille(8, 6)
    # w croît avec x : bande au milieu, secteur 10 partout
    w = np.clip((V[:, 0] - 0.5) / 1.0, 0, 1)
    sect = np.full(len(V), 10)
    c = a1.decouper_volets(T, w, sect)
    assert len(c["paires"]) > 0
    # aucun triangle du volet B n'utilise un sommet de la ligne de coupe d'origine
    ligne = set(c["paires"][:, 0].tolist())
    tb = c["T"][c["tri_volet"] == 1]
    assert not (set(tb.ravel().tolist()) & ligne)
    # les copies sont confondues au repos et la fente refermée a 2 triangles par arête de coupe
    Vd = V[c["orig"]]
    assert np.allclose(Vd[c["paires"][:, 0]], Vd[c["paires"][:, 1]])
    assert len(c["pont"]) == 2 * len(c["aretes_coupe"]) > 0
    # hors des secteurs coupés : rien n'est coupé
    c2 = a1.decouper_volets(T, w, np.full(len(V), 13))
    assert len(c2["paires"]) == 0 and np.array_equal(c2["T"], T)


def test_coupe_separe_aussi_les_triangles_rigides():
    """Bande plus étroite qu'un triangle : w saute de 0 à 1 (aucun sommet libre ou presque). Aucun sommet ne doit être
    partagé entre un triangle du côté A et un triangle du côté B, rigide ou non (défaut de l'essai 3)."""
    V, T = grille(8, 6)
    w = np.where(V[:, 0] < 0.8, 0.0, 1.0)
    w[(V[:, 0] > 0.7) & (V[:, 0] < 0.8)] = 0.4          # une seule colonne dans la bande
    c = a1.decouper_volets(T, w, np.full(len(V), 11))
    TA = c["T"][c["tri_volet"] == 0]
    autres = c["T"][c["tri_volet"] != 0]                  # côté B, rigide compris (tout est dans le secteur 11)
    assert len(np.intersect1d(TA, autres)) == 0
    assert len(c["paires"]) > 0


def test_libres_ancres_ilot_sans_ancre():
    V, T = grille(4, 4)
    n = len(V)
    # un îlot : un triangle isolé, tout libre ; un sommet hors de tout triangle
    V2 = np.concatenate([V, [[10, 0, 0], [11, 0, 0], [10, 1, 0], [20, 0, 0]]])
    T2 = np.concatenate([T, [[n, n + 1, n + 2]]])
    libre = np.zeros(len(V2), bool)
    libre[[5, 6, n, n + 1, n + 2, n + 3]] = True
    ok, ex = a1.libres_ancres(len(V2), T2, libre)
    assert ok[5] and ok[6] and not ok[n:].any()
    assert ex == {"hors_triangles": 1, "ilots_sans_ancre": 3}
    s = a1.ARAP(V2, T2, ok)                             # le système n'est plus singulier
    assert np.isfinite(s.Linv).all()


def test_libres_de_base_volets():
    w = np.array([0.0, 0.3, 1.0, 1.0, 0.0, 0.0])
    volet = np.array([0, 0, 0, -1, 1, -1])
    assert a1.libres_de_base(w, volet).tolist() == [False, True, True, False, True, False]


def test_glissement_ouverture():
    V, T = grille(8, 6)
    w = np.clip((V[:, 0] - 0.5) / 1.0, 0, 1)
    c = a1.decouper_volets(T, w, np.full(len(V), 10))
    X = V[c["orig"]].copy()
    X[c["volet"] == 1] += np.array([0.3, 0.0, 0.0])    # le volet B s'éloigne de A de 0,3 cm (sens +x : de A vers B)
    m0 = np.tile([1.0, 0, 0], (len(c["paires"]), 1))
    g = a1.glissement(X, c["T"], c["paires"], c["tri_volet"], m0, np.eye(3))
    assert np.allclose(np.abs(g["s"]), 0.3, atol=1e-9)


# ------------------------------------------------------------------------------------------------ bord progressif
def test_kappa_rampe_bornes():
    h = 0.25
    k = a1.kappa_rampe(np.array([0.0, 0.001, h / 2, h * 0.999, h, 2 * h]), h)
    assert math.isclose(k[0], ((1 - a1.T_MIN_RAMPE) / a1.T_MIN_RAMPE) ** 2)   # plancher : raideur finie
    assert k[0] == k[1]
    assert math.isclose(k[2], 1.0)                                            # κ(½) = 1
    assert 0 < k[3] < 1e-5 and k[4] == 0 and k[5] == 0
    assert np.all(np.diff(k[:5]) <= 0)                                        # décroissante


def test_distance_courbe_droite_et_pente():
    # courbe λ = 1 (constante) : distance = |λ − 1|
    bornes = np.ones(16)
    d = a1.distance_courbe(np.array([0.0, 1.5, 1.0]), np.array([0.3, 2.0, 4.0]), np.full(3, 5.0), bornes)
    # résolution : la courbe est échantillonnée tous les PAS_COURBE_DEG (0,1° : 0,0044 cm de demi-pas à ρ = 5 cm)
    tol = 5.0 * math.radians(a1.PAS_COURBE_DEG) / 2 + 1e-6
    assert np.allclose(d, [1.0, 0.5, 0.0], atol=tol)
    # courbe en pente (flanc presque axial) : la distance géométrique est plus courte que l'écart en λ
    b2 = np.zeros(16)
    b2[1] = 4.0
    d2 = a1.distance_courbe(np.array([0.0]), np.array([math.radians(11.25)]), np.array([5.0]), b2)
    assert d2[0] < 2.0 - 1e-3


def test_rampe_reference_exacte_et_tire_vers_la_cible():
    V, T = grille()
    libre = (V[:, 0] > 0.6) & (V[:, 0] < 2.0)
    kap = np.where(libre, a1.kappa_rampe(np.abs(V[:, 0] - 0.75), 0.5), 0.0)
    s = a1.ARAP(V, T, libre, kappa=kap)
    R = s.rotations(V)
    Y = s.pas_global(V, R, cible=V)                  # à la référence, la cible est le repos : point fixe exact
    assert np.abs(Y - V).max() < 1e-10
    try:
        s.pas_global(V, R)
        raise AssertionError("la cible doit être obligatoire avec une rampe")
    except ValueError:
        pass
    # cible décalée : les sommets à forte raideur la suivent presque, ceux hors de la rampe beaucoup moins
    Y = s.pas_global(V, R, cible=V + np.array([0, 0, 0.1]))
    fort = libre & (kap > 50)
    loin = libre & (kap == 0)
    assert fort.any() and loin.any()
    assert (Y[fort, 2] > 0.09).all()
    assert Y[loin, 2].max() < Y[fort, 2].min()


def test_rampe_bord_cote_du_volet():
    lam = np.array([0.1, 0.9, 0.5, 0.5])
    volet = np.array([-1, -1, 0, 1])
    r = a1.rampe_bord(lam, np.zeros(4), np.full(4, 5.0), np.zeros(16), np.ones(16), volet, np.ones(4, bool), 0.25)
    assert r["cote"].tolist() == [0, 1, 0, 1]        # le plus proche, ou le côté du volet
    assert np.allclose(r["delta"], [0.1, 0.1, 0.5, 0.5])
    assert r["kappa"][0] > 0 and r["kappa"][2] == 0

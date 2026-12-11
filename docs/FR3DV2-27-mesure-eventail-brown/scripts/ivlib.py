"""Pure-Python helpers (no numpy) to read Brown carpal database .iv meshes
(VRML1 / Open Inventor ASCII, Geomagic export, mm, CT space) and do small linear algebra.
"""
import re, math, hashlib

NUM = re.compile(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?")


def read_iv(path):
    txt = open(path, encoding="latin-1").read()
    i = txt.index("point")
    a = txt.index("[", i); b = txt.index("]", a)
    v = [float(x) for x in NUM.findall(txt[a + 1:b])]
    pts = [tuple(v[k:k + 3]) for k in range(0, len(v), 3)]
    tri = []
    j = txt.find("coordIndex", b)
    if j >= 0:
        a2 = txt.index("[", j); b2 = txt.index("]", a2)
        cur = []
        for s in re.findall(r"-?\d+", txt[a2 + 1:b2]):
            k = int(s)
            if k == -1:
                if len(cur) == 3: tri.append(tuple(cur))
                cur = []
            else:
                cur.append(k)
    return pts, tri


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


# --- vectors
def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def mul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a): return math.sqrt(dot(a, a))
def unit(a):
    n = norm(a); return (a[0] / n, a[1] / n, a[2] / n)


def mean(pts):
    n = len(pts)
    return (sum(p[0] for p in pts) / n, sum(p[1] for p in pts) / n, sum(p[2] for p in pts) / n)


def cov(pts, c):
    m = [[0.0] * 3 for _ in range(3)]
    for p in pts:
        d = (p[0] - c[0], p[1] - c[1], p[2] - c[2])
        for i in range(3):
            for j in range(i, 3):
                m[i][j] += d[i] * d[j]
    n = len(pts)
    for i in range(3):
        for j in range(i, 3):
            m[i][j] /= n; m[j][i] = m[i][j]
    return m


def eig_sym3(a):
    """Jacobi eigen-decomposition of a symmetric 3x3. Returns (values, vectors as columns list), sorted desc."""
    a = [row[:] for row in a]
    v = [[1.0 if i == j else 0.0 for j in range(3)] for i in range(3)]
    for _ in range(100):
        off = max(abs(a[0][1]), abs(a[0][2]), abs(a[1][2]))
        if off < 1e-14: break
        for p, q in ((0, 1), (0, 2), (1, 2)):
            if abs(a[p][q]) < 1e-18: continue
            th = (a[q][q] - a[p][p]) / (2 * a[p][q])
            t = (1 if th >= 0 else -1) / (abs(th) + math.sqrt(th * th + 1))
            c = 1 / math.sqrt(t * t + 1); s = t * c
            for k in range(3):
                akp, akq = a[k][p], a[k][q]
                a[k][p] = c * akp - s * akq; a[k][q] = s * akp + c * akq
            for k in range(3):
                apk, aqk = a[p][k], a[q][k]
                a[p][k] = c * apk - s * aqk; a[q][k] = s * apk + c * aqk
            for k in range(3):
                vkp, vkq = v[k][p], v[k][q]
                v[k][p] = c * vkp - s * vkq; v[k][q] = s * vkp + c * vkq
    vals = [a[i][i] for i in range(3)]
    order = sorted(range(3), key=lambda i: -vals[i])
    return [vals[i] for i in order], [(v[0][i], v[1][i], v[2][i]) for i in order]


def pca(pts):
    c = mean(pts)
    vals, vecs = eig_sym3(cov(pts, c))
    return c, vals, vecs


def extent(pts, c, axis):
    s = [dot(sub(p, c), axis) for p in pts]
    return min(s), max(s)


def tri_area_centroid(pts, tri):
    """Surface-weighted centroid and area (more robust than vertex mean on non-uniform meshes)."""
    A = 0.0; C = (0.0, 0.0, 0.0)
    for i, j, k in tri:
        a, b, c = pts[i], pts[j], pts[k]
        ar = 0.5 * norm(cross(sub(b, a), sub(c, a)))
        A += ar; C = add(C, mul(add(add(a, b), c), ar / 3))
    return mul(C, 1 / A), A


def boundary_edges(tri):
    """Edges used by exactly one triangle: an open (truncated) mesh has some, a closed bone has none."""
    cnt = {}
    for t in tri:
        for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            k = (min(e), max(e)); cnt[k] = cnt.get(k, 0) + 1
    return [k for k, n in cnt.items() if n == 1]

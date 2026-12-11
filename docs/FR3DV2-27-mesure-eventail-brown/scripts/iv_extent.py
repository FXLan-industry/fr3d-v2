"""Per bone: vertex/face count, extent along principal axes (mm), open-boundary edges, sha256.
Usage: python -I iv_extent.py <dir_with_iv_files> [...]
"""
import sys, os, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ivlib import read_iv, pca, extent, boundary_edges, sha256

for d in sys.argv[1:]:
    for f in sorted(glob.glob(os.path.join(d, "*.iv"))):
        p, t = read_iv(f)
        c, vals, vecs = pca(p)
        sp = [extent(p, c, a) for a in vecs]
        be = boundary_edges(t)
        print(f"{os.path.basename(f):22s} nv={len(p):6d} nf={len(t):6d} "
              f"extent_mm={sp[0][1]-sp[0][0]:6.1f} {sp[1][1]-sp[1][0]:6.1f} {sp[2][1]-sp[2][0]:6.1f} "
              f"open_edges={len(be):5d} sha256={sha256(f)}")

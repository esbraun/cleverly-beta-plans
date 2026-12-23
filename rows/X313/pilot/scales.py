"""Redraw each pilot data set and save what puts an arm's residual part on the curve's scale.

For every (file, rep): the treated share of the weight and the weighted mean outcome.
  PYTHONPATH=. .venv/bin/python scales.py OUT.pkl FILE.pkl ...
"""
import os, sys, pickle; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zlib, numpy as np
def one(f):
    parts = os.path.basename(f)[:-4]; reps = sorted({x["rep"] for x in pickle.load(open(f, "rb"))["rows"]}); out = {}
    if parts.startswith("fresh"):
        import fresh as m; law = parts.split("-")[1]; tag = m.TAG[law]
        def get(rep):
            d = m.draw(law, np.random.default_rng([3131, tag, rep + 1])); return d["A"].to_numpy(), d["Y"].to_numpy(), d["w"].to_numpy() if "w" in d else np.ones(len(d))
    elif parts.startswith("few"):
        from tests.studies import few_cluster_point_laws as L; _, law, J = parts.split("-")[:3]
        def get(rep):
            d = L.draw(law, int(J), zlib.crc32(f"x313-{law}-{J}-{rep}".encode())); return d["A"].to_numpy(), d["Y"].to_numpy(), np.ones(len(d))
    else:
        from tests.studies import sparse_arm_support as s, sparse_arm_support_laws as L; cell = parts.split("-")[1]
        law = dict(s._weighted(0.15, 0.7, 1.0), wclust=True, J=60, M=20) if cell == "W_heavy_cl" else s.BY_NAME[cell].law
        def get(rep):
            d, _ = L.draw(law, np.random.default_rng([313, zlib.crc32(cell.encode()), rep])); return d["A"].to_numpy(), d["Y"].to_numpy(), d["w"].to_numpy() if "w" in d else np.ones(len(d))
    for rep in reps:
        a, y, w = (np.asarray(v, float) for v in get(rep)); out[rep] = (float((w * (a == 1)).sum() / w.sum()), float((w * y).sum() / w.sum()))
    return os.path.basename(f), out
if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(4) as p: res = dict(p.map(one, sys.argv[2:], chunksize=1))
    pickle.dump(res, open(sys.argv[1], "wb")); print(len(res), "files")

"""Fixed-point passes of the rev 3 reading on cached learned fits and exact masses, both end rules."""
import json, sys, glob
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import rread, laws, grids4, pkgmass
from cleverly.learners.density import default_density_bins
out = {}
def rowpasses(p, e, occ, end):
    # passes needed per row: run in blocks of rows, record the max per block of 1 row is too slow; use 64-row blocks
    res = []
    for s in range(0, p.shape[0], 64):
        K = rread.knots(p[s:s + 64], e, occ, end=end, iters=1000)
        res.append(K["passes"])
    return np.array(res)
for pat in ("hgb_G_2000_*_v4.npz", "pooled_G_2000_*_v4.npz", "sl_*_2000_0_v4.npz"):
    for end in ("second", "nearest"):
        P = []
        for f in sorted(glob.glob(f"/tmp/claude-0/fix9-plan/cache/{pat}"))[:10]:
            z = np.load(f); occ = np.histogram(z["a"], z["e"])[0] > 0
            P.append(rowpasses(z["p"], z["e"], occ, end))
        P = np.concatenate(P)
        out[f"{pat}|{end}"] = dict(median_block_max=int(np.median(P)), max=int(P.max()), over200=int((P > 200).sum()), blocks=int(P.size))
for law in "GCS":
    for n in (2000, 20000):
        f = laws.draw(law, n, 5150 * n + {"G": 0, "T": 1, "C": 2, "S": 3}[law] * 100000)
        w1, w2, a = (f[k].to_numpy(float) for k in ("W1", "W2", "A"))
        e = grids4.gap_edges(a, default_density_bins(n)); occ = np.histogram(a, e)[0] > 0
        pp = pkgmass.through_package(laws.bin_probs(law, e, laws.c_of(w1, w2)))
        for end in ("second", "nearest"):
            K = rread.knots(pp, e, occ, end=end, iters=1000)
            out[f"exact_{law}_{n}|{end}"] = int(K["passes"])
print(json.dumps(out))

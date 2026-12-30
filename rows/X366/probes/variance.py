"""T5 before the build: variance ratio with and without the weightless rows, and the record of the skipped update."""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
from oracle import *
from oracle import base, lab, z, keep
n, k = len(z), int(keep.sum()); f = (n/(n-1))/(k/(k-1))
for kw in [dict(estimands=(a,)) for a in ("ate","att","atc","par","ey_obs")]+[msm(additive=True)]:
    a = frozen(z, lab, targeting_scheme="fold", **kw); b = frozen(z[keep].reset_index(drop=True), lab[keep], targeting_scheme="fold", **kw)
    for m in a.estimates:
        x, y = a.estimates[m], b.estimates[m]
        print(m, f"dpsi {x.psi-y.psi:.1e} variance ratio / factor - 1 = {x.variance/y.variance/f-1:.1e}", x.inference == y.inference)
    for g, fl in a.fluctuations.items():
        r = getattr(fl, "fold_fluctuations", None) or getattr(fl, "folds", None)
        if r: print("  ", g, "fold 1:", [(q.epsilon.tolist(), q.converged, q.n_iter) for q in r if lab[q.index[0]] == 1], "fold 0:", r[0].epsilon.tolist())

"""X151-F5: what the propensity learner returns on the sparse arm's rows (mix laws).

Per draw: logistic regression (sklearn default C=1, and unpenalised) on [W0..W5, v], fitted
in-sample and 10-fold out-of-fold. Reports mean g_n on low-cluster rows, on low-cluster treated
rows, and the ratio sum_{low treated} 1/g_n^2 / sum_{low treated} 1/g0^2 (the weight part of the
residual second moment)."""
import os, sys, zlib
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ.setdefault(v, "1")
import numpy as np
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X151/fixes/F1/d2")
import d2, cells as C
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import KFold
cell = sys.argv[1]; R = int(sys.argv[2])
c = [x for x in C.build_cells() if x["name"] == cell][0]
hi, lo = (C.MIX if c["law"] == "mix6" else C.MIX30)[1:]
out = {k: [] for k in ("C1_in", "C1_oof", "none_in", "none_oof")}
for rep in range(R):
    rng = np.random.default_rng(np.random.SeedSequence([zlib.crc32(("gp:" + cell).encode()), rep]))
    d, cov, cl, w = d2.point_draw(c, rng)
    X = d[cov].to_numpy(); A = d["A"].to_numpy(); v = d["v"].to_numpy() > 0.5
    g0 = np.where(v, hi, lo); lt = (A == 1) & ~v
    for name, kw in (("C1", {}), ("none", {"C": np.inf})):
        m = LogisticRegression(max_iter=2000, **kw).fit(X, A); gi = m.predict_proba(X)[:, 1]
        go = np.empty(len(A))
        for tr, te in KFold(10, shuffle=True, random_state=rep).split(X):
            go[te] = LogisticRegression(max_iter=2000, **kw).fit(X[tr], A[tr]).predict_proba(X[te])[:, 1]
        for tag, g in (("in", gi), ("oof", go)):
            gc = np.clip(g, 0.0147, 1 - 0.0147)
            out[f"{name}_{tag}"].append((g[~v].mean(), g[lt].mean(), np.sum(1 / gc[lt]**2) / np.sum(1 / g0[lt]**2),
                                         np.sum(1 / g[lt]**2) / np.sum(1 / g0[lt]**2), (gc[lt] == 0.0147).mean(),
                                         lt.sum() / (~v).sum()))
print(f"{cell} R={R}; true g low = {lo}")
print("fit       mean g_n(low)  mean g_n(low treated)  E ratio 1/g^2 clipped  unclipped  share clipped  obs rate")
for k, a in out.items():
    a = np.array(a); print(f"{k:9s} {a[:,0].mean():.5f}       {a[:,1].mean():.5f}               {a[:,2].mean():.3f}               {a[:,3].mean():.3f}     {a[:,4].mean():.3f}    {a[:,5].mean():.5f}")

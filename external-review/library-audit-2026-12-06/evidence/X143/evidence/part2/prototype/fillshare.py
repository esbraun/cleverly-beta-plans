import pickle, warnings, time, numpy as np
warnings.simplefilter("ignore")
R = "/tmp/claude-0/-home-user/5b2ac308-9873-57f8-a3ad-b2d9ab73ba19/scratchpad/rev2/"
res = pickle.load(open(R + "res20000.pkl", "rb"))
from cleverly.sensitivity import balance_time as bt
exps, _ = bt.longitudinal_exposures(res.data, res.mechanism, tuple(res.config.g_bounds), feedback=True)
T = 5; tc = tb = 0.0
for e in exps:
    cols = [np.tile(c, T) for _, _, c in e.covariates]; n = cols[0].size
    t = time.time(); M = np.empty((n, len(cols)))
    for j, c in enumerate(cols): M[:, j] = c
    np.isfinite(M).all(axis=0); tc += time.time() - t; del M
    t = time.time(); M = np.empty((n, len(cols)))
    for r in range(0, n, 4096):
        blk = M[r:r + 4096]
        for j, c in enumerate(cols): blk[:, j] = c[r:r + 4096]
    np.isfinite(M).all(axis=0); tb += time.time() - t; del M
print("exposures", len(exps), "columns", [len(e.covariates) for e in exps], "column fill", round(tc, 2), "row-blocked", round(tb, 2))

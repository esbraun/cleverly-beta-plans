import numpy as np, sys
from tests.studies import continuous_survival_concrete as p
from tests.studies import continuous_survival_law as law
times = np.array(law.TIMES)
res = []
for seed in range(int(sys.argv[1])):
    f = law.sample(int(sys.argv[2]), 5000 + seed)
    X = f[["Z", *law.BASELINE]].to_numpy(float); t = f["time"].to_numpy(float); e = f["event"].to_numpy()
    grid = np.unique(np.concatenate([t[t <= times[-1]], times]))
    models = [p.ConcreteCoxHazard(sys.argv[3]).fit(X, t, (e == j).astype(float)) for j in (1, 2)]
    row = []
    for a in (1, 0):
        Xa = X.copy(); Xa[:, 0] = a
        dl = np.stack([np.diff(m.cumulative_hazard(Xa, grid), axis=1, prepend=0.0) for m in models])  # (2,n,M)
        tot = dl.sum(0)
        S_pl = np.cumprod(1 - tot, axis=1); S_pl_b = np.concatenate([np.ones((len(f),1)), S_pl[:, :-1]], 1)
        S_ex = np.exp(-np.cumsum(tot, axis=1))
        idx = [np.searchsorted(grid, tk) for tk in times]
        for j in range(2):
            FA = np.cumsum(S_pl_b * dl[j], 1)[:, idx].mean(0)   # cleverly
            FB = np.cumsum(S_ex * dl[j], 1)[:, idx].mean(0)     # concrete
            FC = np.cumsum(np.concatenate([np.ones((len(f),1)), S_ex[:, :-1]],1) * dl[j], 1)[:, idx].mean(0)  # exp, before
            row.append(np.stack([FB - FA, FC - FA, FB - FC]))
    res.append(np.stack(row))  # (4 arm-cause, 3 diffs, 3 times)
res = np.array(res)
print("n", sys.argv[2], sys.argv[3])
print("max |concrete - cleverly| over draws, per (arm,cause) x time:\n", np.abs(res[:, :, 0, :]).max(0).round(5))
print("exp-vs-PL alone:\n", np.abs(res[:, :, 1, :]).max(0).round(5))
print("after-vs-before alone:\n", np.abs(res[:, :, 2, :]).max(0).round(5))
print("mean signed total:\n", res[:, :, 0, :].mean(0).round(5))

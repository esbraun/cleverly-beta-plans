import numpy as np, warnings
from tests.studies import continuous_survival_concrete as p
from tests.studies import continuous_survival_law as law
times = np.array(law.TIMES)
f = law.sample(1000, 5000)
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    res = p.fit(f, "parity")
X = f[["Z", *law.BASELINE]].to_numpy(float); t = f["time"].to_numpy(float); e = f["event"].to_numpy()
grid = np.unique(np.concatenate([t[t <= times[-1]], times]))
models = [p.ConcreteCoxHazard("interaction").fit(X, t, (e == j).astype(float)) for j in (1, 2)]
for a, arm in ((1, "treated"), (0, "control")):
    Xa = X.copy(); Xa[:, 0] = a
    dl = np.stack([np.diff(m.cumulative_hazard(Xa, grid), axis=1, prepend=0.0) for m in models])
    tot = dl.sum(0)
    S_pl = np.cumprod(1 - tot, axis=1); S_b = np.concatenate([np.ones((len(f),1)), S_pl[:, :-1]], 1)
    S_ex = np.exp(-np.cumsum(tot, axis=1))
    idx = [np.searchsorted(grid, tk) for tk in times]
    for j in range(2):
        FA = np.cumsum(S_b * dl[j], 1)[:, idx].mean(0); FB = np.cumsum(S_ex * dl[j], 1)[:, idx].mean(0)
        for k, tk in enumerate(times):
            name = law.level_name(arm, law.CAUSES[j+1], tk)
            print(name, "cleverly_init", round(res.initial_estimates[name], 6), "emulA", round(FA[k], 6), "emulB(concrete)", round(FB[k], 6), "final", round(res[name].psi, 6))
print("steps", res.record.steps)

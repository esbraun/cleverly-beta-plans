import sys, numpy as np
from scipy.stats import t as tdist
from balpilot import gen, moments, oof_ratio
mode, reps, n, base = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
rej = 0; rej_row = 0
for s in range(reps):
    r = np.random.default_rng(base + s)
    clustered = mode.startswith("C")
    X, A, mu, v, cl = gen(n, clustered, r)
    if mode in ("D", "C"):
        ratio = np.exp(0.5*(A - mu)/v - 0.125/v)
    else:
        W, B = X[:, :4], X[:, 4]; full = np.column_stack([W, B, W[:, 2]*B])
        F = {"ok": full, "mis": np.delete(full, 1, axis=1), "int": full[:, :5]}[mode]
        ratio = oof_ratio(A, A + 0.5, F, r)
    phi = moments(ratio, A, A + 0.5, X, [0, 0, 0, 0, 1] + ([0] if clustered else []))
    nn, m = phi.shape; c = phi - phi.mean(0)
    def zmax(u):
        k = u.shape[0]; se = np.sqrt((u**2).sum(0)*k/(k - 1))/nn
        return np.abs(phi.mean(0)/se).max(), k
    if clustered:
        G = cl.max() + 1; u = np.zeros((G, m)); np.add.at(u, cl, c)
        z, k = zmax(u); rej += z > tdist.ppf(1 - 0.025/m, k - 1)
        z, k = zmax(c); rej_row += z > tdist.ppf(1 - 0.025/m, k - 1)
    else:
        z, k = zmax(c); rej += z > tdist.ppf(1 - 0.025/m, k - 1)
print(mode, n, reps, rej, round(rej/reps, 4), "row-sandwich:", rej_row, round(rej_row/reps, 4), flush=True)

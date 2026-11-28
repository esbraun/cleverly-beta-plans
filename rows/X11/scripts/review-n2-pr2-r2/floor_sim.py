"""Coverage of the fold-norm scale's one-sided limit nu_bar_hat + z se >= nu_bar, binary
contrast, g = 0.5 (score 4 on disagreeing rows), V folds, using fold_norm_scale itself."""
import numpy as np
from cleverly.sensitivity._rule_bound import fold_norm_scale
rng = np.random.default_rng(0)
V, z = 5, 1.6448536
def run(n_v, s, reps=4000, g_lo=False):
    n = V * n_v
    tests = [np.arange(v * n_v, (v + 1) * n_v) for v in range(V)]
    w = np.ones(n)
    cover = refused = 0; ses = []
    for _ in range(reps):
        scores = []
        for v in range(V):
            phi = np.zeros(n)
            dis = rng.random(n_v) < s
            if g_lo:
                g1 = rng.uniform(0.1, 0.9, n_v); a = rng.random(n_v) < g1
                ga = np.where(a, g1, 1 - g1)
                sc = 2 * (1 / g1 + 1 / (1 - g1)) - 1 / ga**2
            else:
                sc = np.full(n_v, 4.0)
            phi[tests[v]] = np.where(dis, sc, 0.0)
            scores.append(phi)
        nb, curve, nu2 = fold_norm_scale(scores, tests, w, (1 / V,) * V, False)
        if nb == 0.0:
            refused += 1; continue
        se = np.sqrt(np.sum(curve**2)) / n
        ses.append(se)
        cover += nb + z * se >= truth(s, g_lo)
    kept = reps - refused
    return refused / reps, (cover / kept if kept else np.nan), (np.median(ses) * np.sqrt(n) if ses else np.nan)
def truth(s, g_lo):
    if not g_lo: return np.sqrt(4 * s)
    g = np.random.default_rng(1).uniform(0.1, 0.9, 2_000_000)
    return np.sqrt(s * np.mean(1 / g + 1 / (1 - g)))
print("n_v   share   E[count]  nu^2    refused  coverage(nominal .95)  sqrt(n)*se")
for n_v in (80, 400, 5000, 100000):
    for s in (0.001, 0.0024, 0.005, 0.02, 0.1):
        reps = 1000 if n_v >= 5000 else 4000
        r, c, se = run(n_v, s, reps)
        print(f"{n_v:6d} {s:7.4f} {n_v*s:9.1f} {4*s:7.4f}  {r:6.3f}   {c:6.3f}               {se:6.3f}")
print("variable g in (0.1,0.9):")
for n_v, s in ((80, 0.02), (80, 0.05), (400, 0.01)):
    print(n_v, s, run(n_v, s, 3000, True))

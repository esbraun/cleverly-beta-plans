"""Independent recomputation of the Part C pilot's verdict figures (pilot review C).

Run from a cleverly-tmle checkout of 37ef18498 with its venv:
    python recompute.py <checkpoint dir> <pilot-replicates.csv>
Counts come from the CSV; rho and per-data-set SEs from the pickled checkpoints.
Separation figures use a fresh implementation of Clopper-Pearson detection, with and
without the 172-of-200 floor.
"""
import glob, gzip, pickle, sys
import numpy as np, pandas as pd
from scipy import stats

ck, csv = sys.argv[1], sys.argv[2]
d = pd.read_csv(csv)
print(d.groupby("cell").rejected.agg(["sum", "size"]).to_string())

def cp(k, n):
    lo = 0 if k == 0 else stats.beta.ppf(0.025, k, n - k + 1)
    hi = 1 if k == n else stats.beta.ppf(0.975, k + 1, n - k)
    return lo, hi

N = 200; ks = np.arange(N + 1)
lo = np.array([cp(k, N)[0] for k in ks]); hi = np.array([cp(k, N)[1] for k in ks])
T = (lo[None, :] > hi[:, None]).astype(float)

def pp(f, v, floor=None, draws=40000, seed=1):
    rng = np.random.default_rng(seed)
    pf = rng.beta(f[0] + .5, f[1] - f[0] + .5, draws); pv = rng.beta(v[0] + .5, v[1] - v[0] + .5, draws)
    fm = stats.binom.pmf(ks[None, :], N, pf[:, None]); vm = stats.binom.pmf(ks[None, :], N, pv[:, None])
    TT = T * (ks[None, :] >= floor) if floor else T
    return np.einsum("dv,vf,df->d", vm, TT, fm).mean()

print("G10", pp((40, 40), (28, 40)))
for g, f, v in [("G2", (40, 40), (0, 40)), ("G5", (40, 40), (1, 40)), ("G7", (40, 40), (14, 40)), ("G9", (40, 40), (0, 40))]:
    print(g, "no floor", pp(f, v), "floor", pp(f, v, 172))
print("K3 passes G5", pp((24, 40), (1, 40), 172), "K4 passes G7", pp((10, 40), (14, 40), 172))
for name, x in (("c3", 0), ("c4", 1)):
    law = stats.betabinom(200, x + .5, 40 - x + .5)
    c = int(np.searchsorted(law.cdf(ks), 0.995 - 1e-12)); print(name, c, law.cdf(c))
print("P(coverage <= 368/400 | 0.95)", stats.binom.cdf(368, 400, 0.95))

lad = {}; direct = {}
for f in glob.glob(f"{ck}/**/*.pkl.gz", recursive=True):
    rows, e = pickle.load(gzip.open(f))[0]
    p, c = rows[0]["property"], rows[0]["cell"].split("__")[0]
    if p == "longitudinal_ladder": lad.setdefault(c, []).append((e["rho"], e["se"], e["psi"]))
    if p == "longitudinal_direct": direct.setdefault(c, []).append((rows[0]["std_error"], rows[0]["estimate"]))
for c, v in lad.items():
    a = np.array(v); sd = a[:, 2].std(ddof=1)
    print(c, "median rho", np.median(a[:, 0]), "median sd/se_i", np.median(sd / a[:, 1]), "mean-se ratio", a[:, 1].mean() / sd)
for c, v in direct.items():
    a = np.array(v); sd = a[:, 1].std(ddof=1)
    print(c, "SE cv", a[:, 0].std() / a[:, 0].mean(), "median sd/se_i", np.median(sd / a[:, 0]))

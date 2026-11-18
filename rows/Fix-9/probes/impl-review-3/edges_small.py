import importlib.util, sys, itertools
import numpy as np
from scipy import stats
from cleverly.learners import density as new
S = "/tmp/claude-0/-home-user/57f9befc-800a-5908-bb6c-e39c6dfb5d8b/scratchpad"
spec = importlib.util.spec_from_file_location("cleverly.learners._old", f"{S}/old/src/cleverly/learners/density.py")
old = importlib.util.module_from_spec(spec); old.__package__ = "cleverly.learners"; sys.modules[spec.name] = old; spec.loader.exec_module(old)
T = new.TAIL_ROWS
# (a) small n near TAIL_ROWS, with and without a far cluster
errs = changed = 0
for n in list(range(20, 81, 5)) + [100, 150, 200]:
    for r in range(200):
        rng = np.random.default_rng([7, n, r])
        a = rng.standard_normal(n)
        k = int(rng.integers(0, 4))
        if k: a[:k] = 10 + 0.1 * rng.standard_normal(k)
        try:
            e0 = old.bin_edges(a, new.default_density_bins(n)); e1 = new.bin_edges(a, new.default_density_bins(n))
        except Exception as exc:
            errs += 1; continue
        changed += int(e0.shape != e1.shape or not np.array_equal(e0, e1))
print("small n: errors", errs, "changed", changed)
# (b) ties: far cluster of 30 identical values, body rounded
def case(body, cluster):
    a = np.concatenate([body, cluster]); b = new.default_density_bins(a.size)
    e0, e1 = old.bin_edges(a, b), new.bin_edges(a, b)
    c0, c1 = np.histogram(a, e0)[0], np.histogram(a, e1)[0]
    return c0[-6:].tolist(), c1[-6:].tolist(), np.round(e1[-7:], 3).tolist()
n = 20_000
base = stats.norm.ppf((np.arange(1, n - 30 + 1) - 0.5) / (n - 30))
local = base[-2] - base[-2 - T]
for r in (1.5, 2.5, 3.5):
    b2 = base.copy(); b2[-1] = b2[-2] + r * local
    print("tied cluster r", r, case(b2, np.full(30, b2[-1] + 6.0)))
    # two tied extremes at the moved dose
    b3 = b2.copy(); b3[-2] = b3[-1]
    print("tied moved pair r", r, case(b3, np.full(30, b3[-1] + 6.0)))
# (c) core edge between the thin stretch and the far cluster's gap: make the cluster + part of
# the stretch fill exactly the last core bin.
n = 2_000; K = new.default_density_bins(n); per = n / K
print("n", n, "K", K, "rows per core bin", per)
for cl in (int(per) - 3, int(per) - 1, int(per) + 2):
    body = stats.norm.ppf((np.arange(1, n - cl - 4 + 1) - 0.5) / (n - cl - 4))
    loc = body[-1] - body[-1 - T]
    stretch = body[-1] + 1.5 * loc + np.linspace(0, 0.05, 4)  # 4 rows after an ordinary spacing
    cluster = stretch[-1] + 8 + np.linspace(0, 0.5, cl)
    a = np.concatenate([body, stretch, cluster])
    core = new._equal_mass_edges(a, K, None)
    e0, e1 = old.bin_edges(a, K), new.bin_edges(a, K)
    c1 = np.histogram(a, e1)[0]
    print(f"cluster {cl}: last core edges {np.round(core[-3:], 3).tolist()} stretch {np.round(stretch[[0,-1]],3).tolist()} new top counts {c1[-5:].tolist()} new edges {np.round(e1[-6:],3).tolist()} same-as-old {np.array_equal(e0, e1)}")

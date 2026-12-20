"""Held-block read of one candidate (S-7) and the family pass probability of the registered gates (M-5).

PYTHONPATH=src:. python joint2.py <rr2_dev.json> <rr2_held.json> <b> <shape> <F_is> [cell=R,...]
The optional last argument raises a cell's starting R (the at-target sizing of targetsize.py).
Registered R per cell: the declared R, raised to the smallest multiple of 400 at which every gated reading
of the cell has a dev plug-in pass probability >= 0.90 (cap 12,000). The family figure resamples each
cell's held draws jointly across its estimands (Bayesian bootstrap, then N draws), so EY1 and the ATE of
one cell are correlated as they are in a real run; cells are independent.
"""
import json, math, sys
import numpy as np
from scipy import stats
from tests.studies import sparse_arm_support as s
sys.argv += []
dev, held = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
b, sh, FIS = float(sys.argv[3]), sys.argv[4], float(sys.argv[5])
RT = dict((kv.split("=")[0], int(kv.split("=")[1])) for kv in sys.argv[6].split(",")) if len(sys.argv) > 6 else {}
F, FATT, Z99, NMIN = 20.0, 24.0, 2.5758, 200
by = {c.name: c for c in s.CELLS}
NEW = ("scale_L0.0065_noid", "scale_L0.0065_id", "scale_IS", "scale_rigidQ", "scale_noise30")
GATED = [(c, e, True) for c, e in s.CALIBRATION] + [(c, e, False) for c, e in s.COVERAGE]
GATED += [(c, e, True) for c in NEW for e in ("ey1", "ate")]
stem = lambda key: key.split(":")[1].split("[")[0]
rng = np.random.default_rng(11)
def floor(key, e):
    fl = F if e["cf"] else FIS
    return max(fl, FATT) if stem(key) in ("att", "atc") else fl
def vk(e): return f"b{b:+.1f}|{sh}" if e["id"] else f"b{b:+.1f}"
def arrays(e, key):
    m = np.array(e["ok"]) & (np.array(e["clab"]) >= floor(key, e))
    return m, np.array(e["v"][vk(e)]["cov"]), np.array(e["v"][vk(e)]["hw"], float), np.array(e["psi"])
def rsb(hw, psi):
    n = len(hw); r = float(np.mean(hw) / np.std(psi, ddof=1))
    return r, float(np.std([np.mean(hw[i]) / np.std(psi[i], ddof=1) for i in (rng.integers(0, n, n) for _ in range(300))]))
def plug(c, r, sb, n, N, gr):
    p = float(stats.binom.sf(s.xstar(int(N)) - 1, int(N), c))
    if gr: p *= float(stats.norm.cdf((r - s.RATIO_BAR) / (sb * math.sqrt(n / N)) - Z99))
    return p
cells = {}
for cell, est, gr in GATED:
    cells.setdefault(cell, []).append((est, gr))
Rsized, rows = {}, []
for cell, ests in cells.items():
    R0 = by[cell].R if cell in by else 2000
    R0 = max(R0, RT.get(cell, 0)); R = R0
    for est, gr in ests:
        key = f"{cell}:{est}"; e = dev.get(key)
        if e is None: continue
        m, cov, hw, psi = arrays(e, key); n = int(m.sum())
        if n < NMIN: continue
        r, sb = rsb(hw[m], psi[m]); c = float(cov[m].mean()); share = n / len(m)
        for Rt in range(max(R0, 400), 12001, 400):
            if plug(c, r, sb, n, Rt * share, gr) >= 0.90: R = max(R, Rt); break
        else: R = max(R, 12000)
    Rsized[cell] = (R0, R)
print(f"candidate b {b:+.1f} {sh} F_is {FIS:.0f}")
print("sized R (declared -> sized), cells that move:", {c: v for c, v in Rsized.items() if v[1] != v[0]})
logp_ind, fam, held_low = 0.0, 1.0, []
for cell, ests in cells.items():
    R = Rsized[cell][1]
    keys = [(est, gr) for est, gr in ests if f"{cell}:{est}" in held]
    arr = {}
    for est, gr in keys:
        key = f"{cell}:{est}"; m, cov, hw, psi = arrays(held[key], key)
        if int(m.sum()) < NMIN: held_low.append((0.0, key + " unread")); continue
        r, sb = rsb(hw[m], psi[m]); c = float(cov[m].mean()); n = int(m.sum())
        p = plug(c, r, sb, n, R * n / len(m), gr); held_low.append((p, f"{key} cov {c:.3f} r {r:.3f} R {R}"))
        logp_ind += math.log(max(p, 1e-12)); arr[est] = (m, cov, hw, psi, gr, sb, n)
    if not arr: continue
    nd = len(next(iter(arr.values()))[0]); passes = 0; SIM = 1000
    for _ in range(SIM):
        w = rng.dirichlet(np.ones(nd)); idx = rng.choice(nd, size=R, p=w)
        ok = True
        for est, (m, cov, hw, psi, gr, sb, n) in arr.items():
            mm = m[idx]; N = int(mm.sum())
            if N < 3: ok = False; break
            k = int(cov[idx][mm].sum())
            lo = stats.beta.ppf(0.005, k, N - k + 1) if k > 0 else 0.0
            if lo < s.COVERAGE_BAR: ok = False; break
            if gr:
                h, p_ = hw[idx][mm], psi[idx][mm]
                r = np.mean(h) / np.std(p_, ddof=1)
                if r - Z99 * sb * math.sqrt(n / N) < s.RATIO_BAR: ok = False; break
        passes += ok
    fam *= passes / SIM
held_low.sort()
print("held plug-in, lowest readings:", [(round(p, 3), k) for p, k in held_low[:8]])
print("held plug-in readings under 0.90:", sum(p < 0.90 for p, _ in held_low))
print(f"family pass probability: independent product {math.exp(logp_ind):.3f}; joint simulation (EY1/ATE correlated) {fam:.3f}")

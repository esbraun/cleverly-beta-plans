"""At-target sizing (guide/studies.md, Sizing): per gated reading, the pass probability of the registered
reading when the cell is calibrated (coverage 0.95, SE ratio 1.00), with the pilot's own dispersion of the
SE ratio. Registered R per cell: the smallest multiple of 400 >= declared R at which the family product
over every gated reading is >= 0.95 (allocation: each reading >= 0.95**(1/K)).

PYTHONPATH=src:. python targetsize.py <rr2_dev.json> <b> <shape> <F_is>
"""
import json, math, sys
import numpy as np
from scipy import stats
from tests.studies import sparse_arm_support as s
dev = json.load(open(sys.argv[1])); b, sh, FIS = float(sys.argv[2]), sys.argv[3], float(sys.argv[4])
F, FATT, Z99, NMIN = 20.0, 24.0, 2.5758, 200
by = {c.name: c for c in s.CELLS}
NEW = ("scale_L0.0065_noid", "scale_L0.0065_id", "scale_IS", "scale_rigidQ", "scale_noise30")
GATED = [(c, e, True) for c, e in s.CALIBRATION] + [(c, e, False) for c, e in s.COVERAGE]
GATED += [(c, e, True) for c in NEW for e in ("ey1", "ate")]
stem = lambda key: key.split(":")[1].split("[")[0]
rng = np.random.default_rng(5)
def floor(key, e):
    fl = F if e["cf"] else FIS
    return max(fl, FATT) if stem(key) in ("att", "atc") else fl
def vk(e): return f"b{b:+.1f}|{sh}" if e["id"] else f"b{b:+.1f}"
K = len(GATED); per = 0.95 ** (1 / K)
def p_target(sbn, N, gr):
    p = float(stats.binom.sf(s.xstar(int(N)) - 1, int(N), 0.95))
    if gr: p *= float(stats.norm.cdf((1.0 - s.RATIO_BAR) / (sbn / math.sqrt(N)) - Z99))
    return p
cells = {}
for cell, est, gr in GATED: cells.setdefault(cell, []).append((est, gr))
tot_old = tot_new = 0; fam = 1.0; moved = {}
for cell, ests in cells.items():
    R0 = by[cell].R if cell in by else 2000; R = R0; worst = []
    for est, gr in ests:
        key = f"{cell}:{est}"; e = dev.get(key)
        if e is None: continue
        m = np.array(e["ok"]) & (np.array(e["clab"]) >= floor(key, e)); n = int(m.sum())
        if n < NMIN: worst.append((key, "unread")); continue
        hw = np.array(e["v"][vk(e)]["hw"], float)[m]; psi = np.array(e["psi"])[m]
        sb = float(np.std([np.mean(hw[i]) / np.std(psi[i], ddof=1) for i in (rng.integers(0, n, n) for _ in range(300))]))
        r = float(np.mean(hw) / np.std(psi, ddof=1)); sbn = sb * math.sqrt(n) / r  # relative dispersion
        share = n / len(m)
        for Rt in range(R0, 40001, 400):
            if p_target(sbn, Rt * share, gr) >= per: break
        R = max(R, Rt); worst.append((key, round(sbn, 2)))
    for est, gr in ests:
        key = f"{cell}:{est}"; e = dev.get(key)
        if e is None: continue
        m = np.array(e["ok"]) & (np.array(e["clab"]) >= floor(key, e)); n = int(m.sum())
        if n < NMIN: continue
        hw = np.array(e["v"][vk(e)]["hw"], float)[m]; psi = np.array(e["psi"])[m]
        sbn = float(np.std([np.mean(hw[i]) / np.std(psi[i], ddof=1) for i in (rng.integers(0, n, n) for _ in range(200))])) * math.sqrt(n) / float(np.mean(hw) / np.std(psi, ddof=1))
        fam *= p_target(sbn, R * n / len(m), gr)
    tot_old += R0; tot_new += R
    if R != R0: moved[cell] = (R0, R, worst)
print(f"candidate b {b:+.1f} {sh} F_is {FIS:.0f}; K {K} readings; per-reading target {per:.4f}")
for c, v in moved.items(): print("  moves", c, v)
print(f"family product at target, sized: {fam:.3f}; total R declared {tot_old} -> sized {tot_new}")

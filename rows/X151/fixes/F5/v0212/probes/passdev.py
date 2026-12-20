"""Forecast of the registered gates (99% lower-end reading) per candidate (b, kappa), from the dev re-read. Exploratory: dev draws."""
import json, sys, math, numpy as np
from tests.studies import sparse_arm_support as s
D = json.load(open(sys.argv[1]))
by = {c.name: c for c in s.CELLS}
gated = [(c, e, True) for c, e in s.CALIBRATION] + [(c, e, False) for c, e in s.COVERAGE]
gated += [(c, e, True) for c in ("scale_L0.0065_noid", "scale_L0.0065_id", "scale_IS", "scale_rigidQ", "scale_noise30") for e in ("ey1", "ate")]
rng = np.random.default_rng(3)
def floor(key, e, fis):
    est = key.split(":")[1].split("[")[0]; fl = 20.0 if e["cf"] else fis
    return max(fl, 24.0) if est in ("att", "atc") else fl
for fis in (160.0, 20.0):
  for v in ("b-1.0_k1", "b-0.5_k1", "b+0.0_k1", "b+1.0_k1", "b-1.0_k0", "b-0.5_k0", "b+0.0_k0"):
    logp = 0.0; worst = []; missing = []
    for cell, est, ratio_gated in gated:
        key = f"{cell}:{est}"; e = D.get(key)
        if e is None: missing.append(key); continue
        r = e["readings"].get(v) or e["readings"][v.replace("_k0", "_k1")]
        clab = np.array(e["clab"]); m = np.array(e["base_ok"]) & (clab >= floor(key, e, fis))
        n = int(m.sum())
        if n < 30: missing.append(key + " (no supported)"); continue
        cov = np.array(r["cov"])[m]; hw = np.array(r["hw"])[m]; psi = np.array(e["psi"])[m]
        ratio = np.mean(hw) / np.std(psi, ddof=1)
        bs = [np.mean(hw[i]) / np.std(psi[i], ddof=1) for i in (rng.integers(0, n, n) for _ in range(300))]
        Rcell = by[cell].R if cell in by else 2000
        N = Rcell * n / len(clab)
        p = s.p_coverage(cov.sum(), n, N) * (s.p_ratio(ratio, float(np.std(bs)), n, N) if ratio_gated else 1.0)
        logp += math.log(max(p, 1e-12)); worst.append((p, key, round(float(ratio), 3)))
    worst.sort()
    print(f"F_is {fis:.0f} {v}: joint {math.exp(logp):.3f}; lowest {[(round(p,3),k,r) for p,k,r in worst[:4]]}; unread {missing}")

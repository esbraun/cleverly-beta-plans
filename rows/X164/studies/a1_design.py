"""X164 alarm A1 design test: the truths' Monte Carlo stability, and each gate's error rates at
the declared R.  Usage: python a1_design.py [pilot_dir].  Fails (exit 1) on any check.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy.stats import binom

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "probes"))
import _law5  # noqa: E402

from a1_read import BOOT, COVER_FLOOR, SE_BAND  # noqa: E402

R = {2000: 3000, 8000: 3000, 32000: 4000}
R_DENSE = 3000
CELLS = 6
ok = True

# 1. Truth: two independent 4M-draw evaluations agree within 0.001 at horizon 5.
t1 = _law5.truth(); t2 = _law5.truth(seed=54321)
gap = max(abs(t1[k] - t2[k]) for k in t1 if k.endswith("t=5]"))
print(f"truth: max |seed 12345 - seed 54321| at horizon 5 = {gap:.5f}")
ok &= gap < 0.001

# 2. Coverage gates at nominal 0.95: false alarm of G1, false failure of G2's coverage part.
for n, r in R.items():
    p_one = binom.cdf(np.floor(COVER_FLOOR * r), r, 0.95)
    print(f"n={n} R={r}: P(one cell reads <= {COVER_FLOOR} | 0.95) = {p_one:.2e}; "
          f"any of {CELLS} <= {1 - (1 - p_one) ** CELLS:.2e}")
    ok &= 1 - (1 - p_one) ** CELLS < 0.01
# Power: a true coverage of 0.90 reads <= 0.935 with probability ~1 at R = 3,000.
pw = binom.cdf(np.floor(COVER_FLOOR * 3000), 3000, 0.90)
print(f"G1 power at true coverage 0.90, R=3000: {pw:.4f}")
ok &= pw > 0.99
pw2 = binom.cdf(np.floor(COVER_FLOOR * 4000), 4000, 0.925)
print(f"G2 power to fail at true coverage 0.925, R=4000: {pw2:.4f}")

# 3. The SE-ratio rule by simulation: normal psi (or a t with the pilot's excess kurtosis, and
# with kurtosis 1 as a sensitivity), SE noise relative sd 0.1, the reader's bootstrap.  Gated at a
# true ratio of 1 (G2's six cells at R = 4,000 and G3's two at R = 3,000); the ratio grid is
# reported so the band's power against conservative (> 1) and optimistic (< 1) SEs is declared.
rng = np.random.default_rng(2718)
kurt = 0.0
if len(sys.argv) > 1:
    import pandas as pd
    d = pd.concat(pd.read_csv(p) for p in Path(sys.argv[1]).glob("fits-n32000*.csv"))
    h5 = d[(d.horizon == 5) & (d.arm == "insample")]
    kurt = float(h5.groupby(["est", "estimand"]).psi.apply(lambda x: x.kurt()).max())
    print(f"pilot n=32000 horizon-5 max excess kurtosis of psi: {kurt:.3f}")


def pass_prob(r, ratio, k, sims=300):
    passes = 0
    for _ in range(sims):
        if k > 0:   # a t with matching excess kurtosis 6/(df-4)
            df = 4 + 6 / k
            z = rng.standard_t(df, r) / np.sqrt(df / (df - 2))
        else:
            z = rng.standard_normal(r)
        se = ratio * (1 + 0.1 * rng.standard_normal(r))
        idx = rng.integers(0, r, size=(BOOT // 4, r))
        ratios = se[idx].mean(axis=1) / z[idx].std(axis=1, ddof=1)
        lo, hi = np.quantile(ratios, [0.005, 0.995])
        passes += SE_BAND[0] <= lo and hi <= SE_BAND[1]
    return passes / sims


for label, r, cells in (("G2", R[32000], CELLS), ("G3", R_DENSE, 2)):
    p = pass_prob(r, 1.0, kurt, sims=400)
    print(f"{label}: SE-ratio rule pass probability per cell at ratio 1, R={r}: {p:.3f}; family "
          f"of {cells} (independent, a lower bound): {p ** cells:.3f}")
    ok &= p ** cells >= 0.95
    for k in sorted({kurt, 1.0}):
        grid = {q: pass_prob(r, q, k) for q in (0.96, 0.97, 1.03, 1.04, 1.05)}
        print(f"{label} R={r} kurtosis {k:.2f}: pass probability by true ratio "
              + ", ".join(f"{q}: {v:.2f}" for q, v in grid.items()))

# 4. G3 coverage: false failure of two calibrated dense cells at R = 3,000.
p_one = binom.cdf(np.floor(COVER_FLOOR * R_DENSE), R_DENSE, 0.95)
print(f"G3: P(either of 2 dense cells reads <= {COVER_FLOOR} | 0.95) = {1 - (1 - p_one) ** 2:.2e}")
ok &= 1 - (1 - p_one) ** 2 < 0.01
print("DESIGN TEST", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)

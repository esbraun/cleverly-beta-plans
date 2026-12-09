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

# 3. G2's SE-ratio rule at R = 4,000 under perfect calibration, by simulation: normal psi with
# the pilot's excess kurtosis when a pilot is given (else 0), SE noise relative sd 0.1.
rng = np.random.default_rng(2718)
kurt = 0.0
if len(sys.argv) > 1:
    import pandas as pd
    d = pd.concat(pd.read_csv(p) for p in Path(sys.argv[1]).glob("fits-n32000*.csv"))
    h5 = d[(d.horizon == 5) & (d.arm == "insample")]
    kurt = float(h5.groupby(["est", "estimand"]).psi.apply(lambda x: x.kurt()).max())
    print(f"pilot n=32000 horizon-5 max excess kurtosis of psi: {kurt:.3f}")
sims, passes = 400, 0
r = R[32000]
for _ in range(sims):
    z = rng.standard_normal(r)
    if kurt > 0:   # a t with matching excess kurtosis 6/(df-4)
        df = 4 + 6 / kurt
        z = rng.standard_t(df, r) / np.sqrt(df / (df - 2))
    se = 1 + 0.1 * rng.standard_normal(r)
    idx = rng.integers(0, r, size=(BOOT // 4, r))
    ratios = se[idx].mean(axis=1) / z[idx].std(axis=1, ddof=1)
    lo, hi = np.quantile(ratios, [0.005, 0.995])
    passes += SE_BAND[0] <= lo and hi <= SE_BAND[1]
p = passes / sims
print(f"SE-ratio rule pass probability per cell at R={r}: {p:.3f}; family of {CELLS} "
      f"(independent, a lower bound): {p ** CELLS:.3f}")
ok &= p ** CELLS >= 0.95
print("DESIGN TEST", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)

"""X149 probe 03: multiplier bands against theory and by hand; the clustered-band footgun.

Run from the cleverly-tmle clone.
"""

from __future__ import annotations

import math
import time
import warnings

import numpy as np
import pandas as pd
from scipy import stats
from scipy.special import expit, logit
from sklearn.linear_model import LogisticRegression

from cleverly.estimators import TMLE
from cleverly.inference import kish_count, make_estimate, multiplier_critical_value, simultaneous_bands

warnings.simplefilter("ignore")
results = []


def check(name, got, want, tol):
    ok = abs(got - want) <= tol
    results.append((name, ok, f"got={got:.5f} want={want:.5f} tol={tol}"))


rng = np.random.default_rng(3)
n = 20_000
for k in (1, 2, 5, 20):
    ic = rng.normal(size=(n, k))
    se = ic.std(axis=0, ddof=1) / math.sqrt(n)
    for kind in ("mammen", "rademacher", "normal"):
        c = multiplier_critical_value(ic, se, n=n, n_replicates=10_000, kind=kind, random_state=1)
        sidak = stats.norm.ppf((1 + 0.95 ** (1 / k)) / 2)
        # MC error of a 95% quantile at 10,000 draws is about 0.02 in these units
        check(f"independent k={k} {kind}: c vs Sidak", c, sidak, 0.06)
# perfectly correlated columns: c -> 1.96
ic1 = rng.normal(size=(n, 1))
ic = np.hstack([ic1, 2 * ic1, -ic1])
se = ic.std(axis=0, ddof=1) / math.sqrt(n)
check("collinear k=3: c vs 1.96", multiplier_critical_value(ic, se, n=n, n_replicates=10_000, kind="mammen", random_state=1), 1.96, 0.05)

# determinism and global RNG untouched
np.random.seed(5)
before = np.random.get_state()[1].copy()
ests = {f"e{j}": make_estimate(f"e{j}", 0.1 * j, rng.normal(size=500), n=500, rule_widened=False) for j in range(3)}
b1 = simultaneous_bands(ests, random_state=9)
b2 = simultaneous_bands(ests, random_state=9)
results.append(("bands repeat bit for bit under random_state", b1.critical_value == b2.critical_value and b1.bands == b2.bands, ""))
results.append(("global numpy RNG untouched", bool(np.array_equal(before, np.random.get_state()[1])), ""))

# logit band by hand on a bounded mean, and the t reference
p = 0.3
curve = rng.binomial(1, p, size=2000) - p
est = {
    "m1": make_estimate("m1", p, curve, n=2000, rule_widened=False, bounds=(0.0, 1.0)),
    "m2": make_estimate("m2", 0.6, rng.normal(size=2000), n=2000, rule_widened=False, bounds=(0.0, 1.0)),
}
b = simultaneous_bands(est, random_state=0)
c = b.critical_value
se = math.sqrt(est["m1"].variance)
want = (expit(logit(p) - c * se / (p * (1 - p))), expit(logit(p) + c * se / (p * (1 - p))))
check("logit band lower", b.bands["m1"][0], want[0], 1e-12)
check("logit band upper", b.bands["m1"][1], want[1], 1e-12)
bt = simultaneous_bands(est, random_state=0, band_reference="t")
for name in ("m1", "m2"):
    nu = max(kish_count(est[name].influence_curve), 5.0)
    cj = stats.t.ppf(stats.norm.cdf(bt.critical_value), nu)
    se = math.sqrt(est[name].variance)
    psi = est[name].psi
    want = (expit(logit(psi) - cj * se / (psi * (1 - psi))), expit(logit(psi) + cj * se / (psi * (1 - psi))))
    check(f"t band {name} lower", bt.bands[name][0], want[0], 1e-10)
    check(f"t band {name} upper", bt.bands[name][1], want[1], 1e-10)

# ---- the clustered band: does simultaneous_bands() on a clustered fit's estimates need cluster=? ----
rngc = np.random.default_rng(11)
J, size = 60, 40
cl = np.repeat(np.arange(J), size)
u = np.repeat(rngc.normal(size=J), size)
w1 = rngc.normal(size=J * size) + u
a = rngc.binomial(1, expit(0.3 * w1))
y = rngc.binomial(1, expit(-0.2 + 0.5 * a + 0.4 * w1 + 2.0 * u)).astype(float)
frame = pd.DataFrame({"Y": y, "A": a, "W1": w1, "cl": cl})
res = TMLE(
    outcome_learner=LogisticRegression(max_iter=1000),
    treatment_learner=LogisticRegression(max_iter=1000),
    cross_fit=False,
    random_state=0,
).fit(frame, outcome="Y", treatment="A", covariates=["W1"], id="cl").single()
fit_band = res.simultaneous
family = {k: res.estimates[k] for k in fit_band.bands}
print("clustered fit: J =", J, "band family:", list(family), "reference_df:", [e.reference_df for e in family.values()])
direct = simultaneous_bands(family, random_state=0)
with_cl = simultaneous_bands(family, random_state=0, cluster=cl)
print(f"fit band c={fit_band.critical_value:.4f}  direct (no cluster) c={direct.critical_value:.4f}  direct cluster=cl c={with_cl.critical_value:.4f}")
results.append((
    "direct simultaneous_bands() on clustered estimates without cluster= matches the fit's band",
    abs(direct.critical_value - fit_band.critical_value) < 0.05,
    f"fit {fit_band.critical_value:.4f} vs direct {direct.critical_value:.4f}",
))

# ---- band draw cost at n = 100k (informal timing; the verdict cell runs on X145's harness) ----
for k in (2, 10, 50):
    big = np.random.default_rng(0).normal(size=(100_000, k))
    se = big.std(axis=0, ddof=1) / math.sqrt(100_000)
    t0 = time.perf_counter()
    multiplier_critical_value(big, se, n=100_000, n_replicates=10_000, kind="mammen", random_state=0)
    print(f"timing n=100k k={k} draws=10000 mammen: {time.perf_counter() - t0:.2f} s")

for name, ok, detail in results:
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else "  " + detail))
print(f"{sum(ok for _, ok, _ in results)}/{len(results)} pass")

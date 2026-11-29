"""Probe: benchmark the stratum covariate W2 itself on the stratified optimal-value fit.

The short data drops the covariate W2 but keeps the strata codes, so r_a is regressed on W1
alone while the scale multiplies by 1{S = s}.  Prints whether the call runs and its gain.
"""
import sys, warnings
sys.path.insert(0, "/home/user/cleverly-tmle-n2b")
warnings.simplefilter("ignore")
from tests.unit._capability_sweep_support import fit_optimal_rule_strata
from cleverly.sensitivity import omitted_variable as ov
from sklearn.linear_model import LinearRegression
r = fit_optimal_rule_strata()
names = list(getattr(r, "estimates", {}))
print("estimands:", names)
for est in (names or []):
    if "optimal" not in est:
        continue
    for cov in ("W1", "W2"):
        try:
            b = ov.benchmark(r, [cov], estimand=est, nu_regressor=LinearRegression(), random_state=0)
            print(est, "drop", cov, "gain_d", round(b.gain_d, 5), "psi_short", round(b.psi_short, 4))
        except Exception as e:
            print(est, "drop", cov, "raised", type(e).__name__, str(e)[:200])

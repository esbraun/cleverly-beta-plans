"""Probe: uniform benchmark of an irrelevant covariate (W3 independent noise), and of W2.

Reports gain_d of ey_optimal_rule and its contrasts, with LinearRegression as nu_regressor.
A spurious gain on W3 is the bias from estimating r_a and h_a with different learners.
"""
import sys, warnings, time
sys.path.insert(0, "/home/user/cleverly-tmle-n2b")
warnings.simplefilter("ignore")
import numpy as np
from tests.unit import _learned_rule_support as support
from cleverly.sensitivity import omitted_variable as ov
from sklearn.linear_model import LinearRegression
from cleverly.interventions import Static, NaturalCourse

n = int(sys.argv[1]) if len(sys.argv) > 1 else 400
for seed in (0, 1, 2):
    frame = support.law_frame(n=n, seed=seed)
    frame["W3"] = np.random.default_rng(100 + seed).normal(size=len(frame))
    tmle = support.learned_tmle(estimands=["ey_optimal_rule", "ate_optimal_rule"], interventions=[Static(0)])
    r = tmle.fit(frame, outcome="Y", treatment="A", covariates=("W1", "W2", "W3")).single()
    names = [e for e in r.estimates] if hasattr(r, "estimates") else []
    for est in ["ey_optimal_rule[learned rule]", "ate_optimal_rule[learned rule vs always 0]"]:
        for cov in ("W3", "W2"):
            t = time.time()
            b = ov.benchmark(r, [cov], estimand=est, nu_regressor=LinearRegression())
            print(f"n={n} seed={seed} {est[:16]} drop {cov}: gain_d={b.gain_d:.4f} cf_y={b.cf_y:.4f} "
                  f"psi_l={b.psi_long:.4f} psi_s={b.psi_short:.4f} ({time.time()-t:.1f}s)")

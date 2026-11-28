"""Review checks for X11 (n2) PR 2 (limits).  Run from the worktree root with
PYTHONPATH=src:. so that tests.unit helpers import."""
from __future__ import annotations

import sys
import warnings

import numpy as np
from scipy.stats import norm

warnings.simplefilter("ignore")
sys.path.insert(0, ".")

from cleverly.sensitivity import omitted_variable as ov  # noqa: E402
from cleverly.inference.cluster import influence_variance  # noqa: E402
from tests.unit import _learned_rule_support as support  # noqa: E402
from tests.unit import test_optimal_rule_sensitivity as tor  # noqa: E402


def header(t):
    print("\n==", t)


# 1. reversed contrast: which scale each limit reads
header("1 reversed contrast side selection")
_, optimal = tor._composition_pairs("reference")
R = tor.REVERSED
el = ov.sensitivity_elements(optimal, R)
print("limit_scale", el.limit_scale, "sup_side", el.sup_side)
b = ov.omitted_variable_bounds(optimal, R, cf_y=0.05, cf_d=0.04, rho=0.9)
s = b.confounding_strength
z = norm.ppf(0.95)
try:
    print("psi", b.psi, "lower", b.lower, "upper", b.upper, "ci", b.ci_lower, b.ci_upper)
except Exception as exc:  # see zero_fold.py
    print("limits unavailable:", exc)
low_scale, _ = ov._limit_scale(el, -1.0)
up_scale, _ = ov._limit_scale(el, 1.0)
print("lower limit scale", low_scale, "== max_bias_upper_limit", el.max_bias_upper_limit)
print("upper limit scale", up_scale, "== max_bias_limit", el.max_bias_limit)
rv = ov.robustness_value(optimal, R)
print("rv keys", {k: rv.get(k) for k in ("side", "sup_scale", "max_bias", "rule_limits")})

# 2. in-sample optimal: note text says fold scoring, but lower side reads the point scale
header("2 in-sample optimal note")
_, opt_in = tor._pair("in_sample")
bb = ov.omitted_variable_bounds(opt_in, tor.OPTIMAL)
print("limit_scale", bb.limit_scale)
for n in bb.summary().notes:
    if n.code == "optimal_rule_bound":
        print("NOTE:", n.text)

# 3. known_g: exact_known scale equals the point sup scale (note claims 'a larger bias')
header("3 known-g optimal: exact upper scale vs point upper scale")
_, opt_k = tor._pair("known_g")
ek = ov.sensitivity_elements(opt_k, tor.OPTIMAL)
print("limit_scale", ek.limit_scale, "nu2_upper", ek.nu2_upper, "nu2_upper_limit", ek.nu2_upper_limit)

# 4. zero-strength mutation on the unclustered fold-evaluated fit
header("4 fold-evaluated unclustered: row rule vs cv rule at zero strength")
fit = support.fit()
name = support.NAME
est = fit[name]
cv_se = float(np.sqrt(est.variance))
row_se = float(np.sqrt(influence_variance(np.asarray(est.influence_curve), fit.data.cluster)))
print("cv se", cv_se, "row se", row_se, "diff", cv_se - row_se)
rep = support.fit(repeats=3)
est3 = rep[name]
print("repeats: est se", np.sqrt(est3.variance), "row se",
      np.sqrt(influence_variance(np.asarray(est3.influence_curve), None)))

# 5. weights normalisation assumed by (x - xbar) * w curves
header("5 weights mean on the weighted stacked fixture")
import pandas as pd  # noqa: E402
frame = support.law_frame()
frame = frame.assign(w=np.random.default_rng(3).lognormal(0.0, 0.8, len(frame)))
st = support.learned_tmle(cv_evaluation=False).fit(
    frame, outcome="Y", treatment="A", covariates=support.COVARIATES, weights="w").single()
print("mean weight", float(np.mean(st.data.weights)))

# 6. bias-curve mutations: does any limit test notice?  (printed effect size only)
header("6 effect of dropping the sigma^2 term of the bias curve at cf=0.1")
orig = ov._limit_scales
def dropped(sigma2, psi_sigma2, *a):
    return orig(sigma2, np.zeros_like(psi_sigma2), *a)
for f, nm in ((fit, name), (opt_k, tor.OPTIMAL)):
    a = ov.omitted_variable_bounds(f, nm, cf_y=0.1, cf_d=0.1)
    ov._limit_scales = dropped
    try:
        m = ov.omitted_variable_bounds(f, nm, cf_y=0.1, cf_d=0.1)
    finally:
        ov._limit_scales = orig
    print(nm, "ci_upper", a.ci_upper, "mutated", m.ci_upper, "diff", m.ci_upper - a.ci_upper)

# 7. coherence of the estimated scales: nu_bar_hat vs nu_hat, M_hat vs nu2_sup_hat on the
#    settings fixtures
header("7 coherence margins on setting fixtures")
for key in ("strata", "three_arms", "intermediate_0", "known_regimes", "known_regimes_strata", "stacked", "repeats"):
    try:
        pairs = tor.SETTING_PAIRS[key]()
    except Exception as exc:  # noqa: BLE001
        print(key, "fixture failed", exc)
        continue
    learned, opt = pairs
    for nm in tor._optimal_names(opt) if hasattr(tor, "_optimal_names") else [
        n for n in opt.estimates if "optimal_rule" in n
    ]:
        try:
            e = ov.sensitivity_elements(opt, nm)
            bd = ov.omitted_variable_bounds(opt, nm, cf_y=0.3, cf_d=0.3)
            coh = (bd.ci_lower <= bd.lower, bd.ci_upper >= bd.upper)
        except Exception as exc:  # noqa: BLE001
            print(key, nm, "ERR", type(exc).__name__, str(exc)[:120])
            continue
        print(key, nm, e.limit_scale,
              "nubar-nu", None if e.nu_limit is None else round(e.nu_limit - np.sqrt(e.nu2), 4),
              "M-sup", None if e.nu2_upper_limit is None else round(e.nu2_upper_limit - e.nu2_upper, 4),
              "coh", coh)

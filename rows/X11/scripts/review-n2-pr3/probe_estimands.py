"""Probe: which estimands an optimal-value fit reports, and how benchmark treats a non-optimal one."""
import sys, warnings, traceback
sys.path.insert(0, "/home/user/cleverly-tmle-n2b/tests/unit")
sys.path.insert(0, "/home/user/cleverly-tmle-n2b")
warnings.simplefilter("ignore")
from tests.unit import _learned_rule_support as support
from cleverly.sensitivity import omitted_variable as ov
from sklearn.linear_model import LinearRegression
from cleverly.interventions import Static

for est in (["ey_optimal_rule", "ey_learned_rule"], ["ey_optimal_rule", "ate_optimal_rule"]):
    try:
        tmle = support.learned_tmle(estimands=est, interventions=[Static(0)])
        r = tmle.fit(support.law_frame(), outcome="Y", treatment="A", covariates=support.COVARIATES).single()
        print(est, "->", list(r.estimates.keys()) if hasattr(r, "estimates") else r)
        print("rule loss", r.estimator.learned_rule.loss)
        for name in r.estimand_names if hasattr(r, "estimand_names") else []:
            print("  estimand", name)
    except Exception as e:
        traceback.print_exc()

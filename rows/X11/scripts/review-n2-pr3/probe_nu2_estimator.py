"""Probe: does nu2_estimator move the uniform benchmark of the optimal value?"""
import sys, warnings
sys.path.insert(0, "/home/user/cleverly-tmle-n2b")
warnings.simplefilter("ignore")
from tests.unit import _learned_rule_support as support
from cleverly.sensitivity import omitted_variable as ov
from sklearn.linear_model import LinearRegression
r = support.fit(estimands=["ey_optimal_rule"])
for est in ("auto", "plugin", "doubly_robust"):
    try:
        b = ov.benchmark(r, ["W2"], estimand="ey_optimal_rule[learned rule]", nu2_estimator=est,
                         nu_regressor=LinearRegression(), random_state=0)
        print(est, b.gain_d, b.cf_y, b.nu2_long)
    except Exception as e:
        print(est, "raised", type(e).__name__, str(e)[:200])

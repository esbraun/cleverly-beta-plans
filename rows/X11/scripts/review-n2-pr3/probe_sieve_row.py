"""Probe: the benchmark row of an optimal-value fit with an EP rule and a declared sieve.

benchmark_refusal returns None (row available), and the call refuses in
_short_optimal_estimator.  Also probe the EP optimal fit without a sieve (the call should run).
"""
import sys, warnings
sys.path.insert(0, "/home/user/cleverly-tmle-n2b")
warnings.simplefilter("ignore")
from tests.unit import _learned_rule_support as support
from tests.unit._capability_sweep_support import _ep_rule
from cleverly.bases import Additive, BSpline, Indicators, Sieve
from cleverly.sensitivity import omitted_variable as ov
from sklearn.linear_model import LinearRegression

for label, rule in (
    ("ep+sieve", _ep_rule(sieve=Sieve(Additive(BSpline(["W1"], 4), Indicators("W2")), size=3))),
    ("ep default sieve", _ep_rule()),
):
    r = support.fit(learned_rule=rule, estimands=["ey_optimal_rule"])
    print(label, "benchmark_refusal:", ov.benchmark_refusal(r, ["W2"]))
    print(label, "row available:", r.sensitivity.capability("benchmark").available)
    try:
        b = r.sensitivity.benchmark(["W2"], estimand="ey_optimal_rule[learned rule]", nu_regressor=LinearRegression())
        print(label, "call ran, gain_d", b.gain_d)
    except Exception as e:
        print(label, "call raised", type(e).__name__, str(e)[:300])

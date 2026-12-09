"""X149 probe 07: edge inputs and refusals of the inference helpers and result methods (C3, C4).

Each case prints the outcome: a value, or the exception type and message head. Read by hand.
Run from the cleverly-tmle clone.
"""

from __future__ import annotations

import math
import warnings

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression

import cleverly.inference as I
from cleverly.estimators import TMLE

warnings.simplefilter("ignore")


def case(label, fn):
    try:
        out = fn()
        print(f"[value] {label}: {out!r}"[:300])
    except Exception as exc:  # noqa: BLE001
        print(f"[{type(exc).__name__}] {label}: {str(exc)[:220]}")


rng = np.random.default_rng(0)
ic = rng.normal(size=200)
nan_ic = ic.copy()
nan_ic[3] = np.nan
inf_ic = ic.copy()
inf_ic[3] = np.inf

case("influence_variance NaN curve", lambda: I.influence_variance(nan_ic))
case("influence_variance inf curve", lambda: I.influence_variance(inf_ic))
case("influence_variance n=1", lambda: I.influence_variance(np.array([1.0])))
case("influence_variance one cluster", lambda: I.influence_variance(ic, np.zeros(200, int)))
case("influence_variance cluster length mismatch", lambda: I.influence_variance(ic, np.zeros(10, int)))
case("influence_variance NaN cluster code", lambda: I.influence_variance(ic, np.where(np.arange(200) < 5, np.nan, 1.0)))
case("influence_covariance 1-d input", lambda: I.influence_covariance(ic))
case("wald_ci alpha=0", lambda: I.wald_ci(1, 0.5, alpha=0))
case("wald_ci alpha=1.5", lambda: I.wald_ci(1, 0.5, alpha=1.5))
case("wald_ci alpha=-0.1", lambda: I.wald_ci(1, 0.5, alpha=-0.1))
case("wald_ci df=0", lambda: I.wald_ci(1, 0.5, df=0))
case("wald_ci df=-3", lambda: I.wald_ci(1, 0.5, df=-3))
case("wald_ci negative margin", lambda: I.wald_ci(1, 0.5, margin=-1.0))
case("two_sided_pvalue se=0", lambda: I.two_sided_pvalue(1.0, 0.0))
case("two_sided_pvalue se=0 estimate=0", lambda: I.two_sided_pvalue(0.0, 0.0))
case("wald_statistic se=0", lambda: I.wald_statistic(1.0, 0.0, 0.0))
case("mover_ci correlation=2", lambda: I.mover_ci(0.5, (0.4, 0.6), 0.3, (0.2, 0.4), correlation=2.0))
case("mover_ci interval not containing point", lambda: I.mover_ci(0.5, (0.6, 0.7), 0.3, (0.2, 0.4), correlation=0.0))
case("log_ratio_influence psi_zero=0", lambda: I.log_ratio_influence(0.3, ic, 0.0, ic))
case("log_ratio_influence negative psi", lambda: I.log_ratio_influence(-0.3, ic, 0.2, ic))
case("log_odds_ratio_influence psi=1", lambda: I.log_odds_ratio_influence(1.0, ic, 0.2, ic))
case("delta_method NaN estimate", lambda: I.delta_method(lambda v: v[0] - v[1], [np.nan, 0.1], [ic, ic]))
case("delta_method curve length mismatch", lambda: I.delta_method(lambda v: v[0] - v[1], [0.2, 0.1], [ic, ic[:10]]))
case("kish_count zero curve", lambda: I.kish_count(np.zeros(10)))
case("satterthwaite_df zero curve", lambda: I.satterthwaite_df(np.zeros(10)))
case("curve_acceleration zero curve", lambda: I.curve_acceleration(np.zeros(10)))
case("reference_quantile alpha=0.5 df=2.5", lambda: I.reference_quantile(0.5, 2.5))

e1 = I.make_estimate("a", 0.2, ic, n=200, rule_widened=False)
e2 = I.make_estimate("b", 0.1, rng.normal(size=200), n=200, rule_widened=False)
ez = I.make_estimate("z", 0.2, np.zeros(200), n=200, rule_widened=False)
en = I.make_estimate("nan", 0.2, nan_ic, n=200, rule_widened=False)
case("make_estimate zero curve: ci, pvalue", lambda: (ez.ci, ez.pvalue, ez.std_error))
case("make_estimate NaN curve: ci, pvalue", lambda: (en.ci, en.pvalue, en.std_error, en.supplies_inference))
case("make_estimate n mismatch with curve", lambda: I.make_estimate("m", 0.2, ic, n=50, rule_widened=False).std_error)
case("make_estimate alpha=2", lambda: I.make_estimate("m", 0.2, ic, n=200, rule_widened=False, alpha=2.0).ci)
case("make_estimate bounds, psi outside", lambda: (lambda e: (e.inference, e.supplies_inference))(I.make_estimate("m", 1.2, ic, n=200, rule_widened=False, bounds=(0.0, 1.0))))
case("simultaneous_bands one estimate", lambda: I.simultaneous_bands([e1], random_state=0).critical_value)
case("simultaneous_bands empty", lambda: I.simultaneous_bands([], random_state=0))
case("simultaneous_bands n_replicates=0", lambda: I.simultaneous_bands([e1, e2], n_replicates=0, random_state=0))
case("simultaneous_bands n_replicates=1", lambda: I.simultaneous_bands([e1, e2], n_replicates=1, random_state=0).critical_value)
case("simultaneous_bands alpha=0", lambda: I.simultaneous_bands([e1, e2], alpha=0.0, random_state=0).critical_value)
case("simultaneous_bands alpha=1.2", lambda: I.simultaneous_bands([e1, e2], alpha=1.2, random_state=0).critical_value)
case("simultaneous_bands kind='bogus'", lambda: I.simultaneous_bands([e1, e2], kind="bogus", random_state=0))
case("simultaneous_bands with zero-curve member", lambda: I.simultaneous_bands([e1, ez], random_state=0).bands)
case("simultaneous_bands with NaN-curve member", lambda: I.simultaneous_bands([e1, en], random_state=0).bands)
case("simultaneous_bands duplicate names", lambda: I.simultaneous_bands([e1, e1], random_state=0).bands)
case("simultaneous_bands cluster wrong length", lambda: I.simultaneous_bands([e1, e2], cluster=np.zeros(10, int), random_state=0))
case("median_estimates mismatched names", lambda: I.median_estimates([{"a": e1}, {"b": e2}]))
case("median_estimates empty", lambda: I.median_estimates([]))
case("with_components wrong arms", lambda: I.with_components(e1, e2, e1))

# result-level methods on a fit
n = 400
w = rng.normal(size=n)
a = rng.binomial(1, expit(0.3 * w))
y = rng.binomial(1, expit(-0.4 + 0.6 * a + 0.8 * w)).astype(float)
f = pd.DataFrame({"Y": y, "A": a, "W": w})
res = TMLE(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), cross_fit=False, random_state=0).fit(
    f, outcome="Y", treatment="A", covariates=["W"]
).single()
case("contrast unknown name", lambda: res.contrast(lambda v: v[0] - v[1], ["ey1", "nope"]))
case("ratio unknown name", lambda: res.ratio("ey1", "nope"))
case("ratio of ate (can be negative)", lambda: res.ratio("ate", "ey0").ci)
case("ratio kind='or' on ate", lambda: res.ratio("ate", "ey0", kind="or").ci)
case("ratio kind='bogus'", lambda: res.ratio("ey1", "ey0", kind="bogus"))
case("contrast returning NaN", lambda: res.contrast(lambda v: float("nan"), ["ey1", "ey0"]).ci)
case("contrast fn returning array", lambda: res.contrast(lambda v: v, ["ey1", "ey0"]).ci)
case("contrast scale='ratio' negative value", lambda: res.contrast(lambda v: v[1] - v[0], ["ey1", "ey0"], scale="ratio").ci)
case("contrast transform log on negative", lambda: res.contrast(lambda v: v[1] - v[0] - 0.5, ["ey1", "ey0"], transform=I.Transform.log()).ci)
case("contrast empty names", lambda: res.contrast(lambda v: 1.0, []))
case("covariance unknown name", lambda: res.covariance(["ey1", "nope"]))
case("covariance None", lambda: res.covariance().shape)
case("wald_test ratio null=0", lambda: res.estimates["rr"].wald_test(null=0.0))
case("wald_test ratio null=-1", lambda: res.estimates["rr"].wald_test(null=-1.0))
case("wald_test level null=1 (on bound)", lambda: res.estimates["ey1"].wald_test(null=1.0).pvalue)
case("wald_test level null=0.5", lambda: res.estimates["ey1"].wald_test(null=0.5).pvalue)
case("wald_test null=nan", lambda: res.estimates["ate"].wald_test(null=float("nan")).pvalue)
case("TMLE alpha=0", lambda: TMLE(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), cross_fit=False, alpha_sig=0.0).fit(f, outcome="Y", treatment="A", covariates=["W"]).single().estimates["ate"].ci)
case("TMLE alpha=1.0", lambda: TMLE(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), cross_fit=False, alpha_sig=1.0).fit(f, outcome="Y", treatment="A", covariates=["W"]).single().estimates["ate"].ci)
case("TMLE n_multiplier=0", lambda: TMLE(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), cross_fit=False, n_multiplier=0).fit(f, outcome="Y", treatment="A", covariates=["W"]).single().simultaneous)
case("TMLE n_multiplier=10 (label)", lambda: TMLE(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), cross_fit=False, n_multiplier=10).fit(f, outcome="Y", treatment="A", covariates=["W"]).single().simultaneous.support.label)
r90 = TMLE(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), cross_fit=False, alpha_sig=0.1, random_state=0).fit(f, outcome="Y", treatment="A", covariates=["W"]).single()
case("alpha=0.1: estimate alpha, band alpha", lambda: (r90.estimates["ate"].alpha, r90.simultaneous.alpha))
case("alpha=0.1: ratio() and contrast() keep alpha", lambda: (r90.ratio("ey1", "ey0").alpha, r90.contrast(lambda v: v[0] - v[1], ["ey1", "ey0"]).alpha))
case("TMLE(alpha=0.1) (shrinkage, not the level): where it is refused", lambda: TMLE(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), cross_fit=False, alpha=0.1))

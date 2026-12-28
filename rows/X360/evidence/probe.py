"""RieszLTMLE on every kind of regimen that the study route refuses, on data with full support."""
import sys, traceback, warnings
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly
from cleverly.interventions import ModifiedPolicy, Stochastic
from cleverly.longitudinal import LTMLE, DynamicRegimen, LearnedRegimen
from cleverly.riesz import AnalyticRepresenter, DirectRiesz
from cleverly.riesz.longitudinal import RieszLTMLE

g = np.random.default_rng(0)
n = 2000
W = g.normal(size=n)
A1 = g.integers(0, 2, n)
A2 = g.integers(0, 2, n)
Y = g.binomial(1, 1 / (1 + np.exp(-(W + A1 - A2))))
frame = pd.DataFrame({"W": W, "A1": A1, "A2": A2, "Y": Y})
half = Stochastic(lambda h: np.tile([0.5, 0.5], (len(h), 1)), "half", density_kind="known")
cases = {
    "static": (1, 1),
    "rule": DynamicRegimen("p", (1, lambda h: (h["W"] > 0).astype(int).to_numpy()), rule_kind="known"),
    "policy at both visits": DynamicRegimen("p", (half, half)),
    "policy at visit 1 only": DynamicRegimen("p", (half, 1)),
    "policy at visit 2 only": DynamicRegimen("p", (1, half)),
}
from cleverly.interventions.incremental import Incremental
cases['tilt'] = DynamicRegimen('p', (Incremental(2.0), Incremental(2.0)))
cases['modified policy (raise 0 to 1)'] = DynamicRegimen('p', (1, ModifiedPolicy('r', apply=lambda a, h: np.maximum(a, 1), policy_kind='known')))
cases["learned"] = LearnedRegimen()
common = dict(n_folds=2, random_state=0, simultaneous=False, outcome_learner=LogisticRegression(),
              pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression())
panel = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], []])
for name, plan in cases.items():
    for label, make in (("LTMLE", lambda p: LTMLE({"x": p}, **common)),
                        ("Riesz direct", lambda p: RieszLTMLE({"x": p}, representer=DirectRiesz(), **common)),
                        ("Riesz analytic", lambda p: RieszLTMLE({"x": p}, representer=AnalyticRepresenter(), **common))):
        try:
            e = make(plan).fit(frame, **panel)
            v = next(iter(e.estimates.values()))
            print(f"{name:24s} {label:15s} {v.psi:.4f} se {float(v.variance)**.5 if hasattr(v,'variance') else float('nan'):.4f} {[a for a in (getattr(v,'inference_status',None),)]}")
        except Exception as error:
            tb = traceback.extract_tb(error.__traceback__); f = tb[-1]
            print(f"{name:24s} {label:15s} {type(error).__name__}: {str(error)[:170]} [{f.filename[-32:]}:{f.lineno}]")

print("\nthe study route")
from cleverly.msm import MSM
from cleverly import CausalStudy, LongitudinalTreatment, RegimeMean

study = CausalStudy(frame, design=LongitudinalTreatment(
    outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], []]))
for name in ("policy at both visits", "modified policy (raise 0 to 1)", "learned"):
    row = next(r for r in study.identify(RegimeMean({"x": cases[name]})).available_methods() if r.name == "riesz_tmle")
    print(f"{name:32s} available {row.available}: {str(row.reason)[:150]}")
print("\nworking model on two static regimens")
try:
    e = RieszLTMLE({"a": (1, 1), "b": (0, 0)}, msm=MSM(design=lambda a, t, V: np.column_stack([np.ones(len(V)), np.full(len(V), float(a == "a"))]), terms=("one", "a"), design_kind="known"), **common).fit(frame, **panel)
    print(type(e).__name__, list(e.estimates))
except Exception as error:
    print(type(error).__name__, str(error)[:200])

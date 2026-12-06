"""planned_fits against counted base-estimator fits, every available method x estimand on point designs."""
import sys, warnings, traceback
import numpy as np, pandas as pd
import _count
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly as cv
from cleverly.bases import Modifiers
from cleverly import CausalStudy, PointTreatment
warnings.filterwarnings("ignore")
rng = np.random.default_rng(0)
n = 400
W = rng.normal(size=(n, 3))
A = (rng.random(n) < 1/(1+np.exp(-0.5*W[:,0]))).astype(float)
A3 = rng.integers(0, 3, n).astype(float)
Y = (rng.random(n) < 1/(1+np.exp(-(0.5*A+0.5*W[:,1])))).astype(float)
dose = W[:,0] + rng.normal(size=n)
df = pd.DataFrame(W, columns=["W1","W2","W3"]).assign(A=A, A3=A3, Y=Y, dose=dose, Yc=np.clip(W[:,1]+A+rng.normal(size=n), -6, 6), M=(rng.random(n)<0.5).astype(float), Z=(rng.random(n) < 0.5).astype(float))
df["R"] = (rng.random(n) < 0.85).astype(float)
df.loc[df.R == 0, "Y"] = np.nan
Lo, Lg = LogisticRegression(max_iter=500), LogisticRegression(max_iter=500)
designs = {
  "binary": (PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3"), missingness="R"), dict(outcome_learner=Lo, treatment_learner=Lg, missingness_learner=LogisticRegression(max_iter=500))),
  "binary-complete": (PointTreatment(outcome="M", treatment="A", adjustment=("W1","W2","W3")), dict(outcome_learner=Lo, treatment_learner=Lg)),
  "multiarm": (PointTreatment(outcome="M", treatment="A3", adjustment=("W1","W2","W3")), dict(outcome_learner=Lo, treatment_learner=Lg)),
  "continuous-dose": (PointTreatment(outcome="M", treatment="dose", adjustment=("W1","W2","W3"), treatment_kind="continuous"), dict(outcome_learner=Lo)),
}
from cleverly.interventions import Shift, Incremental
from cleverly.dose_response import DoseResponse
estimands = {
  "binary": [cv.ATE(), cv.CounterfactualMean()],
  "binary-complete": [cv.ATE(), cv.ATT(), cv.ATC(), cv.RiskRatio(), cv.OddsRatio(), cv.PopulationAttributableRisk(), cv.IncrementalMean([Incremental(2.0)]), cv.LearnedRuleValue(), cv.ConditionalContrast(modifiers=Modifiers(["W1"]))],
  "multiarm": [cv.ATE(reference=0.0), cv.CounterfactualMean()],
  "continuous-dose": [cv.ModifiedTreatmentPolicy([Shift(0.5, cap=None)]), cv.DoseResponseCurve(DoseResponse(doses=[-0.5, 0.0, 0.5], bandwidths=[0.8], support=(-2.0, 2.0)))],
}
rows = []
for dname, (design, learners) in designs.items():
    study = CausalStudy(df, design=design)
    for est in estimands[dname]:
        try:
            eff = study.identify(est)
            methods = [m.name for m in eff.available_methods() if m.available]
        except Exception as e:
            rows.append((dname, type(est).__name__, "-", "identify", f"{type(e).__name__}: {str(e)[:150]}")); continue
        for m in methods:
            kw = dict(learners); kw["random_state"] = 1
            try:
                plan = eff.planned_fits(m, **kw)
                planned = (plan.min_fits if not plan.exact else plan.total_candidate_fits, plan.total_candidate_fits, plan.exact)
            except Exception as e:
                rows.append((dname, type(est).__name__, m, "planned_fits", f"{type(e).__name__}: {str(e)[:200]}")); continue
            _count.reset()
            try:
                eff.estimate(m, **kw)
                got = _count.total()
                ok = (got == plan.total_candidate_fits) if plan.exact else (got <= plan.total_candidate_fits)
                rows.append((dname, type(est).__name__, m, "OK" if ok else "MISMATCH", f"planned {plan.total_candidate_fits} ({'exact' if plan.exact else 'upper'}), fits {plan.total_fits}; counted {got} {dict(_count.COUNTS)}"))
            except Exception as e:
                rows.append((dname, type(est).__name__, m, "estimate", f"{type(e).__name__}: {str(e)[:200]} [plan {plan.total_candidate_fits}]"))
for r in rows:
    print(" | ".join(map(str, r)))

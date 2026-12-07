"""P14: a negative control that is an adjusted covariate (X163 lead): point TMLE, in-sample and cross-fitted."""
import numpy as np
from _common import *
from cleverly.validation import refute
df = frame(2000, seed=4)
for cf in (False, True):
    kw = dict(cross_fit=cf, random_state=1)
    if cf: kw["q_bounds"] = (df.Y.min() - 1, df.Y.max() + 1)
    res = CausalStudy(df, design=design()).estimate(ATE(), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), **kw)
    for name, ctrl in (("W1 exact", df.W1.to_numpy()), ("2*W1-W3", 2*df.W1.to_numpy()-df.W3.to_numpy())):
        try:
            r = refute(res, tests=("negative_control_outcome",), negative_control_outcome=ctrl, random_state=0).to_frame().iloc[0]
            print(f"cf={cf} {name:10s} mean={r.refuted_mean:.3e} z={r.statistic} p={r.statistic_pvalue} verdict={r.verdict} passed={r.passed}")
        except Exception as e:
            print(f"cf={cf} {name:10s} {type(e).__name__}: {str(e)[:200]}")

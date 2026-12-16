"""X182 probe 8: claims of docs/user-guide/capabilities.md that a fit can check.
Run: PYTHONPATH=. .venv/bin/python <this file>
"""
from __future__ import annotations
import warnings
import numpy as np
from sklearn.linear_model import LogisticRegression, LinearRegression
import cleverly as cl
from cleverly.datasets import make_binary_outcome, make_linear_ate

warnings.simplefilter("ignore")
LR = lambda: LogisticRegression(C=np.inf, max_iter=1000)
b, _ = make_binary_outcome(n=2000, seed=11)
d = dict(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"))
s = cl.CausalStudy(b, design=cl.PointTreatment(**d))

def run(tag, fn):
    try:
        r = fn()
        for k in r.estimates:
            e = r[k]
            try:
                ci = e.ci
            except Exception as x:
                ci = f"<{type(x).__name__}>"
            print(f"{tag:40s} {k}: {e.support.label} row={e.support.row} ci={ci}")
    except Exception as x:
        ref = getattr(x, "refusal", None)
        print(f"{tag:40s} RAISES {type(x).__name__} code={getattr(getattr(ref,'reason',None),'value',None)}: {str(x)[:160]}")

# A4: riesz default (direct) binary arm means/ATE/RR/OR cross-fitted -> supported
for est in (cl.ATE(reference=0), cl.RiskRatio(reference=0), cl.OddsRatio(reference=0), cl.CounterfactualMean(1)):
    run(f"riesz default {type(est).__name__}", lambda est=est: s.identify(est).estimate("riesz_tmle", outcome_learner=LR(), random_state=1))
# A4: riesz on a continuous outcome without declared bounds/policy -> experimental (only MTP with bounds listed)
lin, _ = make_linear_ate(n=2000, seed=3)
sl = cl.CausalStudy(lin, design=cl.PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3", "W4")))
run("riesz default continuous ATE", lambda: sl.identify(cl.ATE(reference=0)).estimate("riesz_tmle", outcome_learner=LinearRegression(), random_state=1))
run("riesz continuous ATE q_bounds", lambda: sl.identify(cl.ATE(reference=0)).estimate("riesz_tmle", outcome_learner=LinearRegression(), q_bounds=(-20, 20), random_state=1))
# A4: yes/no outcome with one value in a whole arm: riesz errors, tmle reports point without interval
f = b.copy(); f.loc[f["A"] == 1, "Y"] = 1
sc = cl.CausalStudy(f, design=cl.PointTreatment(**d))
run("constant arm riesz", lambda: sc.identify(cl.ATE(reference=0)).estimate("riesz_tmle", outcome_learner=LR(), random_state=1))
run("constant arm tmle", lambda: sc.identify(cl.ATE(reference=0)).estimate("tmle", outcome_learner=LR(), treatment_learner=LR(), random_state=1))
# A4: analytic representer equals tmle when its targeting solves
from cleverly.riesz import AnalyticRepresenter
try:
    ra = s.identify(cl.ATE(reference=0)).estimate(cl.RieszTMLEMethod(representer=AnalyticRepresenter()), outcome_learner=LR(), treatment_learner=LR(), random_state=1)
    rt = s.identify(cl.ATE(reference=0)).estimate("tmle", outcome_learner=LR(), treatment_learner=LR(), random_state=1)
    print("analytic vs tmle ATE:", ra["ate"].psi, rt["ate"].psi, "diff", ra["ate"].psi - rt["ate"].psi, ra["ate"].support.label)
except Exception as x:
    print("analytic vs tmle RAISES", type(x).__name__, str(x)[:200])

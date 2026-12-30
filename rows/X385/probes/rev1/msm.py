"""LTMLE(msm=) with an indicator of a rule whose treated followers hold one outcome value.
usage: msm.py KIND SHARE DRAWS.  yn: risk .03 in the level, .2 elsewhere.  huge: 1000 with probability
.005 in the level, a gamma cost of mean 5 elsewhere."""
import sys, warnings, collections
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from cleverly.longitudinal import LTMLE, DynamicRegimen
from cleverly.msm import MSM
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
kind, q, B = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
n, c = 400, collections.Counter()
rule = DynamicRegimen("rule", (lambda h: (h["W"] > 1 - q).astype(float),), rule_kind="known")
def design(regimen, *rest, **kw):
    lab = getattr(regimen, "label", regimen); k = n
    return np.column_stack([np.ones(k), np.full(k, float(lab == "rule"))])
truth = q * (.03 - .2) if kind == "yn" else 0.0
for s in range(B):
    g = np.random.default_rng(s)
    w = g.uniform(size=n); a = g.binomial(1, .5, n)
    y = g.binomial(1, np.where(a == 1, .03, .2)) * 1.0 if kind == "yn" else np.where(a == 1, 1000.0 * g.binomial(1, .005, n), np.round(g.gamma(2, 2.5, n), 2))
    on = (w > 1 - q) & (a == 1)
    if np.ptp(y[on]): continue
    try:
        r = LTMLE({"never": 0, "rule": rule}, outcome_learner=Lin(), treatment_learner=Log(), n_folds=1, random_state=0,
            msm=MSM(design=design, terms=("(intercept)", "rule"), link="identity", design_kind="known"),
            **({} if kind == "yn" else {"q_bounds": (-1.0, 3000.0)})).fit(pd.DataFrame(dict(W=w, A=a, Y=y)), outcome="Y", treatment=["A"], baseline=["W"], time_varying=[[]])
    except Exception as x:
        c[type(x).__name__ + str(x)[:90]] += 1; continue
    e = next(v for k, v in r.estimates.items() if "[rule" in k)
    hit = abs(e.psi - truth) <= 1.96 * e.plugin_std_error
    c[(e.inference, "covers" if hit else "misses")] += 1
print(sys.argv[1:], dict(c))

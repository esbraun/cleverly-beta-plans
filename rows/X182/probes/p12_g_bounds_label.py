"""X182 probe 12: does a user g_bounds that truncates the propensity far inside any studied
setting move the support label? (input from X163). The ATE of a fit truncated at (0.2, 0.8)
targets a different, truncated functional; its bias is first order when g crosses the bounds.
Run: PYTHONPATH=. .venv/bin/python <this file>
"""
import warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression as L
import cleverly as cl
warnings.simplefilter("ignore")
rng = np.random.default_rng(0)
n = 4000
W = rng.normal(size=n)
g = 1 / (1 + np.exp(-2.0 * W))           # strong confounding: g spans (0.02, 0.98)
A = rng.binomial(1, g)
Y = rng.binomial(1, 1 / (1 + np.exp(-(0.5 * A + 1.5 * W))))
truth = np.mean(1 / (1 + np.exp(-(0.5 + 1.5 * W))) - 1 / (1 + np.exp(-(1.5 * W))))
f = pd.DataFrame({"W": W, "A": A, "Y": Y})
eff = cl.CausalStudy(f, design=cl.PointTreatment(outcome="Y", treatment="A", adjustment=("W",))).identify(cl.ATE(reference=0))
print("share of g outside (0.2,0.8):", np.mean((g < .2) | (g > .8)).round(3), "truth", round(truth, 4))
for gb in ("auto", (0.01, 0.99), (0.1, 0.9), (0.2, 0.8), 0.3):
    for cf in (True, False):
        r = eff.estimate(outcome_learner=L(C=np.inf, max_iter=500), treatment_learner=L(C=np.inf, max_iter=500), g_bounds=gb, cross_fit=cf, random_state=1)
        e = r["ate"]
        print(f"g_bounds={gb!s:12s} cross_fit={cf!s:5s} ate={e.psi:.4f} ci=({e.ci[0]:.4f},{e.ci[1]:.4f}) label={e.support.label} row={e.support.row} q={r.config.support_key.qualifiers if hasattr(r.config,'support_key') else ''}")

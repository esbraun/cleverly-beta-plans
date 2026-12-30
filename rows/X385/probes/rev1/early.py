"""Horizon 2 of an iterated-mean survival fit of a static regimen, on draws in which no follower has the
event at visit 1 and some have it at visit 2.  usage: early.py EST H1 H2 DRAWS"""
import sys, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from cleverly.longitudinal import LTMLE, SDR
from cleverly.longitudinal.sequential import constant_nodes
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
est, h1, h2, B = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
n, out, model = 400, [], {}
if est == "hazard": est, model = "ltmle", {"survival_model": "hazard"}
for s in range(B):
    g = np.random.default_rng(s)
    w = g.normal(size=n); a = g.binomial(1, .5, n)
    y1 = g.binomial(1, np.where(a == 1, h1, .1)); y2 = np.where(y1 == 1, np.nan, g.binomial(1, np.where(a == 1, h2, .1)))
    if y1[a == 1].any() or not np.nansum(y2[a == 1]): continue
    f = pd.DataFrame(dict(W=w, A=a, Y1=y1 * 1.0, Y2=y2))
    r = {"ltmle": LTMLE, "sdr": SDR}[est]({"always": 1}, outcome_learner=Log() if model else Lin(), treatment_learner=Log(), n_folds=1, random_state=0, **model).fit(
        f, outcome=["Y1", "Y2"], treatment="A", baseline=["W"], time_varying=[[], []])
    e = next(v for k, v in r.estimates.items() if "t=2" in k)
    fit = next(v for v in r.fits.values() if v.horizon == 2)
    lo, hi = e.plugin_interval; x = 1 - (1 - h1) * (1 - h2)
    out.append((e.supplies_inference, lo <= x <= hi, e.psi / x, e.plugin_std_error, bool(constant_nodes(fit))))
o = np.array(out, float)
print(sys.argv[1:], "draws", len(o), "shown, covers, psi/truth, se, flagged:", o.mean(0).round(3))

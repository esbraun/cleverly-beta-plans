"""One visit: TMLE of a treatment rule whose own treated rows hold one value while the arm varies.
usage: point_rule.py cost|yn DRAWS"""
import sys, warnings, collections
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from cleverly.estimators.tmle import TMLE
from cleverly.interventions import Rule, Static
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
kind, B = sys.argv[1], int(sys.argv[2]); q, n = .3, 400
got = collections.defaultdict(list); why = collections.Counter()
for s in range(B):
    g = np.random.default_rng(s)
    w = g.uniform(size=n); a = g.binomial(1, .5, n); hi = w > 1 - q
    y = g.binomial(1, np.where(a * hi == 1, .05, .2)) * 1.0 if kind == "yn" else np.where(a * hi == 1, 1000.0 * g.binomial(1, .01, n), g.gamma(2, 2.5, n).round(2))
    if np.ptp(y[a * hi == 1]): continue
    x = q * (.05 if kind == "yn" else 10) + (1 - q) * (.2 if kind == "yn" else 5)
    r = TMLE(interventions=[Rule(lambda d: np.where(d["W"] > 1 - q, 1, 0), name="rule", rule_kind="known"), Static(0)], outcome_learner=Log() if kind == "yn" else Lin(), treatment_learner=Log(),
             cross_fit=False, random_state=0, **({} if kind == "yn" else {"q_bounds": (0, 3000)})).fit(pd.DataFrame(dict(W=w, A=a, Y=y)), outcome="Y", treatment="A", covariates=["W"])
    r = r.single() if hasattr(r, "single") else r
    k = next(k for k in r.estimates if "rule" in k and "vs" not in k and "-" not in k); e = r.estimates[k]
    got[k].append(abs(e.psi - x) <= 1.96 * e.plugin_std_error); why[(e.inference, e.supplies_inference)] += 1
print(kind, {k: (len(v), round(float(np.mean(v)), 3)) for k, v in got.items()}, dict(why))

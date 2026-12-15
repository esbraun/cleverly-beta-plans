"""X179 p04: inverse-weight calibration contract and cost (P12, P13, P15, P16).

Binary-treatment ATE, p covariates, logistic nuisances (scalable). Times the fit,
nuisance_models() and inverse_weight_calibration(); checks the seeded default reads the same
p-values as nuisance_models(), that passed is never True, the draws refusals, and peak RSS.
Run: python -I p04_weight_calibration.py n p
"""

import sys, time, resource, warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE
from cleverly.validation import inverse_weight_calibration

n = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
p = int(sys.argv[2]) if len(sys.argv) > 2 else 5
rng = np.random.default_rng(7)
w = rng.standard_normal((n, p))
a = (rng.uniform(size=n) < 1 / (1 + np.exp(-(0.5 * w[:, 0] - 0.3 * w[:, 1])))).astype(int)
y = (rng.uniform(size=n) < 1 / (1 + np.exp(-(-0.2 + 0.5 * a + 0.5 * w[:, 1] - 0.2 * w[:, 2])))).astype(float)
cols = [f"W{j}" for j in range(p)]
f = pd.DataFrame(w, columns=cols).assign(A=a, Y=y)
s = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=cols))
lr = LogisticRegression(max_iter=1000)
rss = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
t0 = time.time()
r = s.estimate(ATE(), outcome_learner=lr, treatment_learner=lr, random_state=1)
print(f"n={n} p={p} fit {time.time()-t0:.1f}s rss {rss():.0f} MB")
t0 = time.time()
nm = r.diagnostics.nuisance_models()
print(f"nuisance_models {time.time()-t0:.1f}s rss {rss():.0f} MB")
wc = getattr(nm, "weight_calibration", None)
t0 = time.time()
iw = inverse_weight_calibration(r)
print(f"inverse_weight_calibration {time.time()-t0:.1f}s rss {rss():.0f} MB")
print("type", type(iw).__name__, "seed", getattr(iw, "seed", None))
members = getattr(iw, "tests", None) or ()
print("reference", iw.reference, "draws", iw.draws, "family", iw.family_size, "omissions", iw.omissions)
for m in members:
    print(" member", getattr(m, "name", "?"), "p", getattr(m, "p_value", None), "passed", getattr(m, "passed", None),
          "reference", getattr(m, "reference", None), "draws", getattr(m, "draws", None))
if wc is not None:
    same = [getattr(a_, "p_value", None) for a_ in getattr(wc, "tests", ())] == [getattr(b, "p_value", None) for b in members]
    print("same p-values as nuisance_models():", same)
print("any passed=True:", any(getattr(m, "passed", None) is True for m in members))
for d in (0, 5, -1):
    try:
        out = inverse_weight_calibration(r, draws=d)
        print(f"draws={d}: ok", [getattr(m, "reference", None) for m in getattr(out, "tests", ())][:2], out.reference, out.draws)
    except Exception as e:
        print(f"draws={d}: {type(e).__name__}: {str(e)[:160]}")

import sys, warnings
import numpy as np, pandas as pd
sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.longitudinal import LTMLE, LongitudinalData
from tests.studies.fractional_glm import QuasiBinomialGLM
rng = np.random.default_rng(1)
n = 600
w = rng.integers(0, 2, n); a = rng.binomial(1, 0.5, n)
t = rng.integers(1, 5, n).astype(float)  # 1..4
# arm 0 has no event at times 1 and 2
e = rng.binomial(1, 0.6, n)
e[(a == 0) & (t <= 2)] = 0
frame = pd.DataFrame({"time": t, "event": e, "A": a, "W": w})
data = LongitudinalData.from_time_to_event(frame, time="time", event="event", treatment="A", baseline=["W"], grid=[1,2,3,4])
for out in (LinearRegression(), QuasiBinomialGLM()):
    for folds in (1, 2):
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            r = LTMLE({"t": 1, "c": 0}, n_folds=folds, random_state=0, outcome_learner=out, pseudo_learner=out, treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000)).fit(data)
        print(type(out).__name__, folds, [(k, round(v.psi, 6), round(v.std_error, 6)) for k, v in r.estimates.items() if "c @" in k], [str(c.message)[:60] for c in caught if "onverg" in str(c.message)][:2])
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    print(r.summary())
    print(r["risk_regimen[c @ t=1]"].pvalue, r["risk_regimen[c @ t=1]"].ci)
    print(r.diagnostics.nuisance_models().omissions)
print([str(c.message)[:100] for c in caught])

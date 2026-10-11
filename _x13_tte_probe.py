import sys

import numpy as np
import pandas as pd

sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")
import cleverly  # noqa: E402

assert "beta-x13" in cleverly.__file__, cleverly.__file__
from sklearn.linear_model import LinearRegression, LogisticRegression  # noqa: E402

from cleverly import CausalStudy, RegimeContrast, TimeToEvent  # noqa: E402
from cleverly.longitudinal import LTMLE, LongitudinalData  # noqa: E402

rng = np.random.default_rng(3)
n = 800
w1 = rng.integers(0, 2, n)
w2 = rng.integers(0, 4, n)
a = rng.binomial(1, 0.3 + 0.3 * w1)
T = rng.geometric(0.15 + 0.05 * w1 - 0.05 * a)
C = rng.geometric(0.06, n) + 0
time = np.minimum(T, C).astype(float)
ftype = (T <= C).astype(int)
frame = pd.DataFrame({"ftime": time, "ftype": ftype, "arm": a, "W1": w1, "W2": w2})
data = LongitudinalData.from_time_to_event(
    frame, time="ftime", event="ftype", treatment="arm", baseline=["W1", "W2"]
)
print(data, data.time_grid[:5], data.censoring_names[:3])
t2, e2 = data.to_time_to_event()
K = data.n_times
expect_t = np.where(time > K, K, time)
expect_e = np.where(time > K, 0, ftype)
print("roundtrip", np.array_equal(t2, expect_t), np.array_equal(e2, expect_e))
learners = dict(
    outcome_learner=LinearRegression(),
    treatment_learner=LogisticRegression(max_iter=1000),
    censoring_learner=LogisticRegression(max_iter=1000),
)
res = LTMLE({"t": 1, "c": 0}, n_folds=1, horizons=[1, 3, 5], **learners).fit(data)
print(res.to_frame()[["name", "psi"]].head(8) if "name" in res.to_frame() else res.to_frame().iloc[:, :4])
print(res.curve().head())
print(res.to_frame().columns.tolist())

# declared grid with off-grid events and on-grid censoring
frame2 = frame.copy()
frame2["ftime"] = np.where(frame2.ftype == 1, frame2.ftime - 0.5, frame2.ftime * 2)
design = TimeToEvent(time="ftime", event="ftype", treatment="arm", baseline=["W1", "W2"], grid=[2, 4, 6, 8, 10])
study = CausalStudy(frame2, design=design)
eff = study.identify(RegimeContrast(regimens={"t": 1, "c": 0}, reference="c", horizons=[4, 10]))
r2 = eff.estimate(**learners) if False else None
from cleverly import TMLEMethod  # noqa: E402
print(study.data)
print(eff.functional.treatment, eff.functional.history)
r2 = study.estimate(RegimeContrast(regimens={"t": 1, "c": 0}, reference="c", horizons=[4, 10]), method=TMLEMethod(**learners, cross_fitting=False) if False else "tmle")

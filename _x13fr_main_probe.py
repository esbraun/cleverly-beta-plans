import warnings
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
import cleverly
print(cleverly.__file__)
assert "_x13fr_main" in cleverly.__file__
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, RegimeContrast, RegimeMean, TimeToEvent
rng = np.random.default_rng(1); n = 600
w = rng.integers(0, 2, n); a = rng.binomial(1, 0.5, n)
time = rng.integers(1, 5, n).astype(float); event = rng.binomial(1, 0.6, n)
event[(a == 0) & (time <= 2)] = 0
frame = pd.DataFrame({"time": time, "event": event, "A": a, "W": w})
design = TimeToEvent(time="time", event="event", treatment="A", baseline=["W"], grid=[1, 2, 3, 4])
for est in (RegimeContrast(regimens={"treated": 1, "control": 0}, reference="control"), RegimeMean(regimens={"treated": 1, "control": 0})):
    out = CausalStudy(frame, design=design).estimate(est, cross_fit=False, outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000))
    print(type(est).__name__, "ok", {k: round(v.std_error, 4) for k, v in out.estimates.items()})
    print("bands", None if out.simultaneous is None else {k: tuple(round(x,4) for x in v) for k, v in out.simultaneous.bands.items()})

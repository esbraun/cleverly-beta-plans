"""X13 impl review probe 2: a grid node with no event among an arm's followers."""

import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

import cleverly
from cleverly import CausalStudy, RegimeContrast, TimeToEvent
from cleverly.longitudinal import LTMLE, LongitudinalData

assert "beta-x13" in cleverly.__file__, cleverly.__file__
warnings.simplefilter("ignore")

rng = np.random.default_rng(1)
n = 600
w = rng.integers(0, 2, n)
a = rng.binomial(1, 0.5, n)
# event times: none in (0, 1] for arm 0; arm 1 has some
t = rng.integers(2, 6, n).astype(float)
t[(a == 1) & (rng.random(n) < 0.2)] = 1.0
ev = rng.binomial(1, 0.7, n)
# censoring on grid: censored units get a grid time
frame = pd.DataFrame({"ftime": t, "ftype": ev, "arm": a, "W": w})
for tag, learner in [("logistic", LogisticRegression(max_iter=1000)), ("linear", LinearRegression())]:
    try:
        result = LTMLE(
            {"t": 1, "c": 0},
            n_folds=1,
            outcome_learner=learner,
            treatment_learner=LogisticRegression(max_iter=1000),
            censoring_learner=LogisticRegression(max_iter=1000),
        ).fit(LongitudinalData.from_time_to_event(frame, time="ftime", event="ftype", treatment="arm", baseline=["W"]))
        print(tag, "OK", {k: round(v.psi, 4) for k, v in result.estimates.items() if "c @" in k})
    except Exception as error:  # noqa: BLE001
        print(tag, "RAISED", type(error).__name__, str(error)[:300])

# R11 / binning spot checks
for grid, times, codes in [
    ([1, 2, 3], [0.5, 2, 3, 1], [0, 1, 1, 1]),  # censoring below g1 off grid
    ([1, 2, 3], [1.5, 2, 3, 4], [1, 0, 1, 0]),  # off-grid event ok
    ([1, 2, 3], [3.5, 2, 3, 1], [0, 1, 1, 1]),  # censoring past gK
    ([1, 2, 3], [2, 2, 3, 1], [0, 1, 1, 1]),  # tie at g2
]:
    f = pd.DataFrame({"ftime": times * 5, "ftype": codes * 5, "arm": [0, 1] * 10, "W": [0, 1, 1, 0] * 5})
    try:
        d = LongitudinalData.from_time_to_event(f, time="ftime", event="ftype", treatment="arm", baseline=["W"], grid=grid)
        tt, cc = d.to_time_to_event()
        print(grid, times, codes, "->", tt[:4], cc[:4], "C", None if d.censoring is None else d.censoring[:4] if hasattr(d, 'censoring') else '')
        print("   uncensored", d.uncensored[:4].tolist(), "event", d.event[:4].tolist())
    except Exception as error:  # noqa: BLE001
        print(grid, times, codes, "RAISED", type(error).__name__, str(error)[:200])

# TimeToEvent._check_prepared: default-grid design accepts a container with another grid
f = pd.DataFrame({"ftime": [1, 2, 3, 3, 1, 2, 3, 2, 1, 3] * 4, "ftype": [1, 0, 1, 0, 1, 1, 0, 1, 0, 1] * 4, "arm": [0, 1] * 20, "W": [0, 1, 1, 0, 1] * 8})
d = LongitudinalData.from_time_to_event(f, time="ftime", event="ftype", treatment="arm", baseline=["W"], grid=[2, 3])
try:
    TimeToEvent(time="ftime", event="ftype", treatment="arm", baseline=["W"]).prepare(d)
    print("default-grid design accepted a grid=[2,3] container")
except Exception as error:  # noqa: BLE001
    print("refused", error)
f2 = f.copy()
f2.loc[f2.index[::7], "ftype"] = 2
d2 = LongitudinalData.from_time_to_event(f2, time="ftime", event="ftype", treatment="arm", baseline=["W"])
try:
    TimeToEvent(time="ftime", event="ftype", treatment="arm", baseline=["W"], causes={1: "relapse", 2: "death"}).prepare(d2)
    print("causes-map design accepted a causes=None container; labels", d2.cause_labels)
except Exception as error:  # noqa: BLE001
    print("refused", error)

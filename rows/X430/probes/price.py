"""Width diagnostic only. Balanced paths. No registered draws."""
from time import process_time
from unittest.mock import patch
import warnings

import numpy as np
import pandas as pd
from cleverly.inference import _hidden as h
from cleverly.longitudinal import DynamicRegimen, LTMLE
from sklearn.dummy import DummyClassifier, DummyRegressor

warnings.simplefilter("ignore")
seed = 430801739
start = process_time()


def draw(k, n, risk, j):
    i = np.arange(n)
    s = i % 2
    rng = np.random.default_rng([seed, k, n, int(100*risk), j, 71])
    frame = pd.DataFrame(dict(S=s, Y=rng.binomial(1, risk, n)))
    cols = list("ABC"[:k])
    for t, col in enumerate(cols):
        frame[col] = (i >> (t+1)) % 2
    tail = (1,) * (k-1)
    mix = DynamicRegimen("mix", (lambda h: np.asarray(h["S"]), *tail), rule_kind="known")

    def fit():
        return LTMLE(
            {"mix": mix, "fixed": (0, *tail)}, reference="fixed",
            n_folds=1, random_state=seed, simultaneous=False,
            outcome_learner=DummyClassifier(), treatment_learner=DummyClassifier(),
            pseudo_learner=DummyRegressor(),
        ).fit(frame, treatment=cols, baseline=["S"], outcome="Y").estimates

    a = fit()
    key, = [name for name in a if name.startswith("ate_")]
    e = a[key]
    if not e.supplies_inference:
        return [0, 0, 0, 0]
    if not e._restored:
        return [1, 0, 0, 0]
    x, z = [a[f"ey_regimen[{name}]"]._record for name in ("mix", "fixed")]
    # Only charge once when the flat level is exactly S=1 under mix,
    # and the other two follower cells both vary.
    u = x.final_score != 0
    v = z.final_score != 0
    if any(np.ptp(frame.Y.to_numpy()[m]) == 0 for m in (u & v, v & ~u)):
        return [1, 1, 0, 0]
    assert np.ptp(frame.Y.to_numpy()[u & ~v]) == 0
    amounts = [b for *_, b in h._full_levels(x, z, .05, (1., -1.), (1, 0))]
    full, = amounts
    floor = h.hidden_variance(x, z, .05)
    assert np.isclose(e._added, (np.sqrt(full)+np.sqrt(floor))**2)
    assert np.isclose(np.sum(abs(x.final_score[u & ~v])), n/2)
    with patch("cleverly.inference.influence.hidden_variance", return_value=max(full, floor)):
        trial = fit()[key]
    assert trial.psi == e.psi and trial.supplies_inference
    return [1, 1, 1, 1 - np.ptp(trial.ci)/np.ptp(e.ci)]


for k in (2, 3):
    for n, p in ((2400, .30), (480, .30), (480, .10), (240, .10), (240, .05)):
        m = n // 2**(k+1)
        flat = p**m + (1-p)**m
        rows = np.array([draw(k, n, p, j) for j in range(40)])
        print(k, n, p, "flat, isolated", flat, flat*(1-flat)**2,
              "shown restored priced", rows[:, :3].sum(0),
              "mean max", rows[:, 3].mean(), rows[:, 3].max(), flush=True)
print("CPU seconds", process_time()-start)

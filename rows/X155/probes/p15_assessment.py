"""X155 p15: TR "Diagnostics, assessment and persistence" on a direct point ATE (n = 800).

representer_frame columns, plotting.weights, covariate_balance (no null band, band_note
redirect), and that no report or plot fits a treatment model (every sklearn fit is logged).
  $PY rows/X155/probes/p15_assessment.py
"""
import time
import warnings

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator
from sklearn.linear_model import LogisticRegression

from cleverly import ATE, CausalStudy, PointTreatment, plotting
from cleverly.sensitivity.balance import covariate_balance

warnings.simplefilter("ignore")
r = np.random.default_rng(3)
n = 800
w1, w2 = r.uniform(-1, 1, n), r.uniform(-1, 1, n)
z = r.binomial(1, 0.5, n).astype(float)
a = r.binomial(1, 1 / (1 + np.exp(-(0.7 * w1 - 0.4 * w2 + 0.3 * z))))
y = r.binomial(1, 1 / (1 + np.exp(-(-0.2 + 0.7 * a + w1 * w2 + 0.3 * z))))
f = pd.DataFrame(dict(Y=y, A=a, W1=w1, W2=w2, Z=z))
e = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "Z"))).identify(ATE())
res = e.estimate("riesz_tmle", outcome_learner=LogisticRegression(max_iter=1000), random_state=0)
print(res.to_frame()[["psi", "std_err", "support"]].to_string())

fits = []
original = LogisticRegression.fit


def logged(self, X, y, *args, **kwargs):
    fits.append((type(self).__name__, np.shape(X), sorted(np.unique(y))[:3]))
    return original(self, X, y, *args, **kwargs)


LogisticRegression.fit = logged
frame = res.diagnostics.nuisance_models().representer_frame()
print("frame columns", list(frame.columns))
print(frame[["member", "loss_fitted", "loss_zero", "loss_cell", "balance", "ess_share", "dictionary", "tuning"]].to_string())
for name, call in [
    ("plotting.weights", lambda: plotting.weights(res)),
    ("covariate_balance", lambda: covariate_balance(res)),
    ("summary", lambda: res.summary()),
    ("plot", lambda: res.plot()),
]:
    t0 = time.perf_counter()
    figs = len(plt.get_fignums())
    try:
        out = call()
        text = type(out).__name__
        if name == "covariate_balance":
            text += f" band_note={getattr(out, 'band_note', None)!r}"
            table = getattr(out, "table", None)
            if table is not None:
                text += f" columns={list(table.columns)}"
    except Exception as exc:  # noqa: BLE001
        text = f"{type(exc).__name__}: {str(exc)[:300]}"
    print(f"{name}: {time.perf_counter() - t0:.1f}s open figs +{len(plt.get_fignums()) - figs} {text[:600]}")
print("sklearn fits during reports:", fits)

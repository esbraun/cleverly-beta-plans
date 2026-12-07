"""Palette rule (_core.PALETTE): a series in slot 3 (#1baf7a, below 3:1 on white) always carries a
direct label. Draws three-series figures and lists, per figure, whether a text artist in slot 3's
colour (or naming the series) exists. Run from the cleverly-tmle clone."""
import warnings
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import to_hex
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.datasets import make_longitudinal_survival
from cleverly.longitudinal import LTMLE
from cleverly.estimators.dose_response import DoseResponse, DoseResponseTMLE
import cleverly.plotting as P
warnings.simplefilter("ignore")
SLOT3 = P.PALETTE[2]

def audit(label, fig):
    for ax in fig.axes:
        def colours(a):
            c = a.get_color() if hasattr(a, "get_color") and not hasattr(a, "get_edgecolor") else a.get_edgecolor()
            arr = np.asarray(c, dtype=object)
            if isinstance(c, str):
                return [c]
            arr = np.atleast_2d(np.asarray(c, float))
            return [tuple(row) for row in arr if row.size in (3, 4)]
        series = [a for a in ax.get_lines() + list(ax.collections) if any(to_hex(c) == SLOT3 for c in colours(a))]
        if not series:
            continue
        texts = [t.get_text() for t in ax.texts if to_hex(t.get_color()) == SLOT3]
        leg = ax.get_legend() or (fig.legends[0] if fig.legends else None)
        legtexts = [t.get_text() for t in leg.get_texts()] if leg else []
        print(f"{label:38s} panel '{ax.get_title(loc='left')[:28]}': slot-3 artists {len(series)}, slot-3 direct labels {texts}, key {legtexts[:4]}")
    plt.close("all")

frame, _ = make_longitudinal_survival(n=400, seed=0)
r = LTMLE({"always": 1, "never": 0, "first only": [1, 0]}, n_folds=1, outcome_learner=LinearRegression(),
          treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000)).fit(
    frame, outcome=["Y1", "Y2"], treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
audit("LTMLE three regimens: curve", P.curve(r))
rng = np.random.default_rng(0); n = 600
w = rng.normal(size=n); dose = rng.normal(2.5 + 0.6 * w, 1.2)
y = rng.binomial(1, expit(-1 + 0.5 * dose - 0.08 * dose * dose + 0.4 * w))
dr = DoseResponseTMLE(DoseResponse.spanning((1.0, 4.0), 5, fractions=(0.15, 0.25, 0.35)), outcome_learner=LogisticRegression(),
                      treatment_learner=LogisticRegression(), random_state=0, n_folds=2).fit(
    pd.DataFrame({"Y": y, "A": dose, "W": w}), outcome="Y", treatment="A", covariates=["W"])
audit("dose response three bandwidths: curve", P.curve(dr))
audit("forest of three fits", P.forest(r, r, r))
fig = P.curve(r)
print("all texts on the first panel and figure:", [(t.get_text(), to_hex(t.get_color())) for t in fig.axes[0].texts + fig.texts][:12])

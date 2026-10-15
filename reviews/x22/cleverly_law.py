"""Run the X22 (h) exact law through cleverly TMLE at main (g on W1 via an oracle)."""

import sys

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator

from cleverly.estimators.tmle import TMLE

m = 64
rows = []
for w1 in (0, 1):
    for z in (0, 1):
        g0 = 0.25 + 0.25 * w1 + 0.25 * z
        n1 = int(round(4 * m * g0))
        n_cell = 4 * m
        for a, cnt in ((1, n1), (0, n_cell - n1)):
            y = 0.2 + 0.3 * a + 0.2 * w1
            rows += [(w1, z, a, y)] * cnt
df = pd.DataFrame(rows, columns=["W1", "Z", "A", "Y"])
print("rows", len(df))
k_name = sys.argv[1] if len(sys.argv) > 1 else "Z"
qb = None if (len(sys.argv) > 2 and sys.argv[2] == "auto") else (0.0, 1.0)
fl = sys.argv[3] if len(sys.argv) > 3 else "logistic"


class G(BaseEstimator):
    def fit(self, X, y, sample_weight=None):
        self.classes_ = np.array([0.0, 1.0])
        return self

    def predict_proba(self, X):
        X = np.asarray(X, float)
        p = 0.375 + 0.25 * X[:, 0]
        return np.column_stack([1 - p, p])


class Qk(BaseEstimator):
    def fit(self, X, y, sample_weight=None):
        return self

    def predict(self, X):
        X = np.asarray(X, float)
        a, w1, z = X[:, 0], X[:, 1], X[:, 2]
        k = z if k_name == "Z" else w1
        return 0.2 + 0.3 * a + 0.2 * w1 + 0.1 * k


est = TMLE(
    outcome_learner=Qk(),
    treatment_learner=G(),
    cross_fit=False,
    q_bounds=qb,
    fluctuation=fl,
    g_bounds=(0.01, 0.99),
    family="gaussian" if False else "auto",
)
res = est.fit(df, outcome="Y", treatment="A", covariates=["W1", "Z"]).single()
psi0 = 0.5 + 0.2 * 0.5
print("ey1 error %.7f" % (float(res.estimates["ey1"].psi) - psi0))

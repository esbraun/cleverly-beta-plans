"""Record the designs each learner of an LTMLE MTP fit receives (scratch probe)."""

import numpy as np
import pandas as pd
from scipy.stats import norm, truncnorm
from sklearn.base import BaseEstimator
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.interventions import ModifiedPolicy, Piece, Shift, Support
from cleverly.longitudinal import LTMLE, SDR

LOG = []


class Rec(BaseEstimator):
    def __init__(self, tag="", kind="clf"):
        self.tag = tag
        self.kind = kind

    def fit(self, X, y, sample_weight=None):
        X = np.asarray(X, float)
        LOG.append((self.tag, "fit", X.shape, np.round(X[:2], 3).tolist(), np.unique(y)[:5].tolist()))
        if self.kind == "clf":
            self.m_ = LogisticRegression(max_iter=200).fit(X, y)
            self.classes_ = self.m_.classes_
        else:
            self.m_ = LinearRegression().fit(X, y)
        return self

    def predict_proba(self, X):
        LOG.append((self.tag, "proba", np.asarray(X).shape))
        return self.m_.predict_proba(X)

    def predict(self, X):
        LOG.append((self.tag, "pred", np.asarray(X).shape))
        return self.m_.predict(X)


rng = np.random.default_rng(1)
n = 400
w1 = truncnorm.rvs(-2.5, 2.5, size=n, random_state=rng)
w2 = rng.integers(0, 2, n).astype(float)
u = 6 + 2 * w2
a1 = rng.uniform(0, u)
l2 = rng.binomial(1, 0.5, n).astype(float)
a2 = rng.uniform(0, u)
atom = rng.random(n) < 0.25
a2 = np.where(atom, 3.0, a2)
y = rng.binomial(1, 0.5, n).astype(float)
frame = pd.DataFrame({"W1": w1, "W2": w2, "A1": a1, "L2": l2, "A2": a2, "Y": y})


def upper(h):
    return 6.0 + 2.0 * np.asarray(h["W2"], float)


sup = Support(0.0, upper)
p5 = ModifiedPolicy(
    "p5",
    pieces=(
        Piece(-np.inf, 3 / 0.65, to_atom=3.0),
        Piece(3 / 0.65, np.inf, lambda a, h: 0.65 * a, lambda b, h: b / 0.65, lambda b, h: np.full_like(b, 1 / 0.65)),
    ),
    policy_kind="known",
)
from cleverly.longitudinal import DynamicRegimen

for ratio in ("density", "classifier"):
    LOG.clear()
    est = LTMLE(
        {"natural": Shift(0.0, None), "p5": DynamicRegimen("p5", (Shift(0.0, None), p5))},
        reference="natural",
        outcome_learner=Rec("Q"),
        pseudo_learner=Rec("pseudo", "reg"),
        treatment_learner=Rec("g"),
        n_folds=1,
        g_bounds=(0.001, 1.0),
        density_bins=20,
        ratio=ratio,
        simultaneous=False,
        random_state=0,
    )
    res = est.fit(
        frame,
        outcome="Y",
        treatment=["A1", "A2"],
        baseline=["W1", "W2"],
        time_varying=[[], ["L2"]],
        continuous_treatment={"A1": sup, "A2": sup},
        dose_atoms={"A2": (3.0,)},
    )
    print(ratio)
    seen = set()
    for entry in LOG:
        key = (entry[0], entry[1], entry[2][1] if len(entry[2]) > 1 else None)
        if key in seen:
            continue
        seen.add(key)
        print("  ", entry)
    print(res["ate_regimen[p5 vs natural]"].psi, res.fits["p5"].node_ratio[:3])

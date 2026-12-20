"""Two fixed L-S examples, six fits. No repeated-sampling inference."""
import sys
from pathlib import Path

import cleverly
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.linear_model import LogisticRegression
from cleverly.longitudinal import LTMLE, LongitudinalData, SurvivalDRTMLE

assert Path(cleverly.__file__).resolve().is_relative_to(Path(sys.argv[1]).resolve() / "src")


def glm():
    return LogisticRegression(C=1e6, max_iter=2000)


class DropW2(ClassifierMixin, BaseEstimator):
    def fit(self, X, y, sample_weight=None):
        self.fit_ = glm().fit(np.asarray(X)[:, [0, 2]], y, sample_weight=sample_weight)
        self.classes_ = self.fit_.classes_
        return self

    def predict_proba(self, X):
        return self.fit_.predict_proba(np.asarray(X)[:, [0, 2]])


def example(known, seed, n=1000):
    rng = np.random.default_rng(seed)
    x, z = rng.normal(size=(2, n))
    a = rng.binomial(1, np.full(n, .5) if known else expit(.6*x + .3*z)).astype(float)
    c = expit(-2.5 + .4*x + .6*z)
    t, e, alive = np.full(n, 5.), np.zeros(n, int), np.ones(n, bool)
    for k in range(1, 6):
        hit = alive & (rng.random(n) < expit(-2 + .5*a - x + 2*z + .1*k))
        t[hit], e[hit] = k, 1
        alive &= ~hit
        if k < 5:
            lost = alive & (rng.random(n) < c)
            t[lost] = k
            alive &= ~lost
    df = pd.DataFrame(dict(W1=x, W2=z, A=a, time=t, event=e))
    kw = {}
    if known:
        df["p1"] = df["p0"] = .5
        for k in range(1, 5):
            df[f"r{k}"] = 1 - c
        kw.update(treatment_probabilities={1: "p1", 0: "p0"},
                  censoring_probabilities={float(k): f"r{k}" for k in range(1, 5)})
    return LongitudinalData.from_time_to_event(
        df, time="time", event="event", baseline=["W1", "W2"], treatment="A",
        grid=[1., 2., 3., 4., 5.], **kw)


for known, seed in [(False, 90431), (True, 90432)]:
    data = example(known, seed)
    print("known", known, "seed", seed, "expect empty = hazard numerically;",
          "G51 equivalent if all declared" if known else "empty should cite hazard evidence")
    for tag, cls, opts in [("hazard", LTMLE, dict(survival_model="hazard", simultaneous=False)),
                           ("empty", SurvivalDRTMLE, dict(guard=())),
                           ("corrected", SurvivalDRTMLE, {})]:
        fit = cls({"a1": 1, "a0": 0}, reference="a0", horizons=[5.],
                  outcome_learner=DropW2() if known else glm(), treatment_learner=glm(),
                  censoring_learner=glm(), n_folds=10, random_state=0, max_iter=200,
                  g_bounds=(.01, 1.), **opts).fit(data)
        rd = fit["ate_regimen[a1 vs a0 @ t=5]"]
        print(tag, "drift", fit.drift is not None, rd.support.label, rd.support.row,
              rd.support.evidence, "RD", rd.psi, "SE", rd.std_error, "CI", rd.ci)
        for name, est in fit.estimates.items():
            if name.startswith("risk_regimen["):
                print(tag, name, est.support.label, est.support.row, est.support.evidence,
                      "risk", est.psi, "SE", est.std_error, "CI", est.ci)
        if tag == "hazard":
            ref = fit
        else:
            print("max abs differences from hazard over arms and RD (psi, SE, IC)",
                  *(max(float(np.max(np.abs(getattr(v, key) - getattr(ref[name], key))))
                        for name, v in fit.estimates.items())
                    for key in ("psi", "std_error", "influence_curve")))

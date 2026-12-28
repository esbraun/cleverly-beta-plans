"""Finding 3 as reported: K levels of 200 rows, two reference levels, seed 6."""

import sys, warnings
import numpy as np, pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.dummy import DummyClassifier
from cleverly.estimators import TMLE
from cleverly.msm import MSM

warnings.simplefilter("ignore")


class Known(RegressorMixin, BaseEstimator):
    def fit(self, X, y, sample_weight=None):
        self.f_ = 1
        return self

    def predict(self, X):
        X = np.asarray(X, float)
        return np.where(X[:, 1] == 0, 5e-4, 1.0) * np.exp(0.5 * X[:, 2]) / 5000


def run(K, m0, alpha=None):
    rng = np.random.default_rng(6)
    s = np.repeat(np.arange(K), [m0] + [200] * (K - 1)).astype(float)
    n = len(s)
    w = rng.normal(size=n)
    a = rng.binomial(1, 1 / (1 + np.exp(-0.9 * w))) * 1.0
    y = np.where(s == 0, 5e-4, 1.0) * np.exp(0.5 * w) * rng.gamma(4, 0.25, n)
    d = pd.DataFrame(dict(y=y, a=a, s=s, w=w))
    out = []
    for ref in (0, 1):
        order = [k for k in range(K) if k != ref]

        def design(arm, rows):
            c = np.asarray(rows["s"], float)
            x = np.column_stack([np.ones(len(c)), *(c == k for k in order)])
            return np.column_stack([x, float(arm) * x])

        kw = (
            {}
            if alpha is None
            else dict(
                targeting=__import__(
                    "cleverly.estimators", fromlist=["Targeting"]
                ).Targeting(submodel_alpha=alpha)
            )
        )
        r = (
            TMLE(
                outcome_learner=Known(),
                treatment_learner=DummyClassifier(),
                q_bounds=(0, 5000.0),
                cross_fit=False,
                random_state=0,
                msm=MSM(
                    design=design,
                    terms=tuple(f"t{i}" for i in range(2 * K)),
                    design_kind="known",
                ),
                **kw,
            )
            .fit(d, outcome="y", treatment="a", covariates=["s", "w"])
            .single()
        )
        E = list(r.estimates.values())
        at = np.zeros(2 * K)
        at[0] = 1
        if ref:
            at[1] = 1
        psi = at @ [e.psi for e in E]
        ic = np.column_stack([e.influence_curve for e in E]) @ at
        f = next(iter(r.fluctuations.values()))
        fl = getattr(f, "outcome_floor", None)
        out.append(
            (
                psi,
                ic.std() / n**0.5,
                f.converged,
                fl and (fl.lower, fl.few_events, fl.events),
            )
        )
    print(
        K,
        m0,
        alpha,
        *out,
        "move/SE %.3f" % ((out[1][0] - out[0][0]) / out[0][1]),
        flush=True,
    )


for K, m in ((3, 200), (21, 200), (21, 6)):
    run(K, m)
if "a" in sys.argv:
    run(21, 200, 1 - 1e-9)

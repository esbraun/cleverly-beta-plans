"""Finding 1: the mean of a low level, by how the user codes the levels.

A correct outcome model, a constant (wrong) propensity and a level whose mean is ``1 / ratio`` of the
others.  ``factor`` codes three levels by indicators and changes the level left out.  ``mixed`` codes
a two-valued V as V or V + W, with every product.

    PYTHONPATH=<tree>/src python reference_level.py factor|mixed <draws> <processes>
"""

import sys
import warnings
from multiprocessing import Pool

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.dummy import DummyClassifier

from cleverly.estimators import TMLE
from cleverly.msm import MSM

KIND = sys.argv[1]


class Poisson(RegressorMixin, BaseEstimator):
    """A log-linear mean in the levels of V, the arm and W, which is the law."""

    def _x(self, X):
        X = np.asarray(X, float)
        out = [np.ones(len(X))]
        for column in X.T:
            values = set(np.unique(column))
            out += (
                [(column == k) * 1.0 for k in (1, 2)]
                if values <= {0.0, 1.0, 2.0}
                else [column]
            )
        return np.column_stack(out)

    def fit(self, X, y, sample_weight=None):
        x, y = self._x(X), np.asarray(y, float)
        b = np.zeros(x.shape[1])
        b[0] = np.log(y.mean())
        for _ in range(50):
            m = np.exp(x @ b)
            step = np.linalg.lstsq((x * m[:, None]).T @ x, x.T @ (y - m), rcond=None)[0]
            b += np.clip(step, -2, 2)
            if np.abs(step).max() < 1e-10:
                break
        self.b_ = b
        return self

    def predict(self, X):
        return np.exp(self._x(X) @ self.b_)


def design(coding):
    def built(arm, rows):
        v, w = np.asarray(rows["V"], float), np.asarray(rows["W"], float)
        if KIND == "factor":
            order = [k for k in range(3) if k != coding]
            x = np.column_stack([np.ones(len(v)), *(v == k for k in order)]).astype(
                float
            )
        else:
            x = np.column_stack([np.ones(len(v)), v + coding * w, w, v * w])
        return np.column_stack([x, float(arm) * x])

    return built


def one(job):
    n, ratio, top, seed = job
    rng = np.random.default_rng([n, ratio, seed])
    w = rng.normal(size=n)
    v = (
        rng.choice(3, n, p=[0.5, 0.25, 0.25])
        if KIND == "factor"
        else rng.binomial(1, 0.5, n)
    ) * 1.0
    a = rng.binomial(1, 1 / (1 + np.exp(-0.9 * w))) * 1.0
    y = (
        np.where(v == 0, 1 / ratio, 1.0)
        * np.exp(0.5 * w - 0.125)
        * rng.gamma(2, 0.5, n)
    )
    frame = pd.DataFrame({"Y": y, "A": a, "V": v, "W": w})
    out = []
    for coding in (0, 1):
        p = 6 if KIND == "factor" else 8
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fit = (
                TMLE(
                    outcome_learner=Poisson(),
                    treatment_learner=DummyClassifier(),
                    cross_fit=False,
                    simultaneous=False,
                    q_bounds=(0.0, top),
                    msm=MSM(
                        design=design(coding),
                        terms=tuple("abcdefgh"[:p]),
                        design_kind="known",
                    ),
                )
                .fit(frame, outcome="Y", treatment="A", covariates=["V", "W"])
                .single()
            )
        at = np.zeros(p)
        at[0] = 1.0
        if KIND == "factor" and coding == 1:
            at[1] = 1.0  # the low level now has an indicator
        estimates = list(fit.estimates.values())
        psi = at @ [e.psi for e in estimates]
        error = (
            np.std(np.column_stack([e.influence_curve for e in estimates]) @ at)
            / n**0.5
        )
        solve = next(iter(fit.fluctuations.values()))
        # ``mixed`` reads the value at W = 0, whose truth is the projection; only the move is used.
        out.append(
            (psi * ratio - 1, error * ratio, solve.converged, solve.outcome_floor.lower)
        )
    return job[:3], out


if __name__ == "__main__":
    laws = [
        (n, r, t)
        for n in (400, 2000)
        for r, t in ((20, 50.0), (200, 50.0), (2000, 5000.0))
    ]
    jobs = [(*law, seed) for law in laws for seed in range(int(sys.argv[2]))]
    with Pool(int(sys.argv[3])) as pool:
        rows = pool.map(one, jobs, chunksize=4)
    for law in laws:
        v = np.array([r for key, r in rows if key == law], float)
        text = [
            f"coding {c}: bias {v[:, c, 0].mean() / v[:, c, 0].std():+.2f} SD, coverage "
            f"{np.mean(np.abs(v[:, c, 0]) < 1.96 * v[:, c, 1]):.2f}, solved {v[:, c, 2].mean():.2f}, "
            f"floor {np.median(v[:, c, 3]):.1e}"
            for c in (0, 1)
        ]
        move = np.abs(v[:, 0, 0] - v[:, 1, 0]) / v[:, 0 if KIND == "mixed" else 1, 1]
        print(
            law,
            " | ".join(text),
            f"| move {np.median(move):.2g} SE, at most {move.max():.2g}",
        )

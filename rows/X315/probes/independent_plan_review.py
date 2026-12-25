"""Probe for rows/X315/independent-plan-review.md. Development only, no registered stream.

Run against cleverly-tmle codex/x315-variance @ 19982e5de59 with pandas installed:
    python independent_plan_review.py gap 1 400 0.07 9600 out.csv  # also seeds 2 and 3, 350 draws
    python independent_plan_review.py weighted 1 600 0 1120 out.csv  # also seed 2
    python independent_plan_review.py read out.csv [more.csv ...]

gap       two binary covariates; P(A=1) is `low` where both are 1 and .5 elsewhere. The
          treatment model has main effects only, the outcome model is correct.
gap_right the same law with the interaction given to the treatment model (control).
weighted  law 22 of the plan.
Each draw is fitted with the block minimum forced to 20 and with the shipped guarded rule.
"""

import importlib
import sys

import numpy as np
import pandas as pd
from scipy.special import expit
from scipy.stats import norm
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.estimators import TMLE

tmle = importlib.import_module("cleverly.estimators.tmle")
shipped = tmle.variance_mechanism
state = {"guard": True, "mechanism": None}


def patched(*args, **kwargs):
    if not state["guard"]:
        kwargs["guard"] = False
    state["mechanism"] = shipped(*args, **kwargs)
    return state["mechanism"]


tmle.variance_mechanism = patched


class Outcome(RegressorMixin, BaseEstimator):
    """Correct linear outcome model. Columns arrive as A, b1, b2, x[, low]."""

    @staticmethod
    def design(X):
        X = np.asarray(X, float)
        low = X[:, 1] * X[:, 2]
        return np.column_stack([X[:, 0], X[:, 3], low, low * X[:, 0]])

    def fit(self, X, y, sample_weight=None):
        self.model_ = LinearRegression().fit(self.design(X), y, sample_weight)
        return self

    def predict(self, X):
        return self.model_.predict(self.design(X))


def draw(law, rng, low_rate, n):
    if law == "weighted":
        x = rng.uniform(-1, 1, n)
        z = 2 * rng.binomial(1, 0.5, n) - 1
        w = np.where(rng.binomial(1, 0.5, n), 1.2, 0.8)
        a = rng.binomial(1, expit(1.3 * x))
        y = rng.binomial(1, expit(-0.3 + 0.6 * a + 0.45 * x + 0.2 * z))
        return pd.DataFrame({"X": x, "Z": z, "w": w, "A": a, "Y": y})
    b1, b2 = rng.binomial(1, 0.42, n), rng.binomial(1, 0.42, n)
    x = rng.normal(size=n)
    low = b1 * b2
    a = rng.binomial(1, np.where(low == 1, low_rate, 0.5))
    y = 0.5 * a + 0.5 * x + 1.0 * low * a + rng.normal(size=n)
    return pd.DataFrame({"b1": b1, "b2": b2, "x": x, "low": low, "A": a, "Y": y})


def fit(law, data):
    common = {"random_state": 1, "cross_fit": False, "simultaneous": False, "g_bounds": "auto"}
    if law == "weighted":
        logistic = LogisticRegression(C=np.inf, max_iter=2000)
        model = TMLE(outcome_learner=logistic, treatment_learner=logistic,
                     estimands=("att", "atc"), **common)
        return model.fit(data, outcome="Y", treatment="A", covariates=["X", "Z"],
                         weights="w").single()
    covariates = ["b1", "b2", "x"] + (["low"] if law == "gap_right" else [])
    model = TMLE(outcome_learner=Outcome(), treatment_learner=LogisticRegression(C=1.0),
                 estimands=("ey1", "ate"), **common)
    return model.fit(data, outcome="Y", treatment="A", covariates=covariates).single()


def run(law, seed, draws, low_rate, n, path):
    rows = []
    for i in range(draws):
        data = draw(law, np.random.default_rng([990315, seed, i]), low_rate, n)
        for version in ("20", "guard"):
            state["guard"] = version == "guard"
            result = fit(law, data)
            total = float(state["mechanism"].mean.sum())
            for e in result.estimates.values():
                ok = e.supplies_inference
                lo, hi = e.ci if ok else e.plugin_interval
                rows.append((law, seed, i, version, e.name, e.psi,
                             e.std_error if ok else e.plugin_std_error, lo, hi,
                             str(e.inference), e.leverage.label_count if e.leverage else np.nan,
                             total))
    columns = "law seed i version target est se lo hi status K total".split()
    pd.DataFrame(rows, columns=columns).to_csv(path, index=False)


def truths(law):
    if law != "weighted":
        return {"ey1": 0.6764, "ate": 0.6764}
    x, w = np.polynomial.legendre.leggauss(120)
    p = expit(1.3 * x)
    c = sum(expit(0.3 + 0.45 * x + 0.2 * z) - expit(-0.3 + 0.45 * x + 0.2 * z)
            for z in (-1, 1)) / 2
    return {"att": w @ (c * p), "atc": w @ (c * (1 - p))}


def read(paths):
    d = pd.concat([pd.read_csv(p, dtype={"version": str}) for p in paths])
    law = d.law.iloc[0]
    old, new = (d[d.version == v].set_index(["seed", "i", "target"]) for v in ("20", "guard"))
    for target, truth in truths(law).items():
        a, g = old.xs(target, level="target"), new.xs(target, level="target")
        sd = a.est.std()
        supported = (a.status == "influence_curve") & (g.status == "influence_curve")
        changed = supported & ((a.total - g.total).abs() > 1e-6) & ((a.se - g.se).abs() > 1e-12)
        band = changed & (a.K >= 160) & (a.K < 320)
        for name, keep in (("supported", supported), ("changed", changed), ("band", band)):
            q, r = a[keep], g[keep]
            if q.empty:
                continue
            cover = [((z.lo <= truth) & (truth <= z.hi)).to_numpy() for z in (q, r)]
            # Cover expected from each draw's own half-widths, normal centre at the truth.
            smooth = [norm.cdf((z.hi - z.est) / sd) - norm.cdf((z.lo - z.est) / sd)
                      for z in (q, r)]
            loss = smooth[0] - smooth[1]
            print(f"{law} {target} {name} {len(q)}/{len(a)}"
                  f" SE/SD {q.se.mean() / sd:.3f} -> {r.se.mean() / sd:.3f}"
                  f" cover {cover[0].mean():.4f} -> {cover[1].mean():.4f}"
                  f" 20-only {(cover[0] & ~cover[1]).sum()} guarded-only"
                  f" {(cover[1] & ~cover[0]).sum()} | smoothed {smooth[0].mean():.4f} ->"
                  f" {smooth[1].mean():.4f} loss {loss.mean():.5f}"
                  f" (se {loss.std() / len(loss) ** 0.5:.5f}, gross"
                  f" {np.maximum(loss, 0).mean():.5f} - {np.maximum(-loss, 0).mean():.5f})")


if __name__ == "__main__":
    if sys.argv[1] == "read":
        read(sys.argv[2:])
    else:
        run(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]),
            int(sys.argv[5]), sys.argv[6])

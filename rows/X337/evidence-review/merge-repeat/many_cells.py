"""Bias, coverage and coding move of the mean of a low level in models with many cells.
PYTHONPATH=<tree>/src python cov.py <case> <n> <ratio> <draws>
Cases: sat21 (one factor, 21 levels), add21x2 (that factor + a yes/no modifier), sat5x5, add5x5.
Correct outcome model, constant (wrong) propensity, the first level's mean is 1/ratio of the others."""

import sys, warnings
from multiprocessing import Pool
import numpy as np, pandas as pd
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.dummy import DummyClassifier
from cleverly.estimators import TMLE
from cleverly.msm import MSM

warnings.simplefilter("ignore")
case, n, ratio, draws = (
    sys.argv[1],
    int(sys.argv[2]),
    float(sys.argv[3]),
    int(sys.argv[4]),
)
K, L = {
    "low2": (3, 1),
    "sat21": (21, 1),
    "add21x2": (21, 2),
    "sat5x5": (5, 5),
    "add5x5": (5, 5),
}[case]
TOP = 50.0 * max(1, ratio / 200)


def mean(s, v, w):
    return (
        np.where(s <= (case == "low2"), 1 / ratio, 1.0)
        * (1 + (0.5 * v if case == "sat5x5" else 0))
        * np.exp(0.5 * w - 0.125)
    )


class Known(RegressorMixin, BaseEstimator):
    def fit(self, X, y, sample_weight=None):
        self.f_ = 1
        return self

    def predict(self, X):
        X = np.asarray(X, float)
        return np.clip(mean(X[:, 1], X[:, 2], X[:, 3]) / TOP, 0, 1)


def design(ref):
    def built(arm, rows):
        s, v = np.asarray(rows["S"], float), np.asarray(rows["V"], float)
        S = [(s == k) * 1.0 for k in range(K) if k != ref]
        V = [(v == k) * 1.0 for k in range(1, L)]
        x = [np.ones(len(s)), *S, *V] + (
            [i * j for i in S for j in V] if case == "sat5x5" else []
        )
        x = np.column_stack(x)
        return np.column_stack([x, float(arm) * x])

    return built


def one(seed):
    r = np.random.default_rng([seed, n, int(ratio)])
    s = r.integers(0, K, n) * 1.0
    v = r.integers(0, L, n) * 1.0
    w = r.normal(size=n)
    a = r.binomial(1, 1 / (1 + np.exp(-0.9 * w))) * 1.0
    y = np.minimum(mean(s, v, w) * r.gamma(2, 0.5, n), TOP)
    d = pd.DataFrame(dict(Y=y, A=a, S=s, V=v, W=w))
    out = []
    cov = ["S", "V", "W"]
    for ref in (0, 2) if case == "low2" else (0, 1):
        p = design(ref)(0, d).shape[1]
        f = (
            TMLE(
                outcome_learner=Known(),
                treatment_learner=DummyClassifier(),
                cross_fit=False,
                simultaneous=False,
                q_bounds=(0.0, TOP),
                msm=MSM(
                    design=design(ref),
                    terms=tuple(f"t{i}" for i in range(p)),
                    design_kind="known",
                ),
            )
            .fit(
                d
                if L > 1
                else d.assign(V=r.normal(size=n) * 0 + w * 0 + np.arange(n) % 2),
                outcome="Y",
                treatment="A",
                covariates=cov,
            )
            .single()
        )
        E = list(f.estimates.values())
        at = np.zeros(p)
        at[0] = 1
        at[1] = ref > 0
        # The control mean of the first level, at the other factor's first level.
        u = next(iter(f.fluctuations.values()))
        fl = getattr(u, "outcome_floor", None)
        ic = np.column_stack([e.influence_curve for e in E]) @ at
        out.append(
            (
                at @ [e.psi for e in E],
                ic.std() / n**0.5,
                u.converged,
                fl.lower if fl else 0,
                fl.few_events if fl else 0,
            )
        )
    return out


if __name__ == "__main__":
    with Pool(4) as pool:
        R = np.array(pool.map(one, range(draws), chunksize=1), float)
    truth = 1 / ratio

    t = []
    for c in (0, 1):
        b = R[:, c, 0]
        ref = truth if truth is not None else np.nan
        t.append(
            f"ref{c}: mean*ratio {b.mean() * ratio:.3f} bias/SD {(b.mean() - ref) / b.std():+.2f} cov {np.mean(abs(b - ref) < 1.96 * R[:, c, 1]):.2f} conv {R[:, c, 2].mean():.2f} floor {np.median(R[:, c, 3]):.1e} few {R[:, c, 4].mean():.2f}"
        )
    m = abs(R[:, 0, 0] - R[:, 1, 0]) / R[:, 1, 1]
    print(
        case,
        n,
        ratio,
        draws,
        *t,
        f"move med {np.median(m):.2g} max {m.max():.2g} SE",
        sep=" | ",
        flush=True,
    )

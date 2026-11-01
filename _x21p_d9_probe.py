"""Planning probe: drtmle's adaptive_iptw loop, emulated in numpy, against AdaptiveIPTW.

Law PD with the known mechanism, arms 0 and 1, one shared fold vector built the way the pairing
study will build it (a permutation, row perm[i] in fold i mod K).  In sample and cross-fitted.
Reports |cleverly - emulation| in units of the per-replicate SD of the estimate.
"""

import sys

import numpy as np
from scipy.special import expit, logit
from scipy.optimize import brentq

from cleverly.estimators import AdaptiveIPTW
from cleverly.learners import Folds
from tests.studies import adaptive_iptw_laws as laws
from tests.studies import canonical_adaptive_iptw as s

K = 10
TOLG = 1e-2


class FixedFold(AdaptiveIPTW):
    def __init__(self, assignment=None, **kw):
        self._assignment = None if assignment is None else np.asarray(assignment, dtype=np.int64)
        super().__init__(**kw)

    def _folds(self, data, seed=None):
        if self._assignment is None:
            return super()._folds(data, seed)
        return Folds(self._assignment.copy(), int(self._assignment.max()) + 1)


def basis(g, degree):
    x = logit(g)
    return np.column_stack([np.ones_like(x)] + [x**k for k in range(1, degree + 1)])


def glm_logistic(X, y):
    beta = np.zeros(X.shape[1])
    for _ in range(100):
        p = expit(X @ beta)
        w = p * (1 - p)
        step = np.linalg.solve(X.T @ (X * w[:, None]), X.T @ (y - p))
        beta += step
        if np.max(np.abs(step)) < 1e-13:
            break
    return beta


def qr_fit(g, ind, y, folds, degree):
    out = np.empty_like(g)
    for k in np.unique(folds) if folds is not None else [None]:
        if k is None:
            train = np.ones(len(g), bool)
            valid = train
        else:
            valid = folds == k
            train = ~valid
        rows = train & (ind == 1)
        beta = glm_logistic(basis(g[rows], degree), y[rows])
        out[valid] = expit(basis(g[valid], degree) @ beta)
    return out


def drtmle_emulation(g, ind, y, folds, degree, tol=1e-8, max_iter=100):
    """One arm of adaptive_iptw: returns (iptw_tmle, iptw_os, untargeted)."""
    psi_n = np.mean(ind / g * y)
    qr = qr_fit(g, ind, y, folds, degree)
    os_ = psi_n - np.mean(qr / g * (ind - g))
    gs, qs = g.copy(), qr.copy()
    score = np.inf
    ct = 0
    while abs(score) > tol and ct < max_iter:
        ct += 1
        h = qs / gs
        off = logit(gs)

        def ee(eps):
            return np.sum(h * (ind - expit(off + eps * h)))

        eps = brentq(ee, -50, 50, xtol=1e-14)
        gs = expit(off + eps * h)
        gs = np.clip(gs, TOLG, 1)  # tolg floor; never binds here
        qs = qr_fit(gs, ind, y, folds, degree)
        score = np.mean(qs / gs * (ind - gs))
    return np.mean(ind / gs * y), os_, psi_n


def main(reps):
    rows = []
    for r in range(reps):
        frame = laws.sample_p(2000, 1000 + r, effect_modified=True)
        g1 = laws.true_g(frame)
        a = frame["A"].to_numpy(float)
        y = frame["Y"].to_numpy(float)
        rng = np.random.default_rng(r)
        perm = rng.permutation(len(a))
        folds = np.empty(len(a), np.int64)
        folds[perm] = np.arange(len(a)) % K
        for cross in (False, True):
            est = FixedFold(
                assignment=folds if cross else None,
                form="targeted",
                reduced_outcome_learner=laws.DesignBasisGLM(3),
                g_bounds=s.G_BOUNDS,
                max_iter=100,
                tol=1e-8,
                cross_fit=cross,
                n_folds=K if cross else 2,
                estimands=["ey0", "ey1"],
            )
            res = est.fit(
                frame, outcome="Y", treatment="A", covariates=list(laws.P_COLUMNS),
                treatment_probabilities=laws.known_matrix(frame),
            ).single()
            x = res.extra["adaptive_iptw"]
            for arm, g in (("ey1", g1), ("ey0", 1 - g1)):
                ind = a if arm == "ey1" else 1 - a
                t, o, u = drtmle_emulation(g, ind, y, folds if cross else None, 3)
                key = arm[-1]
                rows.append((cross, arm, x.targeted[key][0] - t, x.one_step[key][0] - o,
                             x.untargeted[key] - u, x.targeted[key][0], x.targeted[key][1]))
    import pandas as pd
    df = pd.DataFrame(rows, columns=["cross", "arm", "d_tmle", "d_os", "d_untargeted", "est", "se"])
    sd = df.groupby(["cross", "arm"])["est"].transform("std")
    df["d_tmle_sd"] = df["d_tmle"] / df["se"]
    print(df.groupby(["cross", "arm"]).agg(
        max_abs_tmle=("d_tmle", lambda v: np.max(np.abs(v))),
        mean_tmle_in_se=("d_tmle_sd", "mean"),
        max_tmle_in_se=("d_tmle_sd", lambda v: np.max(np.abs(v))),
        max_abs_os=("d_os", lambda v: np.max(np.abs(v))),
        max_abs_untargeted=("d_untargeted", lambda v: np.max(np.abs(v))),
    ).to_string())


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 10)

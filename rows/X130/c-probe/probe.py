"""Part C plan probe: LTMLE/SDR fit timing on law E, and the residual-orthogonality test's
level and power on node 2 (correct logistic g2 against one that omits L2). Not study code."""

import sys
import time
import warnings

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import KFold
from sklearn.preprocessing import SplineTransformer

sys.path.insert(0, "/home/user/ctmle-main/src")
sys.path.insert(0, "/home/user/ctmle-main")

from tests.studies.refuter_calibration_longitudinal import (  # noqa: E402
    COLUMNS,
    draw_end_of_study,
)


def basis(x):
    cols = [np.ones(len(x))]
    for j in range(x.shape[1]):
        v = x[:, j]
        if set(np.unique(v)) <= {0.0, 1.0}:
            cols.append(v - v.mean())
        else:
            s = SplineTransformer(n_knots=3, degree=3, include_bias=False).fit_transform(v[:, None])
            cols.extend(s.T)
    return np.column_stack(cols)


def oof(x, a, seed):
    p = np.empty(len(a))
    for tr, te in KFold(5, shuffle=True, random_state=seed).split(x):
        p[te] = LogisticRegression(C=1e6, max_iter=1000).fit(x[tr], a[tr]).predict_proba(x[te])[:, 1]
    return p


def residual_test(a, p, b, rng, draws=199):
    q, _ = np.linalg.qr(b)

    def stat(y):
        fitted = q @ (q.T @ (y - p))
        return np.mean(fitted**2)

    s = stat(a)
    null = np.array([stat(rng.binomial(1, p).astype(float)) for _ in range(draws)])
    v = rng.random()
    return (1 + np.sum(null > s) + v * np.sum(null == s)) / (draws + 1)


def power(datasets=200, n=1000):
    rej = {"ok": 0, "drop": 0, "oracle": 0}
    from scipy.special import expit

    for k in range(datasets):
        f = draw_end_of_study(n, 9000 + k)
        rng = np.random.default_rng(77000 + k)
        h = f[["W1", "W2", "A1", "L2"]].to_numpy()
        a = f["A2"].to_numpy()
        b = basis(h)
        p_ok = oof(h, a, k)
        p_drop = oof(h[:, :3], a, k)
        p_true = expit(-0.3 + 0.4 * h[:, 0] - 0.3 * h[:, 1] + 0.8 * h[:, 2] + 0.5 * h[:, 3])
        rej["ok"] += residual_test(a, p_ok, b, rng) <= 0.05
        rej["drop"] += residual_test(a, p_drop, b, rng) <= 0.05
        rej["oracle"] += residual_test(a, p_true, b, rng) <= 0.05
    return rej


def timing():
    from cleverly.longitudinal import LTMLE, SDR
    from cleverly.learners import GLM

    f = draw_end_of_study(1000, 1)
    out = {}
    for name, make in {
        "ltmle_glm": lambda: LTMLE({"always": 1, "never": 0}, reference="never",
                                   outcome_learner=GLM(family="gaussian"), pseudo_learner=GLM(family="gaussian"),
                                   treatment_learner=GLM(), n_folds=5, simultaneous=False,
                                   random_state=1, q_bounds=(-12.0, 12.0)),
        "ltmle_default_sl": lambda: LTMLE({"always": 1, "never": 0}, reference="never",
                                          n_folds=5, simultaneous=False, random_state=1,
                                          q_bounds=(-12.0, 12.0)),
        "sdr_glm": lambda: SDR({"always": 1, "never": 0}, reference="never",
                               outcome_learner=GLM(family="gaussian"),
                               pseudo_learner=GLM(family="gaussian"), treatment_learner=GLM(),
                               n_folds=5, q_bounds=(-12.0, 12.0), simultaneous=False,
                               random_state=1),
    }.items():
        t0 = time.perf_counter()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = make().fit(f, **COLUMNS["end_of_study"])
        out[name] = (round(time.perf_counter() - t0, 2), r)
    return out


if __name__ == "__main__":
    t = timing()
    for k, (s, r) in t.items():
        print(k, s, "s")
    print(power(int(sys.argv[1]) if len(sys.argv) > 1 else 200))

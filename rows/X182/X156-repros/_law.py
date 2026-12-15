"""Shared law for X156 probes: W ~ N(0, I_2), A | W ~ N(0.5 W1 - 0.3 W2, 1),
P(Y = 1 | A, W) = expit(-0.2 + 0.4 A + 0.5 W1 - 0.4 W2).

Under this law the outcome regression is logistic-linear in (A, W) and the shift density ratio
g(a - d | w) / g(a | w) is exp-linear in (a, w), so logistic regressions are correctly specified
for both the outcome and the classifier route. ``truth(d)`` is E[Q(A + d, W)] by quadrature over
a large Monte Carlo sample of W and A.
"""

import numpy as np
import pandas as pd

B = (-0.2, 0.4, 0.5, -0.4)


def expit(x):
    return 1.0 / (1.0 + np.exp(-x))


def q(a, w1, w2):
    return expit(B[0] + B[1] * a + B[2] * w1 + B[3] * w2)


def draw(n, seed, *, cap=None):
    rng = np.random.default_rng(seed)
    w1, w2 = rng.standard_normal(n), rng.standard_normal(n)
    a = 0.5 * w1 - 0.3 * w2 + rng.standard_normal(n)
    y = (rng.uniform(size=n) < q(a, w1, w2)).astype(float)
    return pd.DataFrame({"W1": w1, "W2": w2, "A": a, "Y": y})


def truth(delta, cap=None, scale=None, n=4_000_000, seed=123):
    f = draw(n, seed)
    a = f.A.to_numpy()
    new = a * scale if scale is not None else a + delta
    if cap is not None:
        new = np.where(new > cap, a, new)
    return float(q(new, f.W1.to_numpy(), f.W2.to_numpy()).mean())


def design(**extra):
    from cleverly import PointTreatment

    return PointTreatment(outcome="Y", treatment="A", adjustment=["W1", "W2"],
                          treatment_kind="continuous", **extra)


def learners():
    from sklearn.linear_model import LogisticRegression

    return dict(outcome_learner=LogisticRegression(C=1e6, max_iter=2000),
                treatment_learner=LogisticRegression(C=1e6, max_iter=2000))

"""P04b (X151-F18, development, not gated): does the estimator read ĝ when Q is misspecified?

P04 found the estimator ignores the fitted propensity on every arm, all with a correct Q (plan
rev 5 review, B1). R1 (calibrated weights for the estimate and the SE) and R1v (the SE only)
then differ only in R1's extra estimator variance. Their case differs only when Q is wrong, where
targeting reads ĝ. This arm, a9, is P04's a6 with W0 dropped from the rigid Q (the truth has
0.8·W0), so Q is misspecified everywhere, including the sparse region. Same law, seeds
[18, 4, rep] (a9's draws are P04's draws), D2's propensity learner, cross-fitted.

Variants on one fit: raw; known (the true g swapped in, the known-g baseline); o1k1 and o1k5
(R1 at k_min = 1 and 5, no clip under auto). Usage, from a cleverly-tmle checkout on PYTHONPATH:
    python p04b_misspecified_q.py run a9 600 4 p04_out
"""

import sys

import numpy as np

import p04_mechanism as m


def _misspecified_q():
    """Logistic on A, W1-W5 and A*W3: no W0 and no v (the outcome X is [A, w0..w5, v])."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import Pipeline
    from sklearn.preprocessing import FunctionTransformer

    def features(x):
        x = np.asarray(x, dtype=float)
        return np.column_stack([x[:, 0], x[:, 2:7], x[:, 0] * x[:, 4]])

    return Pipeline([("f", FunctionTransformer(features)),
                     ("m", LogisticRegression(max_iter=2000))])


_base_setup = m._setup


def _setup(arm, rep):
    if arm != "a9":
        return _base_setup(arm, rep)
    d, kw, est_kw = _base_setup("a1", rep)
    est_kw["outcome_learner"] = _misspecified_q()
    return d, kw, est_kw


m._setup = _setup
m.VARIANTS["a9"] = ("known", "o1k1", "o1k5")

if __name__ == "__main__":
    if sys.argv[1] == "run":
        m.run(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
    elif sys.argv[1] == "time":
        m.timing(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))

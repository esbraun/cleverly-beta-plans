import warnings
import numpy as np
import pandas as pd
from cleverly.estimators import TMLE
from cleverly.sensitivity.missingness import missingness_tilt
from tests.unit.test_policy_ratio_interval import _lr, _ix

ROOT = 399826517


def fit(i=0, prob=None, risk=.05, n=2000, **kw):
    rng = np.random.default_rng([ROOT, 71241, i, 81359, 3759])
    w = rng.binomial(1, .25, n)
    a = rng.binomial(1, .4, n)
    sparse = w * a == 1
    r = rng.binomial(1, np.where(sparse, prob or .9, .9))
    y = rng.binomial(1, np.where(sparse, 1.0 if prob is None else .95, risk))
    if prob is None:
        r[sparse] = 0
        r[np.flatnonzero(sparse)[:2]] = 1
    data = pd.DataFrame(dict(Y=np.where(r, y, np.nan), A=a, W=w, R=r))
    args = dict(outcome_learner=_ix(), treatment_learner=_lr(),
                missingness_learner=_ix(), cross_fit=False, simultaneous=False,
                random_state=ROOT, estimands=("par", "paf"))
    return TMLE(**(args | kw)).fit(data, delta="R", outcome="Y",
                                  treatment="A", covariates=["W"]).single()


if __name__ == "__main__":
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        result = missingness_tilt(fit(), [-1., 0., 2.])
        print(result.to_frame().to_string(index=False))
        print(sorted({w.category.__name__ for w in seen}))
        print(result.summary())

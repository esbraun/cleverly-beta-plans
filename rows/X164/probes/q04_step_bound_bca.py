"""X164 findings review q04: the BCa interval of a ``step_bound=`` LTMLE fit, fast path on and off.

Run from the cleverly-tmle root.  Same fit as q03 (p01 law, n = 1,200, plans low/high, known
mechanisms, GLM learners, B = 60, ``bootstrap_interval="bca"``, ``step_bound=1e-4``).  The
fast path is switched off by patching ``_frequency_replicate`` to return ``None``, which runs
the materialized refit of each resample.
"""
from __future__ import annotations

import sys
import warnings

sys.path.insert(0, ".")
from cleverly.learners import GLM  # noqa: E402
from cleverly.longitudinal import LTMLE  # noqa: E402
from cleverly.longitudinal import estimator as E  # noqa: E402
from tests import discrete_law_longitudinal_horizon as law_  # noqa: E402
from tests import longitudinal_horizon_plans as plans_  # noqa: E402

K, M, N, B = 3, 2, 1200, 60
original = E._SequentialEstimator._frequency_replicate
for fast in (True, False):
    if not fast:
        E._SequentialEstimator._frequency_replicate = lambda self, *a, **k: None
    model = LTMLE(plans_.regimens(("low", "high"), K, M), reference="low", random_state=7,
                  n_folds=1, outcome_learner=GLM(), pseudo_learner=GLM(), n_bootstrap=B,
                  bootstrap_interval="bca", step_bound=1e-4)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = model.fit(law_.draw(K, M, N, 11, law_.L_R), **law_.roles(K, M),
                      **law_.probability_columns(K, M))
    E._SequentialEstimator._frequency_replicate = original
    f = r.to_frame()
    cols = ["estimand", "psi"] + [c for c in f.columns if c.startswith("bootstrap")
                                  and "limit" not in c and "note" not in c]
    print("fast path" if fast else "materialized refit")
    print(f[cols].to_string())

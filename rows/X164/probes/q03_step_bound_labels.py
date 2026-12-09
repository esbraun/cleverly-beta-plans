"""X164 findings review q03: what a ``step_bound=`` LTMLE fit reports, and its labels.

Run from the cleverly-tmle root.  The support key records ``step_bound`` as ``"none"`` under
``stopping="relative"`` (``_support._stopping_options``), on the claim that the walk then
solves the score to ``tol`` and the estimator is the default one.  This checks the claim on the
p01 law with a step bound small enough to bind, and prints each estimate's labels, the score
diagnostics and the warnings.
"""
from __future__ import annotations

import sys
import warnings

sys.path.insert(0, ".")
from cleverly.learners import GLM  # noqa: E402
from cleverly.longitudinal import LTMLE  # noqa: E402
from tests import discrete_law_longitudinal_horizon as law_  # noqa: E402
from tests import longitudinal_horizon_plans as plans_  # noqa: E402

K, M, N = 3, 2, 1200
B = int(sys.argv[1]) if len(sys.argv) > 1 else 0
for settings in ({}, {"step_bound": 1e-4}):
    kw = dict(reference="low", random_state=7, n_folds=1, outcome_learner=GLM(),
              pseudo_learner=GLM())
    if B:
        kw.update(n_bootstrap=B, bootstrap_interval="bca")
    model = LTMLE(plans_.regimens(("low", "high"), K, M), **kw, **settings)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        r = model.fit(law_.draw(K, M, N, 11, law_.L_R), **law_.roles(K, M),
                      **law_.probability_columns(K, M))
    f = r.to_frame()
    cols = [c for c in f.columns if c in ("estimand", "psi", "std_error", "support", "status",
                                          "inference_status")
            or (c.endswith("support") and "limit" not in c) or c.startswith("bootstrap_range")
            or c in ("bootstrap_interval", "bootstrap_sd")]
    print("settings:", settings or "default")
    print(f[cols].to_string())
    print("warnings:", sorted({type(w.message).__name__ + ": " + str(w.message)[:140]
                               for w in caught}))
    try:
        print("score:", r.score_equations().to_string()[:900])
    except Exception as exc:  # noqa: BLE001
        print("score_equations raised", type(exc).__name__, str(exc)[:200])

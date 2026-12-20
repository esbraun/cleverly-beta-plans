"""Independent label check. One fresh sample, no coverage simulation."""
import warnings

import numpy as np
import pandas as pd

from cleverly.estimators import TMLE
from tests.discrete_law import PROBS, SUPPORT
from tests.discrete_law_longitudinal import CellMeans

idx = np.random.default_rng(18633).choice(len(SUPPORT), 1000, p=PROBS.ravel())
data = pd.DataFrame(np.asarray(SUPPORT, float)[idx], columns=["W", "A", "Y"])
for B in (3, 200):
    print("requested", B, "expected", "experimental or diagnostic" if B == 3 else "supported")
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        fit = TMLE(
            outcome_learner=CellMeans(), treatment_learner=CellMeans(),
            cross_fit=False, estimands=("ate",), simultaneous=False,
            alpha_sig=0.05, n_bootstrap=B, n_jobs=1, random_state=18634,
        ).fit(data, outcome="Y", treatment="A", covariates=["W"]).single()
        b = fit["ate"].bootstrap
        print("usable", b.n_replicates, "failed", b.n_failed, "diagnostic", b.diagnostic)
        print(b.support)
        print("bootstrap fields", {k: v for k, v in fit["ate"].to_dict().items()
                                   if k.startswith("bootstrap") and np.isscalar(v)})
        print(fit.summary())
        if B == 3:
            lo, mid, hi = sorted(b.draws)
            print("observed CI", b.ci, "expected interpolated endpoints",
                  (0.95 * lo + 0.05 * mid, 0.05 * mid + 0.95 * hi))
    print("warnings", sorted({str(w.message) for w in seen}))

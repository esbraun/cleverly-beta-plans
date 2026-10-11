import sys
import time

import numpy as np

WT = "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x27"
sys.path[:0] = [WT, WT + "/src"]
from cleverly.longitudinal import LTMLE  # noqa: E402
from cleverly.msm import MSM  # noqa: E402
from tests.studies import canonical_longitudinal_msm as lmsm  # noqa: E402
from tests.studies.canonical_ltmle import KnownLongitudinalMechanism, QuasiBinomialGLM  # noqa: E402

frame, truth = lmsm.draw_scenario(lmsm.SCENARIO, 2500, 0)


def fit(n_folds, link="identity", msm=True):
    base = lmsm.declared_msm()
    model = MSM(
        design=base.design, terms=base.terms, weights=base.weights,
        weights_kind="known", design_kind="known", link=link,
    )
    return LTMLE(
        lmsm.REGIMENS,
        msm=model if msm else None,
        outcome_learner=QuasiBinomialGLM(),
        pseudo_learner=QuasiBinomialGLM(),
        treatment_learner=KnownLongitudinalMechanism("treatment"),
        censoring_learner=KnownLongitudinalMechanism("censoring"),
        n_folds=n_folds, learner_folds=2,
        g_bounds=lmsm.G_BOUNDS, max_iter=100, tol=1e-10, random_state=0,
    ).fit(frame, **lmsm.COLUMNS)


print("truth", truth)
for link in ("identity", "logit"):
    for k in (1, 5):
        t0 = time.time()
        r = fit(k, link)
        m = r.msm_fits[0]
        print(link, k, m.beta, np.sqrt(np.var(m.influence_curves, axis=0) / r.n),
              m.alternation.converged, len(m.alternation.trace), f"{time.time()-t0:.1f}s")

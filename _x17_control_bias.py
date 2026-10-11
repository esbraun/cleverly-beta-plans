"""X17: population bias of the robustness control (main-terms outcome GLM) by one large fit."""
import sys, time, warnings
warnings.simplefilter("ignore")
sys.path.insert(0, "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17")
import numpy as np
from cleverly.estimators import CTMLE
from tests.studies import oat_per_arm_laws as laws
law = laws.BINARY_ACTIVE
truth = law.truth()["ate"]
for n, seed in ((200_000, 1), (200_000, 2)):
    frame, _ = law.sample(n, seed)
    for name, outcome in (("omit_w1", laws.confounder_omitted_outcome(2)), ("main_terms", laws.main_terms_outcome())):
        t = time.time()
        fit = CTMLE(strategy="oat", outcome_learner=outcome, treatment_learner=laws.cubic_logit_learner(),
                    n_folds=5, estimands=("ate",), simultaneous=False, g_bounds=laws.G_BOUNDS,
                    stratify_folds="none", random_state=0, max_iter=100, tol=1e-10).fit(frame, outcome="Y", treatment="A").single()
        sd = float(np.std(fit["ate"].influence_curve))
        print(name, n, seed, "bias", fit["ate"].psi - truth, "curve sd", sd, "sd at 2000", sd / np.sqrt(2000), round(time.time() - t, 1), "s", flush=True)

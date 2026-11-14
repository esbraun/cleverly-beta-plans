"""Rev 3.4: ratio_trim on a continuous-node MTP fit (LTMLE and SDR, both routes): psi, trimmed
share, inference status. Mechanism: the implied cumulative mechanism num/R~ exceeds 1 on trimmed
rows and g_bounds' upper bound 1.0 clips it back, so the clever covariate is untrimmed."""
import sys, warnings
sys.path.insert(0, "/tmp/claude-0/fix9-plan/src0/src"); sys.path.insert(0, "/tmp/claude-0/fix9-plan/src0")
import numpy as np
from tests.studies import canonical_longitudinal_mtp as S
from tests.studies import longitudinal_mtp_common as C
from cleverly.longitudinal.estimator import LTMLE, SDR
from sklearn.linear_model import LinearRegression, LogisticRegression
warnings.simplefilter("ignore")
frame = C.sample_continuous(600, 3)
for Est in (LTMLE, SDR):
    for ratio in ("classifier", "density"):
        for q in (None, 0.9):
            kw = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=2000),
                      n_folds=1 if Est is LTMLE else 2, ratio=ratio, simultaneous=False, random_state=0, ratio_trim=q)
            res = Est(S.regimens(S.CONTINUOUS), reference=S.REFERENCE, **kw).fit(
                frame, outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]],
                continuous_treatment=["A1", "A2"])
            e = res.estimates["ate_regimen[up vs natural]"]
            m = res.mechanism
            share = None if not m.ratio_trims else round(m.ratio_trims["up"].trimmed_share, 3)
            raw, bnd = m.cumulative_with_unbounded(res.data, [p for p in res.replay_recipe.plans if p.label == "up"][0], res.estimator.g_bounds)
            print(Est.__name__, ratio, q, "ate_up", round(float(e.psi), 6), "share", share,
                  "implied max", round(float(raw.max()), 3), "bounded max", round(float(bnd.max()), 3),
                  "status", res.inference_status, flush=True)

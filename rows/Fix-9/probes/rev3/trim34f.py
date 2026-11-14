"""Rev 3.4: candidate composition fix. On a plan with an MTP node, the trimmed rows' implied
mechanism num/R~ is not a probability, so g_bounds' upper bound is not applied to it."""
import sys, warnings
sys.path.insert(0, "/tmp/claude-0/fix9-plan/src0/src"); sys.path.insert(0, "/tmp/claude-0/fix9-plan/src0")
import numpy as np
from tests.studies import canonical_longitudinal_mtp as S
from tests.studies import longitudinal_mtp_common as C
from cleverly.longitudinal import sequential as seq
from cleverly.longitudinal.estimator import LTMLE, SDR
from sklearn.linear_model import LinearRegression, LogisticRegression
warnings.simplefilter("ignore")
orig = seq.Mechanism.cumulative_with_unbounded
def patched(self, data, plan, bounds):
    raw, bounded = self._cumulative_with_unbounded(data, plan, bounds)
    trim = self.ratio_trims.get(plan.label)
    if trim is None:
        return raw, bounded
    density = plan.intervention_density(data)
    implied = trim.implied_cumulative(np.cumprod(density, axis=1, dtype=np.float64), raw)
    lower, upper = bounds
    upper_eff = np.inf if plan.has_mtp else upper
    return implied, np.clip(implied, lower, upper_eff)
frame = C.sample_continuous(600, 3)
for patch in (False, True):
    seq.Mechanism.cumulative_with_unbounded = patched if patch else orig
    for Est in (LTMLE, SDR):
        for q in (None, 0.99, 0.95, 0.9):
            kw = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=2000),
                      n_folds=1 if Est is LTMLE else 2, ratio="classifier", simultaneous=False, random_state=0, ratio_trim=q)
            res = Est(S.regimens(S.CONTINUOUS), reference=S.REFERENCE, **kw).fit(
                frame, outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]],
                continuous_treatment=["A1", "A2"])
            row = " ".join(f"{k.split('[')[1][:-1]}={float(v.psi):.6f}" for k, v in res.estimates.items() if "natural]" not in k)
            print("patched" if patch else "shipped", Est.__name__, q, row, flush=True)

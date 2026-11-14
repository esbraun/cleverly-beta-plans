"""Rev 3.4: which truncation binds on an MTP fit? (a) LTMLE/SDR ratio_trim on a continuous node,
both routes; (b) point mechanism=True curve on a policy fit with missing outcomes."""
import sys, warnings, time
sys.path.insert(0, "/tmp/claude-0/fix9-plan/src0/src"); sys.path.insert(0, "/tmp/claude-0/fix9-plan/src0")
sys.path.insert(0, "/tmp/claude-0/fix9-plan/p")
import numpy as np
from tests.studies import canonical_longitudinal_mtp as S
from tests.studies import longitudinal_mtp_common as C
from cleverly.longitudinal.estimator import LTMLE
from sklearn.linear_model import LinearRegression, LogisticRegression
warnings.simplefilter("ignore")
frame = C.sample_continuous(600, 3)
for ratio in ("classifier", "density"):
    for q in (None, 0.999, 0.99, 0.95, 0.9):
        res = LTMLE(S.regimens(S.CONTINUOUS), reference=S.REFERENCE, outcome_learner=LinearRegression(),
                    treatment_learner=LogisticRegression(max_iter=2000), n_folds=1, ratio=ratio,
                    simultaneous=False, random_state=0, ratio_trim=q).fit(
            frame, outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]],
            continuous_treatment=["A1", "A2"])
        e = res.estimates
        mech = getattr(res, "mechanism", None)
        print(ratio, q, "up", round(float(e["ey_regimen[up]"].psi), 6),
              "ate_up", round(float(e["ate_regimen[up vs natural]"].psi), 6),
              "scale", round(float(e["ey_regimen[scale at 2]"].psi), 6), flush=True)
# (b) point policy fit with missing outcomes, mechanism axis
import laws
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from cleverly.sensitivity.positivity import truncation_curve, truncation_refusal
f = laws.draw("G", 1000, 5)
rng = np.random.default_rng(1)
p_obs = 1 / (1 + np.exp(-(1.5 + 1.2 * f["W1"].to_numpy())))
d = rng.random(len(f)) < p_obs
f["D"] = d.astype(int); f.loc[~d, "Y"] = np.nan
for ratio in ("classifier", "density"):
    res = TMLE(policies=(Shift(1.0, cap=None),), outcome_learner=LinearRegression(),
               treatment_learner=LogisticRegression(max_iter=2000), ratio=ratio, cross_fit=False,
               random_state=0).fit(f, outcome="Y", treatment="A", covariates=["W1", "W2"], delta="D").single()
    print(ratio, "g-axis refusal:", truncation_refusal(res, False))
    tc = truncation_curve(res, bounds=[0.001, 0.05, 0.2, 0.4], mechanism=True)
    print(tc.iloc[:, :6].to_string(), flush=True)

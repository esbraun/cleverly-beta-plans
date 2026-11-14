"""Rev 3.4: at 0ffb28e5 the classifier route ignores density_bins (point TMLE and LTMLE)."""
import sys, warnings
sys.path.insert(0, "/tmp/claude-0/fix9-plan/src0/src"); sys.path.insert(0, "/tmp/claude-0/fix9-plan/src0")
sys.path.insert(0, "/tmp/claude-0/fix9-plan/p")
import numpy as np, laws
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from cleverly.longitudinal.estimator import LTMLE
from tests.studies import canonical_longitudinal_mtp as S
from tests.studies import longitudinal_mtp_common as C
from sklearn.linear_model import LinearRegression, LogisticRegression
warnings.simplefilter("ignore")
f = laws.draw("G", 1000, 5)
out = []
for bins in (None, 10):
    r = TMLE(policies=(Shift(1.0, cap=None),), outcome_learner=LinearRegression(),
             treatment_learner=LogisticRegression(max_iter=2000), ratio="classifier", density_bins=bins,
             cross_fit=False, random_state=0).fit(f, outcome="Y", treatment="A", covariates=["W1", "W2"]).single()
    out.append(float(next(iter(r.estimates.values())).psi))
print("point classifier psi, density_bins None vs 10:", out, "equal:", out[0] == out[1])
frame = C.sample_continuous(600, 3)
lo = []
for bins in (None, 6):
    r = LTMLE(S.regimens(S.CONTINUOUS), reference=S.REFERENCE, outcome_learner=LinearRegression(),
              treatment_learner=LogisticRegression(max_iter=2000), n_folds=1, ratio="classifier", density_bins=bins,
              simultaneous=False, random_state=0).fit(frame, outcome="Y", treatment=["A1", "A2"], baseline=["W"],
              time_varying=[[], ["L2"]], continuous_treatment=["A1", "A2"])
    lo.append([float(v.psi) for v in r.estimates.values()])
print("LTMLE classifier, density_bins None vs 6 equal:", lo[0] == lo[1])

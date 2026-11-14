"""Review 3.1, finding 4: cost of one longitudinal default-route fit (classifier route, default
stack, cross-fitted at 5 folds) on longitudinal-mtp's continuous law, n = 2,000, LTMLE and SDR.
Steps are not in the 0ffb28e5 code; the plan scales by the point probe's step factor."""
import sys, time, warnings
from sklearn.base import clone
sys.path.insert(0, "/tmp/claude-0/fix9-plan/src0")
from tests.studies import canonical_longitudinal_mtp as S
from tests.studies import longitudinal_mtp_common as C
from cleverly.longitudinal.estimator import LTMLE, SDR
eng = {"LTMLE": LTMLE, "SDR": SDR}[sys.argv[1]]
frame = C.sample_continuous(2000, 4242)
outcome, pseudo, _ = S._learners(S.CONTINUOUS, frame, "primary")
t0 = time.time()
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    res = eng(S.regimens(S.CONTINUOUS), reference=S.REFERENCE, outcome_learner=clone(outcome),
              pseudo_learner=clone(pseudo), treatment_learner=None, n_folds=5,
              learner_folds=S.LEARNER_FOLDS, g_bounds=S.G_BOUNDS, ratio="classifier",
              simultaneous=False, random_state=0).fit(
        frame, outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]],
        continuous_treatment=["A1", "A2"])
print(sys.argv[1], round(time.time() - t0, 1), "s", flush=True)

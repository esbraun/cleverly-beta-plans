"""Rev 3.3: cost of one longitudinal default-route fit with policy-step columns.
argv: engine (LTMLE or SDR), seed.  longitudinal-mtp's continuous law, n = 2,000, its four plans,
5 folds, the default stack, ratio="classifier".  PR 4 is not in the 0ffb28e5 code, so the probe
appends two step columns to every one-column dose block of the classifier's stack, as the capped
shift's lowered map gives them: 1{x <= CAP} and 1{x > CAP - STEP}.  The column count matches PR 4 for
the capped shift, the capped scale and the two-piece history policy (two pieces each); the natural
course would get one.  This times the steps' cost; it does not measure their accuracy."""
import sys, time, warnings
import numpy as np
from sklearn.base import clone
sys.path.insert(0, "/tmp/claude-0/fix9-plan/src0")
from tests.studies import canonical_longitudinal_mtp as S
from tests.studies import longitudinal_mtp_common as C
import cleverly.learners.density_ratio as DR
from cleverly.longitudinal.estimator import LTMLE, SDR
_orig = DR._with_atoms


def _patched(block, atoms):
    block = _orig(block, atoms)
    if block.ndim != 2 or block.shape[1] != 1:
        return block
    x = block[:, 0]
    return np.column_stack([block, (x <= C.CAP).astype(float), (x > C.CAP - C.STEP).astype(float)])


DR._with_atoms = _patched
eng = {"LTMLE": LTMLE, "SDR": SDR}[sys.argv[1]]
frame = C.sample_continuous(2000, int(sys.argv[2]))
outcome, pseudo, _ = S._learners(S.CONTINUOUS, frame, "primary")
t0 = time.time()
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    eng(S.regimens(S.CONTINUOUS), reference=S.REFERENCE, outcome_learner=clone(outcome),
        pseudo_learner=clone(pseudo), treatment_learner=None, n_folds=5,
        learner_folds=S.LEARNER_FOLDS, g_bounds=S.G_BOUNDS, ratio="classifier",
        simultaneous=False, random_state=0).fit(
        frame, outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]],
        continuous_treatment=["A1", "A2"])
print(sys.argv[1], sys.argv[2], round(time.time() - t0, 1), "s", flush=True)

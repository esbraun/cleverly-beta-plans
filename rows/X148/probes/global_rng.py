import sys, warnings, numpy as np
sys.path.insert(0, "/home/user/cleverly-tmle")
warnings.simplefilter("ignore")
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, RegimeMean, DRTMLEMethod, Runtime
from tests.unit.test_plotting_result_matrix import _point_survival
import numpy.random as npr
calls = []
orig = npr.mtrand._rand
class Spy:
    def __getattr__(self, k):
        import traceback
        calls.append((k, "".join(traceback.format_stack(limit=8)[:-1])))
        return getattr(orig, k)
for rs in [None, 0]:
    frame, design = _point_survival()
    np.random.seed(1); s0 = np.random.get_state()[1][:3].copy()
    kw = {} if rs is None else {"random_state": rs}
    CausalStudy(frame, design=design).estimate(RegimeMean({"arm1": 1, "arm0": 0}, horizons=(2, 4)), method=DRTMLEMethod(), outcome_learner=LogisticRegression(max_iter=1000), cross_fit=False, **kw)
    print("random_state", rs, "global RNG touched:", bool((np.random.get_state()[1][:3] != s0).any()) or np.random.get_state()[2] != 624)

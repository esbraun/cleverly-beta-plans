import sys, warnings, numpy as np, traceback
sys.path.insert(0, "/home/user/cleverly-tmle")
warnings.simplefilter("ignore")
import sklearn.utils, sklearn.utils.validation as v
orig = v.check_random_state
def spy(seed):
    if seed is None or seed is np.random:
        st = [l for l in traceback.format_stack() if l.lstrip().startswith("File \"/home/user/cleverly-tmle/src")]
        print("check_random_state(None) from:", st[-1].strip().splitlines()[0] if st else "?")
    return orig(seed)
v.check_random_state = spy; sklearn.utils.check_random_state = spy
import sklearn.model_selection._split as sp; sp.check_random_state = spy
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, RegimeMean, DRTMLEMethod
from tests.unit.test_plotting_result_matrix import _point_survival
frame, design = _point_survival()
np.random.seed(1)
CausalStudy(frame, design=design).estimate(RegimeMean({"arm1": 1, "arm0": 0}, horizons=(2, 4)), method=DRTMLEMethod(), outcome_learner=LogisticRegression(max_iter=1000), cross_fit=False)
print(np.random.get_state()[2])

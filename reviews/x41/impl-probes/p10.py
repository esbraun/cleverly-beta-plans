import sys, warnings
sys.path.insert(0, "/home/claude/cleverly-tmle")
sys.path.insert(0, "/tmp/claude-0/-home-claude/44609520-f6c1-558c-92f0-35550266fee3/scratchpad/x41")
from probe_common import *
from tests.unit.test_sequential_baselines import _draw_binary, CENSORED
from cleverly.longitudinal.estimator import longitudinal_truncation_curve, _refit_bound
from sklearn.linear_model import LogisticRegression
import inspect
frame = _draw_binary(400, 2)
cols = {**CENSORED, "baseline": ["W"]}
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    r = SequentialIPW({"always": 1}, treatment_learner=LogisticRegression(), simultaneous=False).fit(frame, **cols)
    c = longitudinal_truncation_curve(r, [0.01, 0.1])
print(c.columns.tolist()); print(c)
print(inspect.signature(_refit_bound))

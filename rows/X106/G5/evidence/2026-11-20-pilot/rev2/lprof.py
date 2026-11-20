"""G5 pilot rev 2: full cProfile with callees on longitudinal and survival generated targets.

Fixtures are the repo's own test fixtures (tests.unit.test_longitudinal_generated_outcomes and
test_longitudinal_refutation._survival_panel), scaled to n.
"""
import cProfile, pstats, sys, time, io, platform, warnings
sys.path.insert(0, "/home/user/cleverly-tmle")
import numpy as np, scipy, sklearn, cleverly
from cleverly import validation as val
from cleverly.validation.refute import GaussianAdjustmentOutcome
from cleverly.validation import LogisticHazardOutcome
case, n, R = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
print("argv", sys.argv, "env", platform.python_version(), np.__version__, scipy.__version__, sklearn.__version__, cleverly.__file__)
warnings.simplefilter("ignore")
if case.startswith("surv"):
    from tests.unit.test_longitudinal_refutation import _ltmle, _survival_panel
    from tests.unit.test_longitudinal_generated_events import HAZARD, CONTRAST
    fitted = _ltmle(n_folds=1).fit(_survival_panel(n=n), outcome=["Y1", "Y2"], treatment=["A1", "A2"],
        baseline=["W"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
    estimand = CONTRAST; proc = HAZARD
else:
    from tests.unit import test_longitudinal_generated_outcomes as go
    frame = go._panel(n=n, seed=0); fitted = go._fit(frame)
    estimand = [e for e in fitted.estimates if e.startswith("ate")][0]; proc = go.PROCESS
test = case.split("_", 1)[1]
kw = {"tests": [test], "n_replicates": R, "estimand": estimand}
if test == "simulated_outcome": kw["simulated_outcome"] = proc
if test == "dummy_outcome" and case.startswith("surv"): kw["dummy_outcome"] = proc
print("estimand", estimand)
pr = cProfile.Profile(); t = time.perf_counter(); pr.enable()
try:
    out = val.refute(fitted, **kw)
except Exception as e:
    pr.disable(); print("ERROR", type(e).__name__, str(e)[:500]); sys.exit()
pr.disable(); print("wall", time.perf_counter() - t)
s = io.StringIO(); st = pstats.Stats(pr, stream=s)
st.sort_stats("cumulative").print_stats(80)
st.print_callees(r"\((draw|replacement|_run_empirical_refits|_generated_adjustment)\)")
print(s.getvalue())

import sys, numpy as np, warnings
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle"); sys.path.insert(0, "/tmp/claude-0/x83dbg")
import plib
from cleverly.estimators import targeting as T
orig = T._reduction_inputs
worst = {"q":0,"g":0,"qr":0,"gr1":0,"gr2":0,"calls":0}
def check(nuisance, targeted, mechanism, reduced, slabs=None, companion=None):
    if slabs is not None:
        a = np.asarray(nuisance.folds.assignment)
        worst["calls"] += 1
        for k in range(slabs.n_folds):
            rows = a == k
            for arm in slabs.arms:
                worst["q"] = max(worst["q"], np.max(np.abs(slabs.outcome[k].arms[arm][rows] - targeted.arms[arm][rows])))
            worst["g"] = max(worst["g"], np.max(np.abs(np.asarray(slabs.mechanism[k])[rows] - np.asarray(mechanism)[rows])))
            for name in ("qr","gr1","gr2"):
                worst[name] = max(worst[name], np.nanmax(np.abs(getattr(slabs.reduced[k], name)[rows] - getattr(reduced, name)[rows])))
    return orig(nuisance, targeted, mechanism, reduced, slabs, companion)
T._reduction_inputs = check
frame, tr = plib.cd.draw_scenario("treatment_correct", 2000, int(sys.argv[2]))
r = plib.fit(frame, sys.argv[1], "foldwise")
print(worst)

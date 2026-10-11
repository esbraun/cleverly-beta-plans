import warnings; warnings.simplefilter("ignore")
import numpy as np, pytest
import cleverly.estimators._nuisance as nm
from tests.unit import test_composite_missing_data as T
HOLD = {}; HITS = []
orig_live = T._live_fit
def live(law, frame, guard=("Q", "g"), **roles):
    HOLD["observed"] = frame["Delta"].to_numpy() == 1.0
    return orig_live(law, frame, guard, **roles)
T._live_fit = live
orig = nm.cross_fit_companion
def cf(learner, design, target, *a, **k):
    if "observed" in k.get("predict_designs", {}) and k.get("fit_mask") is not None:
        k = {**k, "fit_mask": HOLD["observed"]}
        HITS.append(1)
    return orig(learner, design, target, *a, **k)
nm.cross_fit_companion = cf
for key in T.LAWS:
    for guard in (None, ("Q", "g")):
        mp = pytest.MonkeyPatch()
        try:
            T.test_e11_the_fill_value_of_an_unrecorded_row_changes_nothing(mp, key, guard); print(key, guard, "PASSED", len(HITS))
        except AssertionError as e:
            print(key, guard, "FAILED (mutation caught)", len(HITS))
        finally:
            mp.undo()

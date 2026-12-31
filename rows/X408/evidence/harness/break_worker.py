"""Exercise actual worker hooks, the in-place mutation and the historical log1p probe."""

import sys
from unittest.mock import patch

sys.argv = ["worker.py", "dev", "hazard", "0", "build", "unused", "development"]
import numpy as np
import worker as w
from comparator import check_fit
from schedule import check_env

check_env()
np.random.seed(88002)
original = w.E._with_incidence
d, m = w.sample([408999, 0], "hazard")


def mutate(data, report, models):
    item = next(iter(report.estimates.values()))
    before = item.psi
    object.__setattr__(item, "psi", item.psi + 1e-13)
    assert before != item.psi
    return original(data, report, models)


with patch.object(w.E, "_with_incidence", mutate):
    try:
        w.fit(d.copy(), m, False)
    except AssertionError as error:
        import traceback

        assert traceback.extract_tb(error.__traceback__)[-1].name == "watched"
        print("1e-13 in-place mutation rejected at hook")
    else:
        raise AssertionError("missed in-place change")
assert w.E._with_incidence is original
d, m = w.sample([770401, 26], "hazard")
r = w.fit(d, m, False)
check_fit(r, m, False, True)
print("770401 index 26 log1p", r["functions"]["probe1"]["on"]["psi"])

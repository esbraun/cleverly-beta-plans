"""Check the accepted supports, the law dispatch and the actual Part A decision."""

from unittest.mock import patch

import closed
import numpy as np


def broken(label, mutation):
    with mutation:
        try:
            closed.exhaust()
        except AssertionError:
            print(label, "rejected")
        else:
            raise AssertionError(label)


broken("wrong decision", patch.object(closed, "withhold", lambda *args: False))
broken("wrong independent score", patch.dict(closed.SCORES, {"T2": (0, 1, 1, 1, 0)}))
truth = closed.truth
broken(
    "wrong early sign in late coefficients",
    patch.dict(closed.pilot.FUN, {"T2-T1": (1, 1, 1, 1)}),
)
# A missing WA group and a path with no terminal rows are counted separately.
w = np.array([0, 1, 1])
a = np.array([0, 1, 0])
t = np.ones(3, int)
I = np.tile([1, 1, 0, 0], (3, 1))
assert closed.oracle((w, a, w == a, t, I))[2] == [4, 5]
assert 2 in closed.oracle((w, np.ones(3, int), w == a, t, I))[2]
seen = []
real = closed.pilot.cell


def observed(*args):
    seen.append(1)
    return real(*args)


with patch.object(closed.pilot, "cell", observed):
    cell = closed.cell("dev", 100, 0.2, 0.5, 1)
assert len(seen) == cell["counts"]["attempts"]
assert len(closed.exhaust()) * 10 == 3360
print("3360 support comparisons, empty-path controls and one draw per attempt passed")

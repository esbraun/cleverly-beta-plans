"""List the draws of Rare whose followers of ``always`` separate the outcome, from the data alone.

``PYTHONPATH=. python <plans>/rows/X338/rare_separated.py <phase> <draws>`` in a checkout of
cleverly-tmle.  No model is fitted and no result of the run is read.
"""

import sys

import numpy as np
from scipy.optimize import linprog
from tests.studies import msm_cumulative_bound as study


def separated(index: int, phase: int) -> bool:
    """Whether a plane in 1, W and L2 has no outcome on its wrong side, and some off the plane."""
    frame = study.sample("Rare", index, phase)
    rows = frame[(frame["A1"] == 1) & (frame["A2"] == 1)]
    sign = 2 * rows["Y"].to_numpy(float) - 1
    signed = sign[:, None] * np.c_[np.ones(len(rows)), rows["W"], rows["L2"]]
    found = linprog(-signed.sum(0), A_ub=-signed, b_ub=np.zeros(len(rows)), bounds=[(-1, 1)] * 3)
    if found.status != 0:
        raise RuntimeError(f"draw {index}: {found.message}")
    return -found.fun > 1e-7


if __name__ == "__main__":
    phase, draws = int(sys.argv[1]), int(sys.argv[2])
    print(*[index for index in range(draws) if separated(index, phase)])

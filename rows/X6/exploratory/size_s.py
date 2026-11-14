"""R at which S's first-quartile calibration rows all pass with SIZED_SHARE (rows independent)."""
import sys
import numpy as np
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies.evidence.registry import Margins
from tests.studies.repeated_sizing import calibration_pass, SIZED_SHARE
ratios = np.array([float(x) for x in sys.argv[1].split(",")])
for cells in (1, 6):
    for R in range(2000, 50001, 400):
        p = np.prod(calibration_pass(Margins(), R, ratios)) ** cells
        if p >= SIZED_SHARE:
            print(f"cells {cells}: R = {R}, family pass {p:.4f} (SIZED_SHARE {SIZED_SHARE:.4f})")
            break
for R in (3200, 7600, 10000):
    print(R, np.round(calibration_pass(Margins(), R, ratios), 3))

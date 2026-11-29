"""X81 plan review 4: small checks of the rev 4 sizing rule (5.1).

Run from the cleverly-tmle checkout:  .venv/bin/python <this file>
1. The smallest R `per_arm_replicates` can return over 7 cells (readings at 1), which the red-row
   reading's "R of 3,600 or more" rests on, and the half-width there.
2. The arm-pooled screen and a 99% interval about 1 at the stage pilot sizes, against the gate's
   lowest reading (ey_s, 0.9695): what each one tests.
"""

import sys

import numpy as np

sys.path.insert(0, ".")
from tests.studies import mtp_study_tools as t  # noqa: E402

for pilot in (6000, 14000, 10**7):
    r = t.per_arm_replicates([1.0] * 7, pilot)
    print(f"per_arm_replicates, 7 readings at 1, pilot {pilot}: R {r['R']}, "
          f"family {r['family_wise']:.4f}")
print(f"SE-ratio 99% half-width at R=3600 (bootstrap SD 0.0174 at 2,000): "
      f"{2.576 * 0.0174 * np.sqrt(2000 / 3600):.4f}")
low = 0.9695
for pilot in (6000, 14000):
    s = t.pilot_sigma(pilot)
    print(f"pilot {pilot}: sigma_P {s:.5f}; screen half-width {t.screen_half_width(pilot):.4f}; "
          f"99% interval of a reading 0.9695 [{low - t.Z * s:.4f}, {low + t.Z * s:.4f}]; "
          f"screen passes {abs(low - 1) <= t.screen_half_width(pilot)}; "
          f"interval excludes 1 {low + t.Z * s < 1}")

"""Review C1, WA: the rev 2.1 calibration rule on pinned pilots.  IPSI arms C1, C3, C6 (as
calibration_cap.py), 8,000 draws per arm, C1 and C3 pilot ratios at 1, every C6 pilot ratio at
the stated value.  Prints (R, met): met = False marks the cap, where the run uses 50,000.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.argv = [sys.argv[0], "IPSI"]
_src = (HERE / "calibration_cap.py").read_text().split("\nrows = [")[0]
_g = {"__file__": str(HERE / "calibration_cap.py"), "__name__": "calibration_cap_head"}
exec(compile(_src, "calibration_cap.py", "exec"), _g)
R, ARMS = _g["R"], _g["ARMS"]
PILOT = 8_000
sr = 1.0 / (2.0 * (PILOT - 1))
for value in (0.97, 0.96, 0.95, 0.94):
    groups = [R.P.PilotGroup(np.ones(len(c)) if i < 2 else np.full(len(c), value), sr * c ** 2)
              for i, c in enumerate(ARMS)]
    tau = R.P.heterogeneity_bound(groups)
    r, met = R.calibration_size(groups, tau)
    print(f"C6 pilot ratios {value}, others 1, pilot {PILOT}: tau {tau:.4f}; R = {r}; budget met {met}")

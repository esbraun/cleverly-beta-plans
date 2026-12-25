"""Finding 4: a constant and an empty cell of a binary score in other units."""
import numpy as np
from common import describe
from scores import assess, frame, pattern
def short(e): return ("%.3g" % np.sqrt(e.variance)) + (" shown" if e.supplies_inference else " " + e.inference.split("_")[0])
for scale in ("difference", "log_ratio"):
  for kind in ("constant", "empty", "none"):
    for at in (0.0, 1.0):
        for c in (1.0, 100.0, 1e4, 1e6, 1e8, 1e9, 1e10, 1e11, 1e-2, 1e-4, 1e-6, 1e-8, 1e-9, 5e-10, 5e-11, 5e-12):
            if kind == "none" and at: continue
            data = frame(pattern(1200, 0.0, 1.0))
            cell = np.flatnonzero((data["S"] == at) & (data["A"] == 0))
            if kind == "constant": data.loc[cell, "Y"] = 1
            if kind == "empty": data.loc[data["S"] == at, "A"] = 1
            data["S"] = data["S"] * c
            try:
                r = assess(data, scale).estimates
                e = {k: short(v) for k, v in r.items()}
                e["calibration[S]"] = "%.3g" % (np.sqrt(r["calibration[S]"].variance) * c) + e["calibration[S]"][e["calibration[S]"].index(" "):]
                e = " | ".join(e.values())
            except Exception as x: e = type(x).__name__ + " " + str(x)[:110]
            print(f"{scale:10s} {kind:8s} at {at:.0f} unit {c:6.0e}: {e}")

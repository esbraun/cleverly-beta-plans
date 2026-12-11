"""X170 p08: planned_fits raises the fit's refusals; dtype variants fit (C3, C4).

$PY p08_preview_dtypes.py
"""
import warnings

import numpy as np

from cleverly.survival import ContinuousSurvivalTMLE
from law import draw

warnings.simplefilter("ignore")
f = draw(600, seed=5)
kw = dict(time="time", event="event", treatment="A", baseline=["x1", "x2"])


def both(label, est, frame):
    out = []
    for name, call in (("planned_fits", lambda: est._planned_fits(frame, **kw)),
                       ("fit", lambda: est.fit(frame, **kw))):
        try:
            r = call()
            out.append(f"{name}: ok" + (f" {r}" if name == "planned_fits" else ""))
        except Exception as e:  # noqa: BLE001
            out.append(f"{name}: {type(e).__name__}: {str(e)[:90]}")
    print(label, "|", " || ".join(out))


g = f.copy(); g["A"] = np.where(g["x1"] > 0.5, 2, g["A"])
both("three arms", ContinuousSurvivalTMLE(horizons=(0.5,), random_state=0), g)
both("horizon past follow-up", ContinuousSurvivalTMLE(horizons=(1e6,), random_state=0), f)
both("no events", ContinuousSurvivalTMLE(horizons=(0.5,), random_state=0), f.assign(event=0))
ref = ContinuousSurvivalTMLE(horizons=(0.5, 1.0), random_state=0).fit(f, **kw).to_frame()
for label, frame in (
    ("float32 time", f.assign(time=f["time"].astype("float32"))),
    ("bool treatment", f.assign(A=f["A"].astype(bool))),
    ("int covariate", f.assign(x2=(f["x2"] * 3).round().astype(int))),
):
    try:
        r = ContinuousSurvivalTMLE(horizons=(0.5, 1.0), random_state=0).fit(frame, **kw).to_frame()
        d = float(np.max(np.abs(r["psi"].to_numpy() - ref["psi"].to_numpy())))
        print(label, "| fits; max |psi - float64 psi| =", f"{d:.2e}", "labels", sorted(set(r["support"])))
    except Exception as e:  # noqa: BLE001
        print(label, "|", type(e).__name__, str(e)[:120])

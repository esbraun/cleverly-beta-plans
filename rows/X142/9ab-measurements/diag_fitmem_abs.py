"""X143's diag_fitmem.py, copied for X142 9y (pre-fit RSS, absolute VmHWM) and 9ab (vecd).

Diagnosis for the C12c ladder miss: the memory of the MTP fit itself.

  diag_fitmem.py <n> [mtp|vec|vecd]

vecd is C12d with a missing-outcome indicator R (15% missing, read by W0 and D), fitted in sample
(cross-fitted policy fits with delta= are refused) with an L0 missingness learner (VD-30).

Draws a C12 fit's law (p5_gate.py `fit mtp`, or `fit vec` for C12d) at n x 100 and fits it once, reading the psutil
peak (0.05 s sampler) and VmHWM above the RSS just before the fit, with the frame in memory.
"""

import gc
import json
import sys
import threading
import time
import warnings

import psutil

warnings.simplefilter("ignore")
import cleverly  # noqa: E402
import p5_law  # noqa: E402
import numpy as np  # noqa: E402
from cleverly.interventions import JointPolicy, Shift, Support  # noqa: E402
from harness import data  # noqa: E402
from harness.learners import l0  # noqa: E402

n = int(sys.argv[1])
kind = sys.argv[2] if len(sys.argv) > 2 else "mtp"
options = {}
if kind in ("vec", "vecd"):
    frame, truth = data.make("point", n=n, p=100, outcome="binary", treatment="binary")
    design = data.design_bytes(frame, truth)
    rng = np.random.default_rng(11)
    frame = frame.rename(columns={truth.design["treatment"]: "F"})
    frame["F"] = frame["F"].astype(float)
    noise = np.clip(rng.standard_normal(len(frame)), -4.0, 4.0)
    frame["D"] = p5_law.dose_mean(frame) + 0.5 * frame["F"] + noise
    declared = dict(truth.design)
    declared.update(treatment=["F", "D"], continuous_treatment=["D"],
                    treatment_support={"D": Support(p5_law.lower, p5_law.upper)})
    declared.pop("treatment_kind", None)
    if kind == "vecd":
        w0 = frame["x001"].to_numpy()
        seen = rng.uniform(size=len(frame)) >= 1 / (1 + np.exp(-(-1.9 + 0.3 * w0 + 0.2 * frame["D"].to_numpy())))
        frame["R"] = seen.astype(float)
        frame.loc[~seen, truth.design["outcome"]] = np.nan
        declared["missingness"] = "R"
        options = {"missingness_learner": l0("classification"), "cross_fit": False}
    target = cleverly.ModifiedTreatmentPolicyEffect(
        policies=(
            JointPolicy("half", components={"D": Shift(0.5, cap=None)}, policy_kind="known"),
            JointPolicy("one", components={"D": Shift(1.0, cap=None)}, policy_kind="known"),
        )
    )
else:
    frame, truth = data.make("point", n=n, p=100, outcome="binary", treatment="continuous")
    design = data.design_bytes(frame, truth)
    declared = dict(truth.design)
    declared["treatment_support"] = Support(p5_law.lower, p5_law.upper)
    target = cleverly.ModifiedTreatmentPolicyEffect(
        policies=(Shift(0.5, cap=None, name="half"), Shift(1.0, cap=None, name="one"))
    )
study = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**declared))
proc = psutil.Process()
gc.collect()
base = proc.memory_info().rss
peak, stop = [base], [False]


def sample():
    while not stop[0]:
        peak[0] = max(peak[0], proc.memory_info().rss)
        time.sleep(0.05)


th = threading.Thread(target=sample, daemon=True)
th.start()
with open("/proc/self/clear_refs", "w") as fh:
    fh.write("5")
t0 = time.perf_counter()
study.estimate(target, outcome_learner=l0("classification"),
               treatment_learner=l0("classification"), random_state=0, **options)
wall = time.perf_counter() - t0
stop[0] = True
th.join()
with open("/proc/self/status") as fh:
    high = next(int(line.split()[1]) * 1024 for line in fh if line.startswith("VmHWM:"))
mem = max(peak[0], high) - base
print("FITMEM " + json.dumps({"kind": kind, "n": n, "fit_s": round(wall, 3), "peak_MB": round((peak[0] - base) / 1e6),
                              "hwm_MB": round((high - base) / 1e6),
                              "designs": round(mem / design, 2), "base_MB": round(base / 1e6), "hwm_abs_MB": round(high / 1e6)}), flush=True)

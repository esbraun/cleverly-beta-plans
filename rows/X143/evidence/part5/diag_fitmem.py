"""Diagnosis for the C12c ladder miss: the memory of the MTP fit itself.

  diag_fitmem.py <n>

Draws the C12 fit's law (p5_gate.py `fit mtp`) at n x 100 and fits it once, reading the psutil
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
from cleverly.interventions import Shift, Support  # noqa: E402
from harness import data  # noqa: E402
from harness.learners import l0  # noqa: E402

n = int(sys.argv[1])
frame, truth = data.make("point", n=n, p=100, outcome="binary", treatment="continuous")
design = data.design_bytes(frame, truth)
declared = dict(truth.design)
declared["treatment_support"] = Support(p5_law.lower, p5_law.upper)
study = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**declared))
target = cleverly.ModifiedTreatmentPolicyEffect(
    policies=(Shift(0.5, cap=None, name="half"), Shift(1.0, cap=None, name="one"))
)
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
               treatment_learner=l0("classification"), random_state=0)
wall = time.perf_counter() - t0
stop[0] = True
th.join()
with open("/proc/self/status") as fh:
    high = next(int(line.split()[1]) * 1024 for line in fh if line.startswith("VmHWM:"))
mem = max(peak[0], high) - base
print("FITMEM " + json.dumps({"n": n, "fit_s": round(wall, 3), "peak_MB": round((peak[0] - base) / 1e6),
                              "hwm_MB": round((high - base) / 1e6),
                              "designs": round(mem / design, 2)}), flush=True)

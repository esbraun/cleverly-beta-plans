"""X155 p01: riesz_tmle on the longitudinal long-codes case (fuzzer, n=600, L0 learners).

Run under a memory cap from the audit folder:
  cd external-review/library-audit-2026-12-06
  prlimit --as=6000000000 $PY ../../rows/X155/probes/p01_long_oom.py [regime_mean|regime_contrast]
Prints planned_fits and the fit outcome; on main 4e57880a it raises MemoryError in
bases.py Tensor.terms (dictionary enumeration) before the R-D4 width guard.
"""
import sys
import time
import tracemalloc  # noqa: F401  (not used for totals)
import resource
import warnings

import cleverly
from harness import data, learners as L

warnings.simplefilter("ignore")
which = sys.argv[1] if len(sys.argv) > 1 else "regime_mean"
frame, truth = data.make("longitudinal", p=10, nodes=3, time_varying=2, categorical="codes",
                         n=600, seed=0, n_truth=5_000)
study = cleverly.CausalStudy(frame, design=cleverly.LongitudinalTreatment(**truth.design))
est = (cleverly.RegimeMean({"always": 1, "never": 0}) if which == "regime_mean"
       else cleverly.RegimeContrast({"always": 1, "never": 0}, reference="never"))
effect = study.identify(est)
kw = dict(outcome_learner=L.l0("classification"), pseudo_learner=L.l0("regression"), random_state=0)
for step in ("planned_fits", "estimate"):
    t0 = time.perf_counter()
    try:
        out = getattr(effect, step)("riesz_tmle", **kw)
        print(step, "ok", type(out).__name__, out if step == "planned_fits" else "")
    except Exception as exc:  # noqa: BLE001
        print(step, type(exc).__name__, str(exc)[:600])
    print(f"  {time.perf_counter() - t0:.1f}s maxrss {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6:.2f} GB")

"""X143 part 4 gate probe (plan-part4.md section 5), promoted from proto2/measure2.py.

Modes, each in its own fresh process with the checkout under test first on PYTHONPATH:

  p4_gate.py call <pickle> <warm repeats> [key]
      One cold call of omitted_variable_bounds(..., nu2_estimator="plugin"), then <warm repeats>
      warm calls.  Per call: wall time, psutil peak above the pre-call RSS (sampled every 0.05 s),
      VmHWM above the pre-call RSS after a clear_refs reset, the refusal key and whole text, the
      raw values (nu2, nu2_correction, lower, upper, ci_lower, ci_upper) and their digest: sha256
      over the 17-digit repr of nu2, nu2_correction, the ends, the limits and the key.
      P4_WARMUP=<small pickle>: one call on it first, so the memory process measures one call
      with lazy imports loaded (the gate's memory reading: P4_WARMUP set, 0 warm repeats).
  p4_gate.py kappa <pickle>
      The largest fold condition number of J_k, as the checkout's _stacks forms the folds.
  p4_gate.py separated <out pickle>
      C7: test_singular's separated fit (needs the head checkout's tests on PYTHONPATH).
  p4_gate.py scaled <s> <cf0|cf1> <out pickle>
      C-scaled: the wiring fit with W1 x s (test_plugin_stack_scale.scaled_fit), head's tests.

Threads are the environment's; the gate sets OMP, OpenBLAS, MKL, vecLib and numexpr to 1.
nu2 is read by wrapping omitted_variable._combined_elements, which both commits share
byte for byte, so the timed call is the shipped call plus one attribute read.
"""

import gc
import hashlib
import json
import math
import os
import pickle
import statistics
import sys
import threading
import time
import warnings

import numpy as np
import psutil

warnings.simplefilter("ignore")
mode = sys.argv[1]

if mode == "separated":
    from tests.unit.test_plugin_stack_scale import separated_fit

    with open(sys.argv[2], "wb") as fh:
        pickle.dump(separated_fit(), fh, protocol=pickle.HIGHEST_PROTOCOL)
    print(json.dumps({"separated": sys.argv[2]}))
    sys.exit(0)

if mode == "scaled":
    from tests.unit.test_plugin_stack_scale import scaled_fit

    s, cross_fit = float(sys.argv[2]), sys.argv[3] == "cf1"
    with open(sys.argv[4], "wb") as fh:
        pickle.dump(scaled_fit(s, cross_fit), fh, protocol=pickle.HIGHEST_PROTOCOL)
    print(json.dumps({"scaled": s, "cross_fit": cross_fit, "out": sys.argv[4]}))
    sys.exit(0)

with open(sys.argv[2], "rb") as fh:
    res = pickle.load(fh)
nu = res.repeats[0].nuisance

if mode == "kappa":
    # kappa is the condition number _stacks computes for each fold: the eigvalsh ratio of J_k on
    # the Cholesky route, and _pseudo_inverse's condition over the expected rank on the other
    # route (a rank-deficient design), recorded by wrapping both inside one _stacks call.
    import cleverly.sensitivity._mechanism_stack as ms

    readings = []
    _eigvalsh, _pseudo = np.linalg.eigvalsh, ms._pseudo_inverse

    def eigvalsh(matrix, *args, **kwargs):
        values = _eigvalsh(matrix, *args, **kwargs)
        readings.append(["cholesky", float(values[-1] / values[0]) if values[0] > 0 else math.inf])
        return values

    def pseudo(matrix, expected):
        out = _pseudo(matrix, expected)
        readings[-1] = ["pseudo_inverse", float(out[1])]
        return out

    np.linalg.eigvalsh, ms._pseudo_inverse = eigvalsh, pseudo
    folds = ms._stacks(nu.treatment_fits, nu, res.data)
    np.linalg.eigvalsh, ms._pseudo_inverse = _eigvalsh, _pseudo
    if isinstance(folds, ms.MechanismRefusal):
        print(json.dumps({"kappa": None, "refusal": folds.key}))
        sys.exit(0)
    print(
        json.dumps(
            {
                "pickle": os.path.basename(sys.argv[2]),
                "kappa": max(r[1] for r in readings),
                "folds": readings,
            }
        )
    )
    sys.exit(0)

assert mode == "call", mode
reps = int(sys.argv[3])
import cleverly.sensitivity.omitted_variable as ov
from cleverly.sensitivity import omitted_variable_bounds
from threadpoolctl import threadpool_info

seen = {}
_combined = ov._combined_elements


def _spy(draws, result):
    out = _combined(draws, result)
    seen["nu2"] = out.nu2
    return out


ov._combined_elements = _spy
key = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] else ("ate" if len(nu.arms) == 2 else "ate[1.0 vs 0.0]")
proc = psutil.Process()
n = res.data.n
d = len(res.data.covariate_names) + 1
design_mb = n * d * 8 / 1e6
VALUES = ("nu2", "nu2_correction", "lower", "upper", "ci_lower", "ci_upper")


def hwm():
    with open("/proc/self/status") as fh:
        return next(int(line.split()[1]) * 1024 for line in fh if line.startswith("VmHWM:"))


def one():
    gc.collect()
    seen.clear()
    base = proc.memory_info().rss
    peak = [base]
    stop = [False]

    def sample():
        while not stop[0]:
            peak[0] = max(peak[0], proc.memory_info().rss)
            time.sleep(0.05)

    th = threading.Thread(target=sample, daemon=True)
    th.start()
    with open("/proc/self/clear_refs", "w") as fh:
        fh.write("5")
    t0 = time.perf_counter()
    b = omitted_variable_bounds(res, key, nu2_estimator="plugin")
    wall = time.perf_counter() - t0
    stop[0] = True
    th.join()
    high = hwm()

    def read(name):
        try:  # a refused limit raises CapabilityError on access
            value = seen.get("nu2") if name == "nu2" else getattr(b, name, None)
        except Exception:
            return None
        return None if value is None else float(value)

    ref = b.limit_refusal
    values = {name: read(name) for name in VALUES}
    refusal = None if ref is None else ref.key
    text = "|".join(
        "None" if values[name] is None else f"{values[name]:.17g}" for name in VALUES
    ) + f"|{refusal}"
    return {
        "call_s": round(wall, 3),
        "refusal": refusal,
        "text": None if ref is None else ref.text,
        **values,
        "digest": hashlib.sha256(text.encode()).hexdigest(),
        "peak_MB": round((peak[0] - base) / 1e6),
        "hwm_MB": round((high - base) / 1e6),
        "pre_MB": round(base / 1e6),
    }


if os.environ.get("P4_WARMUP"):
    with open(os.environ["P4_WARMUP"], "rb") as fh:
        small = pickle.load(fh)
    omitted_variable_bounds(small, "ate", nu2_estimator="plugin")
    del small
recs = []
for rep in range(reps + 1):
    r = one()
    r["rep"] = rep
    recs.append(r)
    print(json.dumps(r), flush=True)
warm = recs[1:] or recs
summary = {
    "pickle": os.path.basename(sys.argv[2]),
    "key": key,
    "n": n,
    "d": d,
    "F": nu.folds.n_folds,
    "K": len(nu.arms),
    "design_MB": round(design_mb, 1),
    "cold_s": recs[0]["call_s"],
    "warm_s": [r["call_s"] for r in warm],
    "warm_median_s": statistics.median(r["call_s"] for r in warm),
    "peak_max_MB": max(r["peak_MB"] for r in recs),
    "hwm_max_MB": max(r["hwm_MB"] for r in recs),
    "peak_copies": round(max(r["peak_MB"] for r in recs) / design_mb, 3),
    "hwm_copies": round(max(r["hwm_MB"] for r in recs) / design_mb, 3),
    "digests": sorted({r["digest"] for r in recs}),
    "blas": [(i["internal_api"], i["num_threads"]) for i in threadpool_info()],
    "env_threads": {
        v: os.environ.get(v)
        for v in (
            "OMP_NUM_THREADS",
            "OPENBLAS_NUM_THREADS",
            "MKL_NUM_THREADS",
            "VECLIB_MAXIMUM_THREADS",
            "NUMEXPR_NUM_THREADS",
        )
    },
}
print("SUMMARY " + json.dumps(summary), flush=True)

"""X143 part 4 gate probe (rev 2): one bound call, cold then warm repeats, in one fresh process.

  measure2.py <pickle> <main|stream|stream2> <warm repeats> [key]
  P4_WARMUP=<small pickle>: one call on it first (lazy imports loaded, as the audit's baseline),
  so the first measured call's peak is the memory verdict (no import cost, no retained pages).
Each call: psutil peak (0.05 s) above that call's pre-call RSS, VmHWM after a clear_refs reset,
wall time, refusal key, values. Threads are the environment's (the gate sets them to 1).
"""
import gc, json, os, pickle, statistics, sys, threading, time, warnings
import numpy as np, psutil
warnings.simplefilter("ignore")
path, mode, reps = sys.argv[1], sys.argv[2], int(sys.argv[3])
from cleverly.sensitivity import omitted_variable_bounds
import cleverly.sensitivity.omitted_variable as ov
if mode == "stream":
    import importlib.util
    spec = importlib.util.spec_from_file_location("stream", os.environ["P4_PROTO1"] + "/stream.py")
    sys.path.insert(0, os.environ["P4_PROTO1"])
    import stream
    ov.plugin_mechanism_term = stream.plugin_mechanism_term
elif mode == "stream2":
    import stream2
    ov.plugin_mechanism_term = stream2.plugin_mechanism_term
elif mode == "stream3":
    import pytest, stream2, stream3
    _patch = pytest.MonkeyPatch()
    stream3.install(_patch)
with open(path, "rb") as fh:
    res = pickle.load(fh)
nu = res.repeats[0].nuisance
key = sys.argv[4] if len(sys.argv) > 4 else ("ate" if len(nu.arms) == 2 else "ate[1.0 vs 0.0]")
proc = psutil.Process()
n = res.data.n; d = len(res.data.covariate_names) + 1; F = nu.folds.n_folds; K = len(nu.arms)
design_mb = n * d * 8 / 1e6


def hwm():
    with open("/proc/self/status") as fh:
        return next(int(l.split()[1]) * 1024 for l in fh if l.startswith("VmHWM:"))


def one():
    gc.collect()
    base = proc.memory_info().rss
    peak = [base]; stop = [False]
    def sample():
        while not stop[0]:
            peak[0] = max(peak[0], proc.memory_info().rss); time.sleep(0.05)
    th = threading.Thread(target=sample, daemon=True); th.start()
    with open("/proc/self/clear_refs", "w") as fh:
        fh.write("5")
    t0 = time.perf_counter()
    b = omitted_variable_bounds(res, key, nu2_estimator="plugin")
    wall = time.perf_counter() - t0
    stop[0] = True; th.join()
    high = hwm()
    def read(name):
        try:
            return float(getattr(b, name))
        except Exception:
            return None
    ref = b.limit_refusal
    return {"call_s": round(wall, 2), "refusal": None if ref is None else ref.key,
            "nu2_correction": getattr(b, "nu2_correction", None),
            **{nm: read(nm) for nm in ("lower", "upper", "ci_lower", "ci_upper")},
            "peak_MB": round((peak[0] - base) / 1e6), "hwm_MB": round((high - base) / 1e6),
            "pre_MB": round(base / 1e6)}

if os.environ.get("P4_WARMUP"):
    with open(os.environ["P4_WARMUP"], "rb") as fh:
        small = pickle.load(fh)
    omitted_variable_bounds(small, "ate", nu2_estimator="plugin")
    del small
recs = []
for rep in range(reps + 1):
    if mode in ("stream2", "stream3"):
        stream2.SECTIONS.clear()
    r = one()
    if mode in ("stream2", "stream3"):
        r["sections"] = {k: round(v, 2) for k, v in stream2.SECTIONS.items()}
    r["rep"] = rep
    recs.append(r)
    print(json.dumps(r), flush=True)
warm = recs[1:] or recs
summary = {"mode": mode, "pickle": os.path.basename(path), "key": key, "n": n, "d": d, "F": F, "K": K,
           "design_MB": round(design_mb, 1), "cold_s": recs[0]["call_s"],
           "warm_s": [r["call_s"] for r in warm],
           "warm_median_s": statistics.median(r["call_s"] for r in warm),
           "peak_max_MB": max(r["peak_MB"] for r in recs), "hwm_max_MB": max(r["hwm_MB"] for r in recs),
           "peak_copies": round(max(r["peak_MB"] for r in recs) / design_mb, 2),
           "threads": os.environ.get("OPENBLAS_NUM_THREADS")}
print("SUMMARY " + json.dumps(summary), flush=True)

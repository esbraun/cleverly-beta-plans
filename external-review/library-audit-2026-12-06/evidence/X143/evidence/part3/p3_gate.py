"""X143 part 3 gate probe (plan-part3.md section 5): point covariate_balance at n = 100k.

Run from the audit folder (external-review/library-audit-2026-12-06) with PYTHONPATH set to a
pinned checkout's src plus the audit folder:
  $PY p3_gate.py fit  <n> <p> <arms> <pickle>   fit once (L0 learners) and pickle the result
  $PY p3_gate.py call <pickle>                   one covariate_balance call in this fresh process
The fit uses no code the part changes, so one pickle per cell serves both commits. ``call``
prints wall time, the table copy size (n by the columns of one contrast), the psutil peak above the pre-call RSS (0.05 s sampler), the kernel's high-water mark
after the call minus the pre-call RSS (the second reading: ``5`` written to
``/proc/self/clear_refs`` just before the call resets ``VmHWM`` to the current RSS, so the
load's peak does not count), and a
sha256 over every field of the returned table, floats compared as their bytes.
"""
import dataclasses, gc, hashlib, json, pickle, sys, threading, time, warnings

import numpy as np, psutil

warnings.simplefilter("ignore")
mode = sys.argv[1]
if mode == "fit":
    import cleverly
    from harness import data
    from harness.learners import l0
    n, p, arms, out = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    frame, truth = data.make("point", n=n, p=p, outcome="binary",
                             treatment="binary" if arms == 2 else "multi")
    eff = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**truth.design)).identify(cleverly.ATE())
    t0 = time.perf_counter()
    res = eff.estimate(outcome_learner=l0("classification"), treatment_learner=l0("classification"), random_state=0)
    with open(out, "wb") as fh:
        pickle.dump(res, fh, protocol=pickle.HIGHEST_PROTOCOL)
    print(json.dumps({"fit_s": round(time.perf_counter() - t0, 1), "n": n, "p": p, "arms": arms}), flush=True)
    sys.exit(0)

from cleverly.sensitivity import covariate_balance

with open(sys.argv[2], "rb") as fh:
    res = pickle.load(fh)
gc.collect()


def bits(v):
    if isinstance(v, (float, np.floating)):
        return np.float64(v).tobytes().hex()
    if isinstance(v, np.ndarray):
        return (v.dtype.str, v.shape, np.ascontiguousarray(v).tobytes().hex())
    if dataclasses.is_dataclass(v) and not isinstance(v, type):
        return [type(v).__name__] + [(f.name, bits(getattr(v, f.name))) for f in dataclasses.fields(v)]
    if isinstance(v, dict):
        return {str(k): bits(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [bits(x) for x in v]
    return repr(v)


proc = psutil.Process()
base = proc.memory_info().rss
peak = [base]; stop = [False]


def sample():
    while not stop[0]:
        peak[0] = max(peak[0], proc.memory_info().rss); time.sleep(0.05)


def hwm():
    with open("/proc/self/status") as fh:
        return next(int(line.split()[1]) * 1024 for line in fh if line.startswith("VmHWM:"))


th = threading.Thread(target=sample); th.start()
with open("/proc/self/clear_refs", "w") as fh:
    fh.write("5")
reset = hwm()
t0 = time.perf_counter()
table = covariate_balance(res)
wall = time.perf_counter() - t0
stop[0] = True; th.join()
high = hwm()
rec = {
    "call_s": round(wall, 2),
    "peak_above_MB": round((peak[0] - base) / 1e6),
    "hwm_above_MB": round((high - base) / 1e6),
    "hwm_reset_above_MB": round((reset - base) / 1e6),
    "pre_call_MB": round(base / 1e6),
}
if dataclasses.is_dataclass(table):
    rec["table_fields"] = [f.name for f in dataclasses.fields(table)]
rec["table_rows"] = len(table.rows)
rec["contrasts"] = len(table.contrasts)
# One table copy: n rows by one column per table entry of a contrast, 8 bytes each.
rec["copy_MB"] = round(table.n * (len(table.rows) // len(table.contrasts)) * 8 / 1e6)
rec["table_sha256"] = hashlib.sha256(repr(bits(table)).encode()).hexdigest()
print(json.dumps(rec), flush=True)

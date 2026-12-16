"""X143 part 4 measurement probe: omitted_variable_bounds(nu2_estimator="plugin") on main.

Run from the audit folder with PYTHONPATH=<checkout>/src:<checkout>:<audit folder>.
  measure.py fit  <n> <p> <folds> <arms> <solver> <pickle>   fit once and pickle
  measure.py call <pickle> [prof] [stream]                   one bound call in a fresh process;
                                                             stream: the proto/stream.py path
`solver` is "nc" (newton-cholesky, tol 1e-10) or "lbfgs" (C=1, max_iter=2000, the part-3 setup).
`call` prints wall time, refusal key, the psutil peak (0.05 s) above the pre-call RSS, the VmHWM
reading after a clear_refs reset, the design copy size (n x d x 8), and P.
"""
import gc, json, os, pickle, sys, threading, time, warnings
import numpy as np, psutil
warnings.simplefilter("ignore")
mode = sys.argv[1]
if mode == "fit":
    import cleverly
    from harness import data
    from harness.learners import l0
    from sklearn.linear_model import LogisticRegression
    n, p, folds, arms, solver, out = (int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]),
                                      int(sys.argv[5]), sys.argv[6], sys.argv[7])
    frame, truth = data.make("point", n=n, p=p, outcome="binary",
                             treatment="binary" if arms == 2 else "multi")
    eff = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**truth.design)).identify(cleverly.ATE())
    lr = (LogisticRegression(C=1.0, solver="newton-cholesky", tol=1e-10, max_iter=200)
          if solver == "nc" else LogisticRegression(C=1.0, max_iter=2000))
    t0 = time.perf_counter()
    res = eff.estimate(outcome_learner=l0("classification"), treatment_learner=lr,
                       random_state=0, **({"cross_fit": False} if folds == 1 else {"n_folds": folds}))
    with open(out, "wb") as fh:
        pickle.dump(res, fh, protocol=pickle.HIGHEST_PROTOCOL)
    nu = res.repeats[0].nuisance
    print(json.dumps({"fit_s": round(time.perf_counter() - t0, 1), "n": n, "p": p,
                      "folds": nu.folds.n_folds, "cols": len(res.data.covariate_names)}), flush=True)
    sys.exit(0)

from cleverly.sensitivity import omitted_variable_bounds
if "stream" in sys.argv[3:]:
    import cleverly.sensitivity.omitted_variable as ov
    import stream  # the prototype (proto/ on PYTHONPATH)
    ov.plugin_mechanism_term = stream.plugin_mechanism_term
with open(sys.argv[2], "rb") as fh:
    res = pickle.load(fh)
gc.collect()
prof = "prof" in sys.argv[3:]
proc = psutil.Process()
base = proc.memory_info().rss
peak = [base]; stop = [False]
def sample():
    while not stop[0]:
        peak[0] = max(peak[0], proc.memory_info().rss); time.sleep(0.05)
def hwm():
    with open("/proc/self/status") as fh:
        return next(int(l.split()[1]) * 1024 for l in fh if l.startswith("VmHWM:"))
th = threading.Thread(target=sample, daemon=True); th.start()
with open("/proc/self/clear_refs", "w") as fh:
    fh.write("5")
if prof:
    import cProfile, pstats
    pr = cProfile.Profile(); pr.enable()
t0 = time.perf_counter()
key = "ate" if len(res.repeats[0].nuisance.arms) == 2 else "ate[1.0 vs 0.0]"
b = omitted_variable_bounds(res, key, nu2_estimator="plugin")
wall = time.perf_counter() - t0
if prof:
    pr.disable()
stop[0] = True; th.join()
high = hwm()
n = res.data.n
d = len(res.data.covariate_names) + 1
F = res.repeats[0].nuisance.folds.n_folds
K = len(res.repeats[0].nuisance.arms)
ref = b.limit_refusal


def read(name):
    try:
        return float(getattr(b, name))
    except Exception:  # a refused limit
        return None

rec = {"call_s": round(wall, 2), "refusal": None if ref is None else ref.key,
       "nu2_correction": getattr(b, "nu2_correction", None),
       **{name: read(name) for name in ("lower", "upper", "ci_lower", "ci_upper")},
       "peak_above_MB": round((peak[0] - base) / 1e6), "hwm_above_MB": round((high - base) / 1e6),
       "pre_call_MB": round(base / 1e6), "n": n, "d": d, "F": F, "K": K,
       "P": F * (K - 1) * d + 1, "design_MB": round(n * d * 8 / 1e6, 1),
       "nP_MB": round(n * (F * (K - 1) * d + 1) * 8 / 1e6)}
print(json.dumps(rec), flush=True)
if prof:
    pstats.Stats(pr).sort_stats("tottime").print_stats(14)

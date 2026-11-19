"""J2d stage 0: traced peak and retained bytes of LTMLE-family fits over a grid. Usage: grid.py N OUT.jsonl

One process; each fit runs after gc.collect() under a fresh tracemalloc start. Records the
fit's counts (n, T, R, H, folds, repeats, estimator, outcome kind) and the bytes.
"""
import gc, itertools, json, sys, time, tracemalloc, warnings
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.learners import GLM
from cleverly.longitudinal import IPSI, LTMLE, SDR
from cleverly.interventions import Incremental
sys.path.insert(0, ".")
from tfix import make

n, out = int(sys.argv[1]), sys.argv[2]
SEED = 20261114
def learners(folds):
    return dict(outcome_learner=GLM(family="binomial"), treatment_learner=LogisticRegression(max_iter=1000),
                n_folds=folds, random_state=SEED, simultaneous=False, pseudo_learner=LinearRegression())
def static(R, T):
    regs = {"always": 1, "never": 0, "first": (1,) + (0,) * (T - 1), "last": (0,) * (T - 1) + (1,)}
    return dict(list(regs.items())[:R])
def tilts(R):
    return dict(list({"double": Incremental(2.0), "half": Incremental(0.5), "up": Incremental(1.5), "down": Incremental(0.75)}.items())[:R])

cases = []
for est, T, R, folds in itertools.product(("ltmle_eos", "ltmle_surv", "sdr", "ipsi"), (2, 4, 8), (1, 2, 4), (1, 3)):
    if est == "ltmle_surv":
        for H in sorted({1, T // 2 or 1, T}):
            cases.append((est, T, R, folds, H, 1))
    else:
        cases.append((est, T, R, folds, 1, 1))
cases += [("ltmle_eos", 4, 2, 3, 1, 2), ("ltmle_surv", 4, 2, 3, 4, 2), ("sdr", 4, 2, 3, 1, 2), ("ipsi", 4, 2, 3, 1, 2)]
frames = {}
with open(out, "a") as fh:
    for est, T, R, folds, H, repeats in cases:
        survival = est == "ltmle_surv"
        key = (T, survival)
        if key not in frames:
            frames[key] = make(n, T, survival=survival)
        frame, tv = frames[key]
        cols = dict(outcome=[f"Y{t}" for t in range(1, T + 1)] if survival else "Y",
                    treatment=[f"A{t}" for t in range(1, T + 1)], baseline=["W1", "W2"], time_varying=tv)
        kw = learners(folds)
        if repeats > 1:
            kw["repeats"] = repeats
        if survival:
            kw["horizons"] = list(range(T - H + 1, T + 1))
        cls = {"ltmle_eos": LTMLE, "ltmle_surv": LTMLE, "sdr": SDR, "ipsi": IPSI}[est]
        regimens = tilts(R) if est == "ipsi" else static(R, T)
        gc.collect(); tracemalloc.start(); base = tracemalloc.get_traced_memory()[0]
        start = time.perf_counter(); status = "ok"; err = None
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                result = cls(regimens, **kw).fit(frame, **cols)
        except Exception as e:
            status, err, result = "refused", f"{type(e).__name__}: {str(e)[:200]}", None
        seconds = time.perf_counter() - start
        peak = tracemalloc.get_traced_memory()[1] - base
        del frame
        gc.collect(); retained = tracemalloc.get_traced_memory()[0] - base
        tracemalloc.stop()
        rec = dict(est=est, n=n, T=T, R=R, folds=folds, H=H, repeats=repeats, status=status, error=err,
                   peak=peak, retained=retained, seconds=seconds)
        del result
        fh.write(json.dumps(rec) + "\n"); fh.flush()
        frame = frames[key][0]
        print(est, T, R, folds, H, repeats, status, round(peak / 2**20, 1), round(retained / 2**20, 1), round(seconds, 1), flush=True)

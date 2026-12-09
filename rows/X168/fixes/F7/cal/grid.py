"""X168-F7 drift calibration grid. Usage: grid.py OUT.jsonl SET [SET ...]

The J2d instrument as F6's grid (plans rows/X168/fixes/F6/cal/grid.py): each fit runs in this
process after gc.collect() under a fresh tracemalloc start, after a warm-up fit. The guard's
counts and prediction are recorded (``_memory_guard.check_fit`` is wrapped). ``drift.run_drift``
is wrapped: the bytes live at its entry (``retained``) and its own peak above them
(``drift_peak``) are recorded beside the whole traced peak.

Fixtures: ``make_point_survival`` (one baseline treatment, censoring on unless the cell says
otherwise), W1, W2 and ``P`` extra standard normal columns (width = P + 3 with the treatment),
grid 1..T (node hazards scaled by 6 / T from T 20 on), logistic learners, ``SurvivalDRTMLE`` through ``DRTMLEMethod`` with arms 1 and 0.
Sets: ``fit``, ``check``, ``small`` (a 2-cell smoke). Cells already in OUT are skipped.
"""
import dataclasses, gc, json, sys, time, tracemalloc, warnings

import numpy as np
from sklearn.linear_model import LogisticRegression

from cleverly import CausalStudy, RegimeContrast, TimeToEvent
from cleverly.datasets import make_point_survival
from cleverly.longitudinal import _memory_guard as G
from cleverly.longitudinal import drift as D
from cleverly.methods import DRTMLEMethod

SEED = 20261207
out_path, sets = sys.argv[1], sys.argv[2:]


def checkpoints(T):
    return tuple(sorted({max(1, T // 4), max(1, T // 2), max(1, (3 * T) // 4), T}))


def cells(name):
    base = dict(F=10, censoring=True, pooled=False, horizons=None)
    c = []
    if name == "small":
        return [dict(base, n=2000, T=4, P=2), dict(base, n=2000, T=8, P=2, horizons=(2, 4))]
    if name == "fit":
        for n in (5000, 20000, 100000):
            for T in (4, 8, 20):
                for P in (2, 98):
                    c.append(dict(base, n=n, T=T, P=P))
        for n in (5000, 20000):
            for T in (30, 40):
                c.append(dict(base, n=n, T=T, P=2))
        c.append(dict(base, n=20000, T=20, P=18, horizons=(4, 8)))
        c.append(dict(base, n=20000, T=20, P=18, horizons=(20,)))
        return c
    if name == "check":
        return [dict(base, n=50000, T=12, P=46),
                dict(base, n=20000, T=8, P=18, F=1),
                dict(base, n=20000, T=8, P=18, pooled=True),
                dict(base, n=50000, T=12, P=18, horizons=(3, 6)),
                dict(base, n=20000, T=8, P=18, censoring=False)]
    raise SystemExit(f"unknown set {name}")


def run_args(case):
    n, T, P = case["n"], case["T"], case["P"]
    # From 20 nodes on, every node's hazard is scaled by 6 / T, so that units stay at risk to
    # the last node (the unscaled law leaves about 0.5% at 20 nodes and none at 40).
    scale = {k: 6.0 / T for k in range(1, T + 1)} if T >= 20 else None
    frame, _ = make_point_survival(n=n, seed=SEED, n_times=T, censoring=case["censoring"],
                                   hazard_scale=scale)
    rng = np.random.default_rng([SEED, 7])
    for k in range(P):
        frame[f"X{k}"] = rng.normal(size=n)
    design = TimeToEvent(time="time", event="event", treatment="A",
                         baseline=("W1", "W2", *[f"X{k}" for k in range(P)]), grid=tuple(range(1, T + 1)))
    horizons = tuple(case["horizons"] or checkpoints(T))
    LR = LogisticRegression(max_iter=1000)
    kw = dict(treatment_learner=LR, censoring_learner=LR, outcome_learner=LR, method=DRTMLEMethod(),
              random_state=SEED, cross_fit=case["F"] > 1)
    if case["F"] > 1:
        kw["n_folds"] = case["F"]
    if case["pooled"]:
        kw["hazard_pooling"] = "pooled"
    return CausalStudy(frame, design=design), RegimeContrast({"a1": 1, "a0": 0}, reference="a0", horizons=horizons), kw


record: dict = {}
real_check = G.check_fit


def spy_check(estimator, data, **counts):
    prediction = real_check(estimator, data, **counts)
    if "counts" not in record:
        record["counts"] = dataclasses.asdict(prediction.counts)
        record["predicted"] = prediction.predicted
        record["draw"] = prediction.draw
        record["drift"] = prediction.drift
    return prediction


real_run_drift = D.run_drift


def spy_run_drift(*args, **kwargs):
    if not tracemalloc.is_tracing():
        return real_run_drift(*args, **kwargs)
    live, before = tracemalloc.get_traced_memory()
    record["max_before_drift"] = before
    tracemalloc.reset_peak()
    try:
        return real_run_drift(*args, **kwargs)
    finally:
        _, peak = tracemalloc.get_traced_memory()
        record["retained"] = live
        record["drift_peak"] = peak - live


setattr(G, "check_fit", spy_check)
setattr(D, "run_drift", spy_run_drift)


def run(case):
    global record
    record = {}
    study, estimand, kw = run_args(case)
    gc.collect()
    tracemalloc.start()
    t = time.perf_counter()
    error = None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            study.estimate(estimand, **kw)
        except Exception as exc:
            error = f"{type(exc).__name__}: {str(exc)[:300]}"
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    overall = max(peak, record.get("max_before_drift", 0),
                  record.get("retained", 0) + record.get("drift_peak", 0))
    return dict(case=case, counts=record.get("counts"), predicted=record.get("predicted"),
                draw=record.get("draw"), drift=record.get("drift"), retained=record.get("retained"),
                drift_peak=record.get("drift_peak"), before_drift=record.get("max_before_drift"),
                peak=overall, seconds=time.perf_counter() - t, error=error)


done = set()
try:
    for line in open(out_path):
        done.add(json.dumps(json.loads(line)["case"], sort_keys=True))
except FileNotFoundError:
    pass

run(dict(F=2, censoring=True, pooled=False, horizons=None, n=1000, T=4, P=2))  # warm-up
for name in sets:
    for case in cells(name):
        key = json.dumps(case, sort_keys=True)
        if key in done:
            continue
        row = run(case)
        with open(out_path, "a") as fh:
            fh.write(json.dumps(row) + "\n")
        print(case["n"], case["T"], case["P"], case["F"], case["horizons"], "peak MB", round(row["peak"] / 1e6, 1),
              "retained", round((row["retained"] or 0) / 1e6, 1), "drift", round((row["drift_peak"] or 0) / 1e6, 1),
              "draw", round((row["draw"] or 0) / 1e6, 1), "s", round(row["seconds"], 1), row["error"] or "", flush=True)

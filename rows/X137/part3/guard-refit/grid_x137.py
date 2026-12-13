"""X168-F6 pooled calibration grid, with X137's high-at-risk sets. Usage: grid_x137.py OUT.jsonl SET [SET ...]

X137 adds ``atrisk`` (fitted) and ``atrisk_check`` (held out): the same fixture with 99% of units
followed to the last node event-free (implementation review 4), so nearly every stacked row is at
risk and the gathered training rows and the whole single-fold stack are as large as they get.

The J2d instrument (plans b0e199f, rows/X106/J2/evidence/2026-11-19-j2d/rev9/grid.py): each fit runs
in this process after gc.collect() under a fresh tracemalloc start, after a warm-up fit at 1,000
rows. The guard's own counts are recorded (``_memory_guard.check_fit`` is wrapped). Each pooled
phase (``sequential.fit_pooled_censoring``, which serves censoring and the competing factor, and
``hazard._fit_pooled_hazards``) is wrapped: the traced peak before it, its own traced peak above
the bytes live at its start, and the peak after it are recorded, so a cell's peak can be placed in
a pooled phase or in the recursion.

Fixtures: ``make_point_survival`` (one baseline treatment, censoring on), ``P`` extra standard
normal baseline columns beside W1 and W2 (width = P + 3 with the treatment), the grid 1..T,
calibration learners only (logistic, linear). Sets: ``fit`` (the plan's 60 fitted cells), ``check``
(held-out cells), ``small`` (a 2-cell smoke). Cells already in OUT are skipped.
"""
import dataclasses, gc, itertools, json, sys, time, tracemalloc, warnings

import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.datasets import make_point_survival
from cleverly.longitudinal import LTMLE, SDR, LongitudinalData
from cleverly.longitudinal import _memory_guard as G
from cleverly.longitudinal import hazard as H
from cleverly.longitudinal import sequential as S

SEED = 20261207
out_path, sets = sys.argv[1], sys.argv[2:]


def logistic():
    return LogisticRegression(max_iter=1000)


def cells(name):
    c = []
    base = dict(R=2, J=1, F=10, est=None, eliminate=False, separable=False)
    if name == "small":
        return [dict(base, est="hz", n=2000, T=4, P=2), dict(base, est="im", n=2000, T=4, P=2)]
    if name == "atrisk":
        for est in ("im", "hz", "sdr"):
            for T, P, F in itertools.product((8, 20), (18, 98), (10, 1)):
                c.append(dict(base, est=est, n=20000, T=T, P=P, F=F, keep=0.99))
        for est in ("im", "hz"):
            for F in (10, 1):
                c.append(dict(base, est=est, n=100000, T=20, P=98, F=F, keep=0.99))
        return c
    if name == "atrisk_check":
        return [dict(base, est=est, n=50000, T=12, P=48, keep=0.99) for est in ("im", "hz", "sdr")]
    if name == "fit":
        for est in ("im", "hz", "sdr"):
            for T, P in itertools.product((4, 8, 20), (2, 18, 98)):
                c.append(dict(base, est=est, n=20000, T=T, P=P))
            for F in (1, 10):
                c.append(dict(base, est=est, n=5000, T=8, P=18, F=F))
            c.append(dict(base, est=est, n=100000, T=4, P=2))
            c.append(dict(base, est=est, n=100000, T=20, P=98))
        for R, J, F in ((3, 1, 10), (2, 2, 10), (2, 1, 1), (3, 2, 1)):
            c.append(dict(base, est="hz", n=20000, T=8, P=18, R=R, J=J, F=F))
        for est in ("im", "sdr"):
            c.append(dict(base, est=est, n=20000, T=8, P=18, R=3))
            c.append(dict(base, est=est, n=20000, T=20, P=18, F=1))
        c.append(dict(base, est="hz", n=20000, T=20, P=18, F=1))
        c.append(dict(base, est="hz", n=20000, T=4, P=98, F=1))
        return c
    if name == "sep":
        return [dict(base, est="hz", n=20000, T=8, P=18, J=2, separable=True)]
    if name == "check":
        return [dict(base, est="hz", n=20000, T=8, P=18, J=2, separable=True),
                dict(base, est="hz", n=20000, T=8, P=18, J=2, eliminate=True),
                dict(base, est="im", n=20000, T=8, P=18, J=2, eliminate=True),
                dict(base, est="hz", n=50000, T=12, P=48),
                dict(base, est="im", n=50000, T=12, P=48),
                dict(base, est="sdr", n=50000, T=12, P=48)]
    raise SystemExit(f"unknown set {name}")


def data_for(case):
    n, T, P, J = case["n"], case["T"], case["P"], case["J"]
    frame, _ = make_point_survival(n=n, seed=SEED, n_times=T, causes=J)
    if "keep" in case:
        # Follow this share of units to the last node event-free, so nearly every stacked row
        # is at risk (X137 implementation review 4).
        keep = np.random.default_rng([SEED, 9]).random(n) < case["keep"]
        frame.loc[keep, "time"] = T
        frame.loc[keep, "event"] = 0
    rng = np.random.default_rng([SEED, 5])
    for k in range(P):
        frame[f"X{k}"] = rng.normal(size=n)
    causes = {1: "relapse", 2: "death"} if J == 2 else None
    return LongitudinalData.from_time_to_event(
        frame, time="time", event="event", treatment="A",
        baseline=["W1", "W2"] + [f"X{k}" for k in range(P)], grid=list(range(1, T + 1)),
        **(dict(causes=causes) if causes else {}),
        **(dict(eliminate=["death"]) if case["eliminate"] else {}))


def engine_for(case):
    kw = dict(treatment_learner=logistic(), censoring_learner=logistic(), n_folds=case["F"],
              random_state=SEED, hazard_pooling="pooled", horizons=[case["T"]], simultaneous=False)
    if case["J"] > 1:
        kw["competing_learner"] = logistic()
    regimens = {"a1": 1, "a0": 0, "a1b": 1}
    regimens = dict(list(regimens.items())[:case["R"]])
    if case["est"] == "hz":
        kw.update(outcome_learner=logistic(), survival_model="hazard")
        if case["separable"]:
            from cleverly.longitudinal import Separable
            regimens = {"a0": 0, "sep": Separable(arms={"death": 0, "relapse": 1}, first="death")}
            kw["targeting"] = "one_step"
        return LTMLE(regimens, **kw)
    kw.update(outcome_learner=LinearRegression(), pseudo_learner=LinearRegression())
    return (SDR if case["est"] == "sdr" else LTMLE)(regimens, **kw)


record: dict = {}
real_check = G.check_fit


def spy_check(estimator, data, **counts):
    prediction = real_check(estimator, data, **counts)
    if "counts" not in record:
        record["counts"] = dataclasses.asdict(prediction.counts)
        record["predicted"] = prediction.predicted
        record["draw"] = prediction.draw
    return prediction


def phase(name, real):
    def wrapped(*args, **kwargs):
        if not tracemalloc.is_tracing():
            return real(*args, **kwargs)
        current, before = tracemalloc.get_traced_memory()
        tracemalloc.reset_peak()
        t = time.perf_counter()
        try:
            return real(*args, **kwargs)
        finally:
            after_current, peak = tracemalloc.get_traced_memory()
            record.setdefault("phases", []).append(dict(
                phase=name, live_at_start=current, peak=peak, peak_above_start=peak - current,
                live_at_end=after_current, peak_before=before, seconds=time.perf_counter() - t))
            # keep the overall maximum: the larger of the phase's peak and what came before
            record["max_before_phases"] = max(record.get("max_before_phases", 0), before)
    return wrapped


G.check_fit = spy_check
S.fit_pooled_censoring = phase("censoring", S.fit_pooled_censoring)
H._fit_pooled_hazards = phase("hazards", H._fit_pooled_hazards)


def run(case):
    global record
    record = {}
    try:
        data = data_for(case)
        engine = engine_for(case)
    except Exception as exc:  # a refusal at construction: no fit
        return dict(case=case, counts=None, predicted=None, draw=None, peak=0, pooled_peak=0,
                    in_pooled=False, phases=[], retained=0, seconds=0.0,
                    error=f"{type(exc).__name__}: {str(exc)[:300]}")
    gc.collect()
    tracemalloc.start()
    t = time.perf_counter()
    error = None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            engine.fit(data)
        except Exception as exc:  # a refusal records the peak up to it
            error = f"{type(exc).__name__}: {str(exc)[:300]}"
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    phases = record.get("phases", [])
    overall = max([peak] + [p["peak"] for p in phases] + [record.get("max_before_phases", 0)])
    pooled_peak = max([p["peak"] for p in phases], default=0)
    return dict(case=case, counts=record.get("counts"), predicted=record.get("predicted"),
                draw=record.get("draw"), peak=overall, pooled_peak=pooled_peak,
                in_pooled=bool(phases) and pooled_peak >= overall, phases=phases,
                retained=current, seconds=time.perf_counter() - t, error=error)


done = set()
try:
    for line in open(out_path):
        done.add(json.dumps(json.loads(line)["case"], sort_keys=True))
except FileNotFoundError:
    pass

run(dict(R=2, J=1, F=2, est="hz", n=1000, T=4, P=2, eliminate=False, separable=False))  # warm-up
run(dict(R=2, J=1, F=2, est="im", n=1000, T=4, P=2, eliminate=False, separable=False))
for name in sets:
    for case in cells(name):
        key = json.dumps(case, sort_keys=True)
        if key in done:
            continue
        row = run(case)
        with open(out_path, "a") as fh:
            fh.write(json.dumps(row) + "\n")
        print(case["est"], case["n"], case["T"], case["P"], case["F"], "peak MB",
              round(row["peak"] / 1e6, 1), "pooled MB", round(row["pooled_peak"] / 1e6, 1),
              "pred MB", round((row["predicted"] or 0) / 1e6, 1), "s", round(row["seconds"], 1),
              row["error"] or "", flush=True)

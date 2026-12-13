"""X137 part 2a guard recheck (plan section 3): node-wise guard prediction over traced peak.

Usage: grid_f9.py OUT.jsonl. Run once on the code before part 2a and once after (PYTHONPATH).
Instrument as in the J2d grid and ``rows/X137/cal/grid_x137.py``: each fit after gc.collect()
under a fresh tracemalloc start, after warm-up fits; the guard's own prediction is recorded by
wrapping ``_memory_guard.check_fit``. Families reached by part 2a: ltmle, sdr, ipsi (multi-node
binary treatment with censoring, the audit harness's longitudinal law), hazard_one_node and
hazard_separable (point survival), hazard_paths (two treatment nodes, survival). Calibration
learners only (logistic, linear), node-wise pooling, 10 folds unless F says otherwise.
"""
import dataclasses, gc, itertools, json, sys, time, tracemalloc, warnings

import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression

sys.path.insert(0, "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06")
from harness.data import longitudinal  # noqa: E402

from cleverly.datasets import make_longitudinal_survival, make_point_survival  # noqa: E402
from cleverly.longitudinal import IPSI, LTMLE, SDR, LongitudinalData  # noqa: E402
from cleverly.longitudinal import _memory_guard as G  # noqa: E402
from cleverly.longitudinal.regimen import Incremental  # noqa: E402

SEED = 20261209
out_path = sys.argv[1]


def logistic():
    return LogisticRegression(max_iter=1000)


def cells():
    c = []
    for est in ("im", "sdr", "ipsi"):
        for n, T, P, R in itertools.product((5000, 20000), (3, 5), (10, 50), (2, 3)):
            c.append(dict(est=est, n=n, T=T, P=P, R=R, F=10))
        c.append(dict(est=est, n=20000, T=5, P=50, R=3, F=1))
        c.append(dict(est=est, n=100000, T=5, P=50, R=3, F=10))
    for est in ("hz1", "hzpath"):
        for n, T, P, R in itertools.product((5000, 20000), (4, 8), (10, 50), (2, 3)):
            if est == "hzpath" and T == 8:
                continue
            c.append(dict(est=est, n=n, T=T, P=P, R=R, F=10))
        c.append(dict(est=est, n=20000, T=4, P=50, R=3, F=1))
        c.append(dict(est=est, n=100000, T=4, P=50, R=3, F=10))
    for n, P in itertools.product((5000, 20000), (10, 50)):
        c.append(dict(est="hzsep", n=n, T=6, P=P, R=2, F=10))
    return c


def extra(frame, n, P):
    rng = np.random.default_rng([SEED, 5])
    for k in range(P):
        frame[f"X{k}"] = rng.normal(size=n)
    return [f"X{k}" for k in range(P)]


def fit_case(case):
    est, n, T, P, R, F = (case[k] for k in ("est", "n", "T", "P", "R", "F"))
    kw = dict(treatment_learner=logistic(), censoring_learner=logistic(), n_folds=F,
              random_state=SEED, simultaneous=False)
    if est in ("im", "sdr", "ipsi"):
        frame, truth = longitudinal(n, P, nodes=T, time_varying=2, seed=0, n_truth=1000)
        design = dict(truth.design)
        if est == "ipsi":
            regimens = [Incremental(d) for d in (1.0, 2.0, 0.5)[:R]]
            engine = IPSI(regimens, outcome_learner=LinearRegression(),
                          pseudo_learner=LinearRegression(), **kw)
        else:
            plans = {"always": 1, "never": 0, "late": tuple([0] * (T - 1) + [1])}
            plans = dict(list(plans.items())[:R])
            engine = (SDR if est == "sdr" else LTMLE)(
                plans, outcome_learner=logistic(), pseudo_learner=LinearRegression(), **kw)
        return engine, (frame, design)
    if est == "hzpath":
        frame, _ = make_longitudinal_survival(n=n, seed=SEED)
        names = extra(frame, n, P)
        plans = dict(list({"always": 1, "never": 0, "first": (1, 0)}.items())[:R])
        engine = LTMLE(plans, outcome_learner=logistic(), pseudo_learner=LinearRegression(),
                       survival_model="hazard", targeting="one_step", **kw)
        roles = dict(outcome=["Y1", "Y2"], treatment=["A1", "A2"], baseline=["W1", "W2", *names],
                     time_varying=[[], ["L2"]], censoring=["C1", "C2"])
        return engine, (frame, roles)
    J = 2 if est == "hzsep" else 1
    frame, _ = make_point_survival(n=n, seed=SEED, n_times=T, causes=J)
    names = extra(frame, n, P)
    causes = {1: "relapse", 2: "death"} if J == 2 else None
    data = LongitudinalData.from_time_to_event(
        frame, time="time", event="event", treatment="A", baseline=["W1", "W2", *names],
        grid=list(range(1, T + 1)), **(dict(causes=causes) if causes else {}))
    if est == "hzsep":
        from cleverly.longitudinal import Separable
        kw["competing_learner"] = logistic()
        regimens = {"a0": 0, "sep": Separable(arms={"death": 0, "relapse": 1}, first="death")}
    else:
        regimens = dict(list({"a1": 1, "a0": 0, "a1b": 1}.items())[:R])
    engine = LTMLE(regimens, outcome_learner=logistic(), survival_model="hazard",
                   targeting="one_step", horizons=[T], **kw)
    return engine, data


record: dict = {}
real_check = G.check_fit


def spy_check(estimator, data, **counts):
    prediction = real_check(estimator, data, **counts)
    if "counts" not in record:
        record["counts"] = dataclasses.asdict(prediction.counts)
        record["predicted"] = prediction.predicted
        record["draw"] = prediction.draw
    return prediction


G.check_fit = spy_check


def run(case):
    global record
    record = {}
    engine, data = fit_case(case)
    gc.collect()
    tracemalloc.start()
    t = time.perf_counter()
    error = None
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            if isinstance(data, tuple):
                frame, roles = data
                if "outcome" in roles and isinstance(roles["outcome"], str):
                    engine.fit(frame, **roles)
                else:
                    engine.fit(frame, **roles)
            else:
                engine.fit(data)
        except Exception as exc:
            error = f"{type(exc).__name__}: {str(exc)[:300]}"
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    counts = record.get("counts") or {}
    return dict(case=case, family=counts.get("family"), predicted=record.get("predicted"),
                draw=record.get("draw"), peak=peak, retained=current,
                seconds=time.perf_counter() - t, error=error)


done = set()
try:
    for line in open(out_path):
        done.add(json.dumps(json.loads(line)["case"], sort_keys=True))
except FileNotFoundError:
    pass

for warm in ("im", "hz1", "ipsi"):
    run(dict(est=warm, n=1000, T=3, P=2, R=2, F=2))
for case in cells():
    key = json.dumps(case, sort_keys=True)
    if key in done:
        continue
    row = run(case)
    with open(out_path, "a") as fh:
        fh.write(json.dumps(row) + "\n")
    ratio = (row["predicted"] or 0) / row["peak"] if row["peak"] else 0
    print(case, row["family"], "peak MB", round(row["peak"] / 1e6, 1), "pred/peak",
          round(ratio, 2), "s", round(row["seconds"], 1), row["error"] or "", flush=True)

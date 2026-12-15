"""X168 probe 22: where SurvivalDRTMLE's memory goes, against hazard LTMLE on the same data.

n 30,000, 20 intervals, W1, W2 and 98 extra normal columns, logistic learners, cross-fitted
(default folds). tracemalloc peak of the whole fit, and per phase (the bytes live at its start and
its own peak above them): the mechanism fit, ``fit_hazards`` and ``run_drift``, and inside it
``paper_view`` and ``target_drift`` (one per arm, and per arm and horizon).
Usage: p22_drift_memory.py
"""
import functools, gc, time, tracemalloc, warnings

import numpy as np
from sklearn.linear_model import LogisticRegression

from cleverly import CausalStudy, RegimeContrast, TimeToEvent
from cleverly.datasets import make_point_survival
from cleverly.longitudinal import drift as D
from cleverly.longitudinal.estimator import LTMLE
from cleverly.methods import DRTMLEMethod

n, T, P = 30000, 20, 98
frame, _ = make_point_survival(n=n, seed=22, n_times=T)
rng = np.random.default_rng(22)
for k in range(P):
    frame[f"X{k}"] = rng.normal(size=n)
design = TimeToEvent(time="time", event="event", treatment="A",
                     baseline=("W1", "W2", *[f"X{k}" for k in range(P)]), grid=tuple(range(1, T + 1)))
LR = LogisticRegression(max_iter=1000)
estimand = RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=(5, 10, 15, 20))
phases = []


def wrap(name, owner, attr):
    real = getattr(owner, attr)

    @functools.wraps(real)
    def wrapped(*a, **k):
        live, before = tracemalloc.get_traced_memory()
        tracemalloc.reset_peak()
        try:
            return real(*a, **k)
        finally:
            end, peak = tracemalloc.get_traced_memory()
            phases.append((name, live / 1e6, (peak - live) / 1e6, end / 1e6, before / 1e6))
            tracemalloc.reset_peak()  # keep later peaks separate; the overall max is taken below
    setattr(owner, attr, wrapped)


wrap("mechanism", LTMLE, "_fit_mechanism")
wrap("fit_hazards", D, "fit_hazards")
wrap("run_drift", D, "run_drift")
wrap("  paper_view", D, "paper_view")
wrap("  target_drift", D, "target_drift")
design_mb = n * (P + 3) * 8 / 1e6
print(f"design n x {P + 3} float64: {design_mb:.1f} MB")
for label, kw in (("SurvivalDRTMLE", dict(outcome_learner=LR, method=DRTMLEMethod())),):
    phases.clear()
    study = CausalStudy(frame, design=design)
    gc.collect()
    tracemalloc.start()
    t = time.time()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        study.estimate(estimand, treatment_learner=LR, censoring_learner=LR, random_state=0, **kw)
    _, last = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    overall = max([last] + [1e6 * (p[1] + p[2]) for p in phases] + [1e6 * p[4] for p in phases])
    print(f"\n{label}: {time.time() - t:.0f} s, traced peak {overall / 1e6:.0f} MB "
          f"({overall / 1e6 / design_mb:.1f} designs)")
    for name, live, above, end, before in phases:
        print(f"  {name}: live at start {live:.0f} MB, peak above start {above:.0f} MB, "
              f"live at end {end:.0f} MB, peak before it {before:.0f} MB")

"""X140: time each kind of work of SurvivalCTMLE's search in isolation, after the exact trials.

The method of X169-F1 (plans 472e6b0, rows/X169/fixes/F1/probes/p05_calibrate.py) on the same law:
one fit runs its initial hazards, then run_selection is replaced by a timer on the fit's own
_HazardSelector, which raises to stop the fit.  For accepted term sets of growing size it times,
REPS times each:
  newton_g1 / newton_g2: a fresh Newton fit of the set, with its prediction;
  build: the candidate pair from the cached fits (_Mechanisms.candidate);
  solve: one targeting solve and its score of a whole position, and the start of a pass
    (_HazardSelector.target + score, _Trials.begin), at horizons T/4 and T;
  trial: one trial of a treatment move beside the accepted sets (_Trials.score);
  retain: the censoring predictions of one trial of a censoring move (_Mechanisms.retention_at).
One JSON line per timing, with the sizes the price reads.

  PYTHONPATH=external-review/library-audit-2026-12-06:<cleverly>/src \
    python rows/X140/price/calibrate.py N P INTERVALS REPS OUT.jsonl     (one BLAS thread)
"""
import json
import sys
import time
import warnings

import numpy as np
from harness.data import make
from sklearn.linear_model import LogisticRegression

import cleverly
from cleverly.longitudinal import collaborative as C
from cleverly.methods import CollaborativeTMLEMethod

n, p, intervals, reps = map(int, sys.argv[1:5])
out = sys.argv[5]
frame, truth = make("discrete_survival", n=n, p=p, intervals=intervals, categorical="codes", n_truth=1000)
grid = tuple(range(1, int(frame["T"].max()) + 1))
design = cleverly.TimeToEvent(time="T", event="E", treatment="A",
                              baseline=tuple(truth.design["baseline"]), grid=grid)
estimand = cleverly.RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=(grid[-1],))


class Done(Exception):
    pass


def timer(selector, horizons):
    data, mech = selector.data, selector.mechanisms
    plan = selector.plans[0]
    weights = data.weights.astype(float)
    level = selector.arm(plan)
    g1_pool = [name for _, name in selector.pools[0]]
    g2_pool = [name for _, name in selector.pools[1]]
    w, v = len(g1_pool), len(g2_pool)
    T, L = data.n_times, mech.n_levels
    base = {"n": data.n, "w": w, "T": T, "L": L, "cells": data.n * T * L}
    lines = []

    def clock(kind, run, **sizes):
        begin = time.perf_counter()
        value = run()
        lines.append({"kind": kind, **sizes, "s": time.perf_counter() - begin})
        return value

    fitted, _, _ = mech.node_status(0, mech.positive)
    stack = sum(int(np.count_nonzero(mech.eligible[:, k] & mech.positive)) for k in fitted)
    for f in (0.0, 0.25, 0.5, 0.75, 1.0):
        # One move is left in each pool for the trials.
        s1, s2 = min(round(f * w), w - 1), min(round(f * v), v - 1)
        g1, g2 = tuple(g1_pool[:s1]), tuple(g2_pool[:s2])
        next1, next2 = tuple(g1_pool[: s1 + 1]), tuple(g2_pool[: s2 + 1])
        for _ in range(reps):
            mech._g1.pop(("full", next1), None)
            clock("newton_g1", lambda: mech.treatment("full", None, next1),
                  rows=int(np.count_nonzero(mech.positive)), k=len(next1) + 1)
            mech._g2.pop(("full", next2), None)
            clock("newton_g2", lambda: mech._retention_fits("full", None, next2),
                  rows=stack, k=len(fitted) + len(next2), nodes=len(fitted))
        mech.candidate("full", None, g1, g2)  # the fits of the accepted sets, outside the clock
        for _ in range(reps):
            cand = clock("build", lambda: mech.candidate("full", None, g1, g2), k2=len(g2))
        for h in sorted({max(1, T // 4), T}):
            engine = C._Trials(selector, plan, h, "full", None, weights)

            def solve():
                state, _, _ = selector.target(plan, cand, selector.start, h, weights)
                selector.score(plan, cand, state, h, weights)
                engine.begin(selector.start, (g1, g2))

            for _ in range(reps):
                clock("solve", solve, h=h, k2=len(g2))
            engine.score((g1, g2))  # the accepted censoring predictions are shared from here on
            for _ in range(reps):
                if clock("trial", lambda: engine.score((next1, g2)), h=h, k1=len(next1)) is None:
                    lines[-1]["kind"] = "fallback"
                clock("retain", lambda: mech.retention_at("full", None, next2, level, h),
                      h=h, k2=len(next2), nodes=len(fitted))
    with open(out, "a") as fh:
        for line in lines:
            fh.write(json.dumps({**base, **line}) + "\n")
    raise Done


C.run_selection = timer
begin = time.perf_counter()
try:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        cleverly.CausalStudy(frame, design=design).estimate(
            estimand, outcome_learner=LogisticRegression(max_iter=1000), method=CollaborativeTMLEMethod(),
            random_state=0, cross_fit=False, hazard_pooling="pooled")
except Done:
    pass
print(json.dumps({"n": n, "p": p, "T": intervals, "wall_s": round(time.perf_counter() - begin, 1)}), flush=True)

"""X169-F1 p05: time each kind of collaborative-selection work in isolation.

One SurvivalCTMLE fit (study API, harness discrete_survival law, LogisticRegression outcome
learner, pooled hazards, no outer cross-fit) runs its initial hazards; then run_selection is
replaced by a timer on the fit's own _HazardSelector, which raises to stop the fit.  For term
sets of growing size (g1 the first s1 covariates, g2 the treatment and the first s2 - 1
covariates) it times, REPS times each:
  newton_g1 / newton_g2: a fresh Newton fit of the set (the cache entry is dropped first);
  build: the candidate pair from the cached fits (_Mechanisms.candidate);
  solve: one targeting solve and its score (_HazardSelector.target + score) at horizons T/4, T.
One JSON line per timing, with the sizes the price reads.

Run from external-review/library-audit-2026-12-06 with PYTHONPATH=. and one BLAS thread:
  python ../../rows/X169/fixes/F1/probes/p05_calibrate.py N P INTERVALS REPS OUT.jsonl
"""
import json, sys, time, warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
import cleverly
from cleverly.methods import CollaborativeTMLEMethod
from cleverly.longitudinal import collaborative as C
from harness.data import make

n, p, intervals, reps, out = (int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]),
                              int(sys.argv[4]), sys.argv[5])
frame, truth = make("discrete_survival", n=n, p=p, intervals=intervals, categorical="codes",
                    n_truth=1000)
grid = tuple(range(1, int(frame["T"].max()) + 1))
design = cleverly.TimeToEvent(time="T", event="E", treatment="A",
                              baseline=tuple(truth.design["baseline"]), grid=grid)
est = cleverly.RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=(grid[-1],))
kw = dict(outcome_learner=LogisticRegression(max_iter=1000), method=CollaborativeTMLEMethod(),
          random_state=0, cross_fit=False, hazard_pooling="pooled")


class Done(Exception):
    pass


def timer(selector, horizons):
    data, mech = selector.data, selector.mechanisms
    plan = selector.plans[0]
    weights = data.weights.astype(float)
    g1_pool = [name for _, name in selector.pools[0]]
    g2_pool = [name for _, name in selector.pools[1]]
    w, v = len(g1_pool), len(g2_pool)
    T, L = data.n_times, mech.n_levels
    base = {"n": data.n, "w": w, "T": T, "L": L, "cells": data.n * T * L}
    lines = []
    fractions = (0.0, 0.25, 0.5, 0.75, 1.0)
    for f in fractions:
        g1 = tuple(g1_pool[: int(round(f * w))])
        g2 = tuple(g2_pool[: int(round(f * v))])
        for _ in range(reps):
            if g1:
                mech._g1.pop(("full", g1), None)
                t0 = time.perf_counter(); mech.treatment("full", None, g1)
                rows = int(np.count_nonzero(mech.positive))
                lines.append({"kind": "newton_g1", "rows": rows, "k": len(g1) + 1,
                              "s": time.perf_counter() - t0})
            mech._g2.pop(("full", g2), None)
            t0 = time.perf_counter(); mech.retention("full", None, g2); dt = time.perf_counter() - t0
            fitted, _, _ = mech.node_status(0, mech.positive)
            stack = sum(int(np.count_nonzero(mech.eligible[:, k] & mech.positive)) for k in fitted)
            if fitted:
                lines.append({"kind": "newton_g2", "rows": stack,
                              "k": 1 + len(g2) + len(fitted) - 1, "nodes": len(fitted), "s": dt})
        for _ in range(reps):
            t0 = time.perf_counter(); cand = mech.candidate("full", None, g1, g2)
            lines.append({"kind": "build", "k1": len(g1), "k2": len(g2),
                          "s": time.perf_counter() - t0})
        for h in sorted({max(1, T // 4), T}):
            for _ in range(reps):
                t0 = time.perf_counter()
                state, _, _ = selector.target(plan, cand, selector.start, h, weights)
                selector.score(plan, cand, state, h, weights)
                lines.append({"kind": "solve", "h": h, "k1": len(g1), "k2": len(g2),
                              "s": time.perf_counter() - t0})
    with open(out, "a") as fh:
        for line in lines:
            fh.write(json.dumps({**base, **line}) + "\n")
    raise Done


C.run_selection = timer
study = cleverly.CausalStudy(frame, design=design)
t0 = time.perf_counter()
try:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        study.estimate(est, **kw)
except Done:
    pass
print(json.dumps({"n": n, "p": p, "T": intervals, "wall_s": round(time.perf_counter() - t0, 1)}))

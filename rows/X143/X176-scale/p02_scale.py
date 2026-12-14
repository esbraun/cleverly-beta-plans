"""X176 probe p02: wall time and peak memory of each X176 analysis on a fitted point TMLE.

Usage: python p02_scale.py N P OUTCOME LEARNER [analyses...]
  OUTCOME binary|continuous; LEARNER L0|L1; analyses from: evalue marginal marginal_g2
  missingness tipping (missingness and tipping make the law's outcome missing for ~20%).
Run from the audit folder so `harness` imports. Prints one JSON line per stage.
"""
import json, os, sys, threading, time

import numpy as np
import psutil

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../external-review/library-audit-2026-12-06"))
from harness import data as hdata, learners as hl  # noqa: E402

n, p, outcome, learner = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
analyses = sys.argv[5:] or ["evalue", "marginal"]
missing = any(a in ("missingness", "tipping") for a in analyses)

proc = psutil.Process()
peak = [0]
stop = False


def poll():
    while not stop:
        rss = proc.memory_info().rss + sum(c.memory_info().rss for c in proc.children(recursive=True))
        peak[0] = max(peak[0], rss)
        time.sleep(0.1)


threading.Thread(target=poll, daemon=True).start()


def stage(name, fn):
    peak[0] = proc.memory_info().rss
    base = peak[0]
    t = time.perf_counter()
    try:
        out = fn()
        status = "ok"
    except Exception as exc:  # report, do not stop
        out, status = None, f"{type(exc).__name__}: {str(exc)[:300]}"
    print(json.dumps({"stage": name, "n": n, "p": p, "outcome": outcome, "learner": learner,
                      "wall": round(time.perf_counter() - t, 2), "status": status,
                      "peak_gb": round(peak[0] / 1e9, 3), "above_gb": round((peak[0] - base) / 1e9, 3)}),
          flush=True)
    return out


import cleverly  # noqa: E402
from cleverly.methods import CrossFitting, ModelSpec, TMLEMethod, Targeting  # noqa: E402

frame, truth = stage("data", lambda: hdata.make("point", n=n, p=p, outcome=outcome,
                                                  missing_outcome=missing, n_truth=20_000))
binary = outcome == "binary"
make = (lambda t: hl.l0(t)) if learner == "L0" else (lambda t: hl.l1(t))
models = ModelSpec(outcome_learner=make("classification" if binary else "regression"),
                   treatment_learner=make("classification"))
y = frame["Y"]
targeting = Targeting() if binary else Targeting(q_bounds=(float(y.min()), float(y.max())))
method = TMLEMethod(models=models, cross_fitting=CrossFitting(), targeting=targeting)
study = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**truth.design))
result = stage("fit", lambda: study.identify(cleverly.ATE()).estimate(method))
s = result.sensitivity
for a in analyses:
    if a == "evalue":
        stage(a, lambda: s.evalue())
    elif a == "marginal":
        r = stage(a, lambda: s.marginal_bounds())
        if r is not None:
            print(r.summary(), flush=True)
    elif a == "marginal_g2":
        stage(a, lambda: s.marginal_bounds(gamma=2.0))
    elif a == "missingness":
        stage(a, lambda: s.missingness(estimands=["ate"]))
    elif a == "tipping":
        stage(a, lambda: s.tipping_gamma(estimand="ate"))
stop = True

"""X169-F1 p05b: time each kind of selection work in isolation, for the selection price.

Instruments one SurvivalCTMLE fit (study API, discrete_survival law, LogisticRegression outcome
learner, pooled hazards, no outer cross-fit) by wrapping, in cleverly.longitudinal.collaborative:
  - _Mechanisms.candidate (the build; the cached mechanism fits inside it are subtracted),
  - _Mechanisms._fit_treatment / _fit_retention (one record per Newton fit, with its rows and
    columns),
  - solve_per_horizon and selection_loss/source_penalty as called by _HazardSelector (the solve).
Writes one JSON line per call kind with sizes, so the price can be checked against a whole fit (p05_fit.py).

Run from external-review/library-audit-2026-12-06 so `harness` imports:
  python ../../rows/X169/fixes/F1/probes/p05b_whole_fit.py N P HORIZONS SEL_FOLDS OUT.jsonl
HORIZONS: comma list (e.g. 10) or all.  Pin one BLAS thread (OMP/OPENBLAS/MKL_NUM_THREADS=1).
"""
import json, sys, time, warnings
import numpy as np
from sklearn.linear_model import LogisticRegression
import cleverly
from cleverly.methods import CollaborativeTMLEMethod
from cleverly.longitudinal import collaborative as C
from harness.data import make

n, p, hz, sel_folds, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), sys.argv[5]
frame, truth = make("discrete_survival", n=n, p=p, categorical="codes", n_truth=1000)
grid = tuple(range(1, int(frame["T"].max()) + 1))
design = cleverly.TimeToEvent(time="T", event="E", treatment="A",
                              baseline=tuple(truth.design["baseline"]), grid=grid)
horizons = grid if hz == "all" else tuple(int(h) for h in hz.split(","))
est = cleverly.RegimeContrast({"arm1": 1, "arm0": 0}, reference="arm0", horizons=horizons)
kw = dict(outcome_learner=LogisticRegression(max_iter=1000),
          method=CollaborativeTMLEMethod(selection_folds=sel_folds), random_state=0,
          cross_fit=False, hazard_pooling="pooled")

rec = {"build": [], "g1": [], "g2": [], "solve": []}
newton_in_build = [0.0]

M = C._Mechanisms
orig_cand, orig_t, orig_r = M.candidate, M._fit_treatment, M._fit_retention

def fit_treatment(self, branch, train, terms):
    t0 = time.perf_counter(); r = orig_t(self, branch, train, terms); dt = time.perf_counter() - t0
    rows = sum(int(np.count_nonzero(f)) for _, f, _ in self._splits(branch, train))
    rec["g1"].append({"rows": rows, "k": len(terms), "s": dt})
    newton_in_build[0] += dt
    return r

def fit_retention(self, branch, train, terms):
    t0 = time.perf_counter(); r = orig_r(self, branch, train, terms); dt = time.perf_counter() - t0
    stack = 0; nodes = 0
    for fold, fit_rows, _ in self._splits(branch, train):
        fitted, _, _ = self.node_status(fold, fit_rows)
        nodes = max(nodes, len(fitted))
        stack += sum(int(np.count_nonzero(self.eligible[:, k] & fit_rows)) for k in fitted)
    rec["g2"].append({"rows": stack, "k": len(terms) + max(nodes - 1, 0), "terms": len(terms), "s": dt})
    newton_in_build[0] += dt
    return r

def candidate(self, branch, train, g1_terms, g2_terms):
    before = newton_in_build[0]
    t0 = time.perf_counter(); r = orig_cand(self, branch, train, g1_terms, g2_terms)
    dt = time.perf_counter() - t0 - (newton_in_build[0] - before)
    rec["build"].append({"cells": self.data.n * self.data.n_times * self.n_levels,
                         "k1": len(g1_terms), "k2": len(g2_terms), "s": dt})
    return r

M.candidate, M._fit_treatment, M._fit_retention = candidate, fit_treatment, fit_retention

S = C._HazardSelector
orig_target, orig_score = S.target, S.score
def target(self, plan, candidate, start, horizon, weights):
    t0 = time.perf_counter(); r = orig_target(self, plan, candidate, start, horizon, weights)
    self._t = time.perf_counter() - t0
    return r
def score(self, plan, candidate, state, horizon, weights):
    t0 = time.perf_counter(); r = orig_score(self, plan, candidate, state, horizon, weights)
    dt = time.perf_counter() - t0
    rec["solve"].append({"n": self.data.n, "h": int(horizon), "s": self._t + dt,
                         "iters": int(getattr(r, "__len__", lambda: 0)() and 0)})
    return r
S.target, S.score = target, score

study = cleverly.CausalStudy(frame, design=design)
t0 = time.perf_counter()
plan = study.planned_fits(est, **kw)
plan_s = time.perf_counter() - t0
t0 = time.perf_counter()
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    res = study.estimate(est, **kw)
wall = time.perf_counter() - t0
sw = plan.searches[0] if getattr(plan, "searches", None) else None
summary = {"kind": "fit", "n": n, "p": p, "w": len(truth.design["baseline"]), "T": len(grid),
           "horizons": list(horizons), "sel_folds": sel_folds, "wall_s": wall, "plan_s": plan_s,
           "search": repr(sw),
           "totals": {k: [len(v), sum(x["s"] for x in v)] for k, v in rec.items()}}
with open(out, "a") as fh:
    fh.write(json.dumps(summary) + "\n")
    for k, v in rec.items():
        for x in v:
            fh.write(json.dumps({"kind": k, "n": n, "w": summary["w"], **x}) + "\n")
print(json.dumps(summary))

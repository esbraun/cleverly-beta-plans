"""Fit wall times for the X143 part 4 gate lines: one cold fit, then warm repeats, one process.

  fitbench.py <n> <p> <folds> <arms> <nc|inf|lbfgs> <repeats> [clusters|0] [pickle|-] [ate,att,atc]
Threads are whatever the environment sets (the gate: OMP/OPENBLAS/MKL/VECLIB/NUMEXPR = 1).
"""
import json, pickle, sys, time, warnings, statistics
warnings.simplefilter("ignore")
import cleverly
from harness import data
from harness.learners import l0
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_info
n, p, folds, arms, solver, reps = (int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]),
                                   int(sys.argv[4]), sys.argv[5], int(sys.argv[6]))
clusters = int(sys.argv[7]) if len(sys.argv) > 7 and sys.argv[7] != "0" else None
out = sys.argv[8] if len(sys.argv) > 8 and sys.argv[8] != "-" else None
frame, truth = data.make("point", n=n, p=p, outcome="binary",
                         treatment="binary" if arms == 2 else "multi", clusters=clusters)
import numpy as np
estimands = sys.argv[9].split(",") if len(sys.argv) > 9 else ["ate"]
lr = {"nc": LogisticRegression(C=1.0, solver="newton-cholesky", tol=1e-10, max_iter=200),
      "inf": LogisticRegression(C=np.inf, solver="newton-cholesky", tol=1e-10, max_iter=200),
      "lbfgs": LogisticRegression(C=1.0, max_iter=2000)}[solver]
names = {"ate": cleverly.ATE(), "att": cleverly.ATT(), "atc": cleverly.ATC()}
eff = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**truth.design)).identify(*[names[e] for e in estimands])
times = []
for rep in range(reps + 1):
    t0 = time.perf_counter()
    res = eff.estimate(outcome_learner=l0("classification"), treatment_learner=lr, random_state=0,
                       **({"cross_fit": False} if folds == 1 else {"n_folds": folds}))
    times.append(time.perf_counter() - t0)
    print(json.dumps({"rep": rep, "fit_s": round(times[-1], 2)}), flush=True)
    if rep == 0 and out:
        with open(out, "wb") as fh:
            pickle.dump(res, fh, protocol=pickle.HIGHEST_PROTOCOL)
blas = [(i["internal_api"], i["num_threads"]) for i in threadpool_info()]
print(json.dumps({"n": n, "p": p, "folds": folds, "arms": arms, "clusters": clusters,
                  "cold_s": round(times[0], 2), "warm_s": [round(t, 2) for t in times[1:]],
                  "warm_median_s": round(statistics.median(times[1:]), 2) if reps else None,
                  "blas": blas}), flush=True)

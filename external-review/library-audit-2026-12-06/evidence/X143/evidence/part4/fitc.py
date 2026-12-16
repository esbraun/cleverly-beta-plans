"""Agreement-cell fits through TMLE(estimands=...) so one fit carries ATE, ATT and ATC.

  fitc.py <n> <p> <folds> <arms> <nc|inf> <pickle> [clusters|0] [dup]
Harness ``point`` law, binary outcome; L0 outcome learner; the treatment learner as fitbench.py.
"""
import json, pickle, sys, time, warnings
warnings.simplefilter("ignore")
import numpy as np
from harness import data
from harness.learners import l0
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
n, p, folds, arms, solver, out = (int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]),
                                  int(sys.argv[4]), sys.argv[5], sys.argv[6])
clusters = int(sys.argv[7]) if len(sys.argv) > 7 and sys.argv[7] != "0" else None
dup = len(sys.argv) > 8 and sys.argv[8] == "dup"
frame, truth = data.make("point", n=n, p=p, outcome="binary",
                         treatment="binary" if arms == 2 else "multi", clusters=clusters)
cov = list(truth.design["adjustment"])
if dup:  # the sum of two covariates (the library drops an exact duplicate): rank-deficient by one
    frame["dup"] = frame["x001"] + frame["x002"]
    cov = cov + ["dup"]
C = 1.0 if solver == "nc" else np.inf
lr = LogisticRegression(C=C, solver="newton-cholesky", tol=1e-10, max_iter=200)
t0 = time.perf_counter()
res = TMLE(outcome_learner=l0("classification"), treatment_learner=lr,
           cross_fit=folds > 1, n_folds=max(folds, 2), estimands=("ate", "att", "atc"),
           random_state=0).fit(frame, outcome="Y", treatment="A",
                               covariates=cov,
                               **({"id": "cluster"} if clusters else {})).single()
with open(out, "wb") as fh:
    pickle.dump(res, fh, protocol=pickle.HIGHEST_PROTOCOL)
print(json.dumps({"fit_s": round(time.perf_counter() - t0, 1), "n": n, "p": p, "folds": folds,
                  "arms": arms, "solver": solver, "cols": len(res.data.covariate_names),
                  "keys": [str(k) for k in getattr(res, "estimates", {})][:12]}), flush=True)

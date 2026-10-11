"""Probe the SE blow-ups at n=1000 (verifier probe)."""
import warnings; warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.preprocessing import SplineTransformer
import _drdr_sim as s
from cleverly.estimators import DRTMLE

class RawLogistic(LogisticRegression):
    pass

def fit(d, red_o, red_t, guard=("Q","g")):
    o, t = s.learners("qwrong_gglm", len(d))
    r = DRTMLE(outcome_learner=o, treatment_learner=t, reduced_outcome_learner=red_o, reduced_treatment_learner=red_t,
               cross_fit=False, estimands=("ey","ate"), simultaneous=False, g_bounds=s.G_BOUNDS, guard=guard, random_state=0
               ).fit(d, outcome="Y", treatment="A", covariates=["W1","W2"]).single()
    red = r.repeats[0].fluctuations["mean"].reduction
    e = r.estimates["ate"]
    return e.psi, e.std_error, red.exit_reason, red.n_outer

for rep in (8, 29, 44, 47, 56, 0, 1):
    seed = 1_000_003 * 1 + 7919 * 1000 + rep
    d = s.draw(1000, seed)
    out = [rep]
    out.append(("poly3", fit(d, s.SplineReg(), s.SplineClf())))
    out.append(("study-style", fit(d, LinearRegression(), LogisticRegression(C=1e6, max_iter=2000))))
    pass
    print(out, flush=True)

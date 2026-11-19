"""Stage-0 profile of the assessment's point DR-TMLE fixture (X106 K3)."""
import argparse, cProfile, io, json, pstats, resource, time
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.learners import GLM
from cleverly.estimators import DRTMLE

p = argparse.ArgumentParser(); p.add_argument("--n", type=int); p.add_argument("--profile", action="store_true")
p.add_argument("--folds", type=int, default=3); p.add_argument("--trace", action="store_true")
a = p.parse_args(); n = a.n
rng = np.random.default_rng(20261114)
w = rng.normal(size=(n, 4)); t = rng.binomial(1, expit(.2*w[:, 0]-.2*w[:, 1]))
y = rng.binomial(1, expit(-.4+.5*t+.3*w[:, 0]-.2*w[:, 1]))
frame = pd.DataFrame(w, columns=["W1", "W2", "W3", "W4"]); frame["A"] = t; frame["Y"] = y
eng = DRTMLE(estimands=("ate",), outcome_learner=GLM(family="binomial"),
             treatment_learner=LogisticRegression(max_iter=1000), n_folds=a.folds, random_state=20261114,
             reduced_outcome_learner=LinearRegression(), reduced_treatment_learner=LogisticRegression(max_iter=1000),
             reduced_mechanism_residual_learner=LinearRegression())
if a.trace:
    import tracemalloc; tracemalloc.start()
prof = cProfile.Profile() if a.profile else None
s = time.perf_counter()
if prof: prof.enable()
res = eng.fit(frame, outcome="Y", treatment="A", covariates=["W1", "W2", "W3", "W4"])
if prof: prof.disable()
el = time.perf_counter()-s
out = {"n": n, "s": el, "peak_rss_mib": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024}
if a.trace:
    out["traced_peak_mib"] = tracemalloc.get_traced_memory()[1]/2**20
r = res.single() if hasattr(res, "single") else res
f = r.fluctuations["mean"] if hasattr(r, "fluctuations") else None
if f is not None and getattr(f, "reduction", None) is not None:
    out["rounds"] = f.reduction.rounds
out["psi"] = float(r.estimates["ate"].psi) if hasattr(r.estimates["ate"], "psi") else str(r.estimates["ate"])
print(json.dumps(out), flush=True)
if prof:
    o = io.StringIO(); st = pstats.Stats(prof, stream=o).strip_dirs().sort_stats("cumulative"); st.print_stats(60)
    st.sort_stats("tottime").print_stats(40); print(o.getvalue())

"""A persistent binary state: 10% of the rows have the state and keep it (risk .97), 2% are uncertain (.5), the rest rarely enter it (.004). Unweighted, null effect.

Two randomized visits, 8,000 rows, about 2,000 followers. Columns: the two strata indicators and d - 2 noise covariates. `size` prints the counts and the linearized loss
of event_units.py for one arm; the library fits use LTMLE with GLM and known randomization, as law.py. Usage: persistent.py R workers columns
"""
import os, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[k] = "1"
import time, warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
RISK = np.array([.004, .97, .5]); SHARE = [.88, .10, .02]
def covariates(rng, n, d):
    s = rng.choice(3, n, p=SHARE); return np.column_stack([s == 1, s == 2, rng.normal(size=(n, d - 2))]).astype(float), RISK[s]
def size(d, m=2000, reps=20):
    rng = np.random.default_rng(5); out = []
    for _ in range(reps):
        W, p = covariates(rng, 2 * m, d); A = rng.binomial(1, .5, 2 * m); v = p * (1 - p); X = np.column_stack([np.ones(2 * m), A, W]); a1 = A.mean()
        B = np.linalg.solve((X * v[:, None]).T @ X, X.T); H = A / a1 - (1 - A) / (1 - a1); s = H / (2 * m)
        a = s + v.mean() * B[1] - (s * v) @ X @ B; hat = X @ B * v[:, None]; res = v * (1 - 2 * np.diag(hat)) + hat**2 @ v
        out.append([(s**2 * res).sum(), (a**2 * v).sum(), p.sum(), v.sum()**2 / (v**2).sum()])
    g = np.mean(out, 0); E = g[2]; print(f"both arms, {2*m} rows, d={d}: d/m {d/2/m:.4f}  d/(4E) {d/4/E:.4f}  d/K {d/g[3]:.3f}  linearized SE/SD {np.sqrt(g[0]/g[1]):.3f}", flush=True)
def one(arg):
    from sklearn.dummy import DummyClassifier
    from cleverly.learners import GLM
    from cleverly.longitudinal import LTMLE
    d, i = arg; n = 8000; rng = np.random.default_rng([237, 3, d, i]); W, p = covariates(rng, n, d); A = rng.binomial(1, .5, (n, 2)); y = (rng.random(n) < p).astype(float)
    f = pd.DataFrame({**{f"W{j}": W[:, j] for j in range(d)}, "A1": A[:, 0], "A2": A[:, 1], "Y": y}); on = [(A == a).all(1) for a in (1, 0)]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            r = LTMLE({"always": (1, 1), "never": (0, 0)}, reference="never", outcome_learner=GLM(), pseudo_learner=GLM(), treatment_learner=DummyClassifier(strategy="prior"), n_folds=1, simultaneous=False, random_state=i).fit(
                f, outcome="Y", treatment=["A1", "A2"], baseline=[f"W{j}" for j in range(d)], time_varying=[[], []])
            e = next(v for k, v in r.estimates.items() if k.startswith("ate")); return [e.psi, e.std_error, e.ci[0] <= 0 <= e.ci[1], min(o.sum() for o in on), min(min(y[o].sum(), (1 - y[o]).sum()) for o in on)]
        except Exception as x: return f"{type(x).__name__}: {x}"[:200]
if __name__ == "__main__":
    if sys.argv[3].startswith("2"): size(17); size(34)
    R, k = int(sys.argv[1]), int(sys.argv[2])
    with ProcessPoolExecutor(k) as ex:
        for d in map(int, sys.argv[3].split(",")):
            t = time.time(); got = list(ex.map(one, [(d, i) for i in range(R)], chunksize=10)); bad = [g for g in got if isinstance(g, str)]; a = np.array([g for g in got if not isinstance(g, str)], float)
            sd = a[:, 0].std(ddof=1); print(f"library, {d} columns: rows on the plan {a[:,3].mean():.0f}, events {a[:,4].mean():.0f}; d/m {np.mean(d/a[:,3]):.4f}, d/(4E) {np.mean(d/4/a[:,4]):.4f}, largest {np.max(d/4/a[:,4]):.4f}; contrast SE/SD {np.sqrt(np.mean(a[:,1]**2))/sd:.3f}, coverage {a[:,2].mean():.3f}; R={len(a)} failed={len(bad)} {bad[:1]} {time.time()-t:.0f}s", flush=True)

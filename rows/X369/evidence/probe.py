"""The cluster jackknife on a fitted policy: calls of the fitting step, and the two standard errors.

Two visits, 60 clusters of 10. The step reads the mean of Y at A2 = 1 minus at A2 = 0 on its training rows and
returns "everybody to 1" above the cut, else "everybody to 0". The cut is far from the difference
(no refit changes the policy) or at it (some refits do). Under a minute.
"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.interventions import FittedPolicy, ModifiedPolicy
from cleverly.longitudinal import LTMLE, DynamicRegimen
import cleverly; print(cleverly.__file__.split("/src/")[0].split("/")[-1])
rng = np.random.default_rng(0); J, m = 60, 10; n = J * m
d = pd.DataFrame(dict(id=np.repeat(np.arange(J), m), W=rng.normal(size=n), A1=rng.integers(0, 2, n), A2=rng.integers(0, 2, n)))
d["Y"] = .5 * d.A2 + .5 * d.W + np.repeat(rng.normal(size=J) * .3, m) + rng.normal(size=n)
to = {a: ModifiedPolicy(f"to {a}", apply=lambda x, h, a=a: np.full(len(x), float(a)), policy_kind="known") for a in (0, 1)}
keep = ModifiedPolicy("keep", apply=lambda a, h: np.asarray(a), policy_kind="known")
effect = lambda f: f.Y[f.A2 == 1].mean() - f.Y[f.A2 == 0].mean()
seen = []
def fit(cut, variance):
    calls = []
    def step(frame):
        e = effect(frame); seen.append(e); calls.append(int(e > cut)); return to[calls[-1]]
    r = LTMLE([DynamicRegimen("q", (keep, FittedPolicy("rule", fit=step, target="fold_average")))], outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(), n_folds=4, q_bounds=(-6., 7.), random_state=0, simultaneous=False, cluster_variance=variance).fit(d, outcome="Y", treatment=["A1", "A2"], baseline=["W"], id="id")
    e = next(iter(r.estimates.values()))
    c = np.array(calls); refits = c[4:].reshape(-1, 4) if c.size > 4 else c[:0].reshape(0, 4)
    print(f"cut {cut:.4f} | {variance} | estimate {e.psi:.4f} se {e.std_error:.4f} {e.inference} | step called {c.size} times | fold policies {c[:4]} | refits with another policy in some fold: {(refits != c[:4]).any(axis=1).sum()} of {len(refits)}", flush=True)
fit(-9., "influence_curve"); mid = float(np.sort(seen[:4])[1])
fit(-9., "jackknife"); fit(mid - 1e-3, "influence_curve"); fit(mid - 1e-3, "jackknife")
try:
    LTMLE([DynamicRegimen("q", (keep, FittedPolicy("rule", fit=lambda f: to[1], target="fold_average")))], n_folds=4, q_bounds=(-6., 7.), n_bootstrap=20).fit(d, outcome="Y", treatment=["A1", "A2"], baseline=["W"], id="id")
except Exception as e: print("bootstrap |", type(e).__name__, e)

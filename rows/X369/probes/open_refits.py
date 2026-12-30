"""Does a refit that did not converge make the held interval of a fitted policy wrong? See open-refits-declared.md.

    PYTHONPATH=<copy with held.patch> python open_refits.py <design> <first seed> <last seed>

One line per sample, setting and plan: seed, setting, plan, full fit converged, flagged refits, refits, error, SE (nan if withheld), df."""
import os; os.environ["OMP_NUM_THREADS"] = os.environ["OPENBLAS_NUM_THREADS"] = "1"
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.interventions import FittedPolicy, ModifiedPolicy
from cleverly.longitudinal import LTMLE, DynamicRegimen
# clusters, rows a cluster, folds, risk of arm 0, risk of arm 1, the limited setting
D = {"cap": (20, 8, 2, .45, .45, dict(step_bound=.1, max_iter=5)), "cap-apart": (20, 8, 2, .55, .35, dict(step_bound=.1, max_iter=5)),
     "bound": (12, 12, 2, .32, .08, dict(node_bounds={1: (.03, 1.)})), "bound-tie": (12, 12, 2, .08, .08, dict(node_bounds={1: (.03, 1.)})),
     "bound-rare": (12, 12, 2, .32, .05, dict(node_bounds={1: (.03, 1.)})), "rare": (12, 12, 2, .08, .08, {})}
# a node bound makes the outcome fractional, which the logistic learner refuses
outcome = LinearRegression if sys.argv[1].startswith("bound") else LogisticRegression
J, m, V, p0, p1, limited = D[sys.argv[1]]; risk = (p0, p1); picked, flags = [], []
true = LTMLE.refit
def refit(self, *a, **k):
    r = true(self, *a, **k); flags.append(not r.converged); return r
LTMLE.refit = refit
to = [ModifiedPolicy(f"to{k}", apply=lambda a, h, k=k: np.full(len(a), float(k)), policy_kind="known") for k in (0, 1)]
def step(f):  # the arm with the lower training risk
    k = int(f.Y[f.A == 1].mean() < f.Y[f.A == 0].mean()); picked.append(k); return to[k]
for seed in range(int(sys.argv[2]), int(sys.argv[3])):
    rng = np.random.default_rng(seed); n = J * m; A = rng.integers(2, size=n)
    d = pd.DataFrame(dict(id=np.repeat(np.arange(J), m), W=rng.normal(size=n), A=A, Y=rng.binomial(1, np.where(A, p1, p0))))
    for name, setting in (("default", {}), ("limited", limited)) if limited else (("default", {}),):
        for plan, node in (("fitted", FittedPolicy("low", fit=step, target="fold_average")), ("one", 1)):
            picked.clear(); flags.clear()
            try:
                r = LTMLE([DynamicRegimen("q", (node,))], outcome_learner=outcome(), treatment_learner=LogisticRegression(), n_folds=V,
                          random_state=0, simultaneous=False, cluster_variance="jackknife", **setting).fit(d, outcome="Y", baseline=["W"], treatment=["A"], id="id")
            except Exception as error: print(seed, name, plan, "error", type(error).__name__, str(error)[:150].replace("\n", " "), flush=True); continue
            e = next(iter(r.estimates.values())); target = np.mean([risk[k] for k in picked[:V]]) if plan == "fitted" else p1
            print(seed, name, plan, int(r.converged), sum(flags), len(flags), e.psi - target, e.std_error if e.supplies_inference else "nan", e.reference_df or 0, flush=True)

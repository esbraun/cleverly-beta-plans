"""After the declared run: which flagged refits does X393's rule count, a declared bound that excludes the data of a node?

The samples of open_refits.py whose fitted plan was silent, read from its output. Not declared.

    PYTHONPATH=<copy with held.patch> python open_refits_bound.py <design> <folder of open_refits.py output> <part> <parts>

One line per sample: seed, flagged refits, refits with an excluded fold, error, SE, df, covered."""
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
def excluded(r):  # by fold: the joined solve names a failure only if its first fold has one, so an unconverged fold with no step counts too
    return any(u is not None and (u.failure == "bound_excludes_data" or any(not p.converged and p.n_iter == 0 for p in u.folds))
               for f in r.fits.values() for s in f.steps for u in (s.fluctuation,))
def refit(self, *a, **k):
    r = true(self, *a, **k); flags.append((not r.converged, excluded(r))); return r
LTMLE.refit = refit
to = [ModifiedPolicy(f"to{k}", apply=lambda a, h, k=k: np.full(len(a), float(k)), policy_kind="known") for k in (0, 1)]
def step(f):  # the arm with the lower training risk
    k = int(f.Y[f.A == 1].mean() < f.Y[f.A == 0].mean()); picked.append(k); return to[k]
import glob
from scipy.stats import t
silent = sorted(int(x[0]) for p in glob.glob(f"{sys.argv[2]}/{sys.argv[1]}-4*.txt") for x in map(str.split, open(p))
                if x[1:3] == ["limited", "fitted"] and x[3] == "1" and int(x[4]) > 0)
for seed in silent[int(sys.argv[3])::int(sys.argv[4])]:
    rng = np.random.default_rng(seed); n = J * m; A = rng.integers(2, size=n); picked.clear(); flags.clear()
    d = pd.DataFrame(dict(id=np.repeat(np.arange(J), m), W=rng.normal(size=n), A=A, Y=rng.binomial(1, np.where(A, p1, p0))))
    r = LTMLE([DynamicRegimen("q", (FittedPolicy("low", fit=step, target="fold_average"),))], outcome_learner=outcome(), treatment_learner=LogisticRegression(),
              n_folds=V, random_state=0, simultaneous=False, cluster_variance="jackknife", **limited).fit(d, outcome="Y", baseline=["W"], treatment=["A"], id="id")
    e = next(iter(r.estimates.values())); err = e.psi - np.mean([risk[k] for k in picked[:V]])
    print(seed, sum(f for f, _ in flags), sum(x for _, x in flags), err, e.std_error, e.reference_df, int(abs(err) < t.ppf(.975, e.reference_df) * e.std_error), flush=True)

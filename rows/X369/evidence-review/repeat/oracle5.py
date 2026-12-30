"""T1 as the build will write it, on a copy with held.patch: the jackknife's refit values against refits made by hand on a
path with no holding, then four mutations of the holding code, each of which must break the equality."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.inference.cluster_jackknife import leave_one_cluster_out, refit_folds
from cleverly.interventions import FittedPolicy, ModifiedPolicy
from cleverly.longitudinal import LTMLE, DynamicRegimen
from cleverly.longitudinal import regimen as R
rng = np.random.default_rng(3); J, m, V = 20, 12, 4; n = J * m; g = np.repeat(np.arange(J), m)
W = rng.normal(size=n); A1, A2 = rng.integers(0, 2, n), rng.integers(0, 3, n)
Y = .4 * (A2 == 1) + .8 * (A2 == 2) + .3 * A1 + .5 * W + rng.normal(size=J)[g] * .3 + rng.normal(size=n)
d = pd.DataFrame(dict(id=g, W=W, A1=A1, A2=A2, Y=Y))
to = [ModifiedPolicy(f"to{k}", apply=lambda a, h, k=k: np.full(len(a), float(k)), policy_kind="known") for k in range(3)]
# regimen -> visit -> the arm of each fold: no two alike, none a palindrome
PLAN = {"p": ((1, 0, 0, 0), (2, 0, 1, 1)), "q": ((0, 0, 1, 0), (1, 1, 0, 2))}
def node(arms, again):
    calls = [0]
    def step(frame):
        k = calls[0]; calls[0] += 1
        if k >= V and not again: raise AssertionError("the step ran in a refit")
        return to[arms[k % V]]
    return FittedPolicy("rule", fit=step, target="fold_average")
def make(variance, again):
    return LTMLE([DynamicRegimen(k, tuple(node(a, again) for a in v)) for k, v in PLAN.items()], outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(),
                 treatment_learner=LogisticRegression(), n_folds=V, q_bounds=(-9., 9.), random_state=0, simultaneous=False, cluster_variance=variance)
def fitted(variance, again): return make(variance, again).fit(d, outcome="Y", treatment=["A1", "A2"], baseline=["W"], id="id")
hand = fitted("influence_curve", True); folds, data = hand.repeats[0].folds, hand.data; rows = []
for code in range(J):
    keep = leave_one_cluster_out(data.cluster, code)
    one = make("influence_curve", True).refit(data.subset(keep), random_state=0, frozen_folds=(refit_folds(folds, keep),))
    rows.append({k: e.psi for k, e in one.estimates.items()})
def compare(tag):
    r = fitted("jackknife", False); c = next(iter(r.estimates.values())).jackknife.covariance
    want = np.array([[row[k] for k in c.names] for row in rows])
    print(f"{tag:22} equal in every bit: {np.array_equal(c.leave_one_out, want)}, largest gap {np.nanmax(abs(c.leave_one_out - want)):.4f}, failed refits {len(c.failures)}", "SE", np.round(np.sqrt(np.diag(c.matrix)), 4), flush=True)
compare("held.patch")
true = R._resolve_tuned_plan
def mutate(change):
    def run(regimen, data, folds, held=None): return true(regimen, data, folds, None if held is None else change(regimen, held))
    return run
seen = {}
def other(regimen, held):
    seen[regimen.label] = held; return seen.get("p" if regimen.label == "q" else "q", held)
for tag, change in {"first fold everywhere": lambda r, h: (h[0],) * V, "folds reversed": lambda r, h: h[::-1],
                    "visits swapped": lambda r, h: tuple(x[::-1] for x in h), "other regimen's": other}.items():
    R._resolve_tuned_plan = mutate(change); compare(tag)
R._resolve_tuned_plan=mutate(lambda r,h:(h[1],h[0],*h[2:]))
compare("swap folds 0,1")
R._resolve_tuned_plan=true
import cleverly.longitudinal.estimator as E
print(E.refit_folds if hasattr(E,"refit_folds") else "local")

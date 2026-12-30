"""Library fits at a cut: the default interval, main's jackknife and the held one, against each sample's own target.

    PYTHONPATH=<src> python library_ties.py <law> <clusters> <draws> <seed>

One line a fit: error, reference degrees of freedom, default SE, jackknife SE, failed refits. Run it on cleverly-tmle
3e2fe8ff for main and on a copy with held.patch for held: a seed gives the same samples on both.
Laws, one visit, 8 rows a cluster, W and Y with cluster parts, treatment depends on W:
  same     effect 0,      the step treats all when the training mean of W is above 0, nobody else
  apart    effect .5,     the same step
  modified effect .5+.5W, the same step
  tie      effect 0,      the step takes the arm with the larger adjusted training mean of Y
"""
import os; os.environ["OMP_NUM_THREADS"] = os.environ["OPENBLAS_NUM_THREADS"] = "1"
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.interventions import FittedPolicy, ModifiedPolicy
from cleverly.longitudinal import LTMLE, DynamicRegimen
law, J, draws, seed = sys.argv[1], *map(int, sys.argv[2:5]); m, V = 8, 5
gap, slope = {"same": (0, 0), "apart": (.5, 0), "modified": (.5, .5), "tie": (0, 0)}[law]
to = [ModifiedPolicy(f"to{k}", apply=lambda a, h, k=k: np.full(len(a), float(k)), policy_kind="known") for k in (0, 1)]
picked = []
def step(f):
    if law == "tie":
        x = np.column_stack([np.ones(len(f)), f.A, f.W]).astype(float)
        k = int(np.linalg.lstsq(x, f.Y.to_numpy(float), rcond=None)[0][1] > 0)
    else: k = int(f.W.mean() > 0)
    picked.append(k); return to[k]
rng = np.random.default_rng([seed, J])
for _ in range(draws):
    g = np.repeat(np.arange(J), m); n = J * m
    W = rng.normal(0, .5, J)[g] + rng.normal(0, .87, n); A = rng.binomial(1, 1 / (1 + np.exp(-.5 * W)))
    Y = (gap + slope * W) * A + .5 * W + rng.normal(0, .4, J)[g] + rng.normal(size=n)
    picked.clear()
    r = LTMLE([DynamicRegimen("q", (FittedPolicy("rule", fit=step, target="fold_average"),))], outcome_learner=LinearRegression(),
              treatment_learner=LogisticRegression(C=1e6), n_folds=V, q_bounds=(-15., 15.), random_state=0, simultaneous=False,
              cluster_variance="jackknife").fit(pd.DataFrame(dict(id=g, W=W, A=A, Y=Y)), outcome="Y", baseline=["W"], treatment=["A"], id="id")
    e = next(iter(r.estimates.values())); j = e.jackknife
    print(e.psi - gap * np.mean(picked[:V]), e.reference_df or 0, j.influence_variance ** .5, j.jackknife_variance ** .5, len(j.failed_refits), flush=True)

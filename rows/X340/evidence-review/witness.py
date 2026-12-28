"""The three examples of the repeat, rebuilt: B4 (one quiet follower), M1 (variance bound), M6 (pooled retention)."""
import os, sys, warnings; warnings.simplefilter("ignore"); os.environ["CLEVERLY_NUM_THREADS"] = "1"
import numpy as np, pandas as pd
from cleverly.interventions import Stochastic
from cleverly.longitudinal import LTMLE
from cleverly.inference.influence import influence_variance
from tests.discrete_law_hazard_time_varying import CellMeans, CellProbabilities
from witness_learners import Pooled, Prob
from reach_sizes import reaches

def keys(r):
    f = {x.regimen.label: x for x in r.fits.values()}
    return {n: [(f[l], 1 - 2 * j) for j, l in enumerate(r.parameter_index[n][0].split(" vs "))] for n in r.estimates}
kw = dict(simultaneous=False, random_state=1, n_folds=1); col = dict(outcome="Y", treatment=["A"], baseline=["S"], time_varying=[[]])
S = np.repeat([0, 1, 2], [60000, 120, 10]); A = np.concatenate([np.arange(60000) < 30000, np.arange(120) < 12, np.arange(10) < 1]) * 1
Y = np.where(S == 0, np.where(np.arange(S.size) % 2, .49, .51), np.where(S == 1, A * 1.0, .5)); d = pd.DataFrame(dict(S=S * 1.0, A=A, Y=Y))
for last in (.00004, None):
    for lo in (.4, 1e-7):
        r = LTMLE({"never": (0,), "always": (1,)}, reference="never", g_bounds=(lo, 1.0), outcome_learner=Pooled(), pseudo_learner=Pooled(), treatment_learner=Prob(last), **kw).fit(d, **col)
        k = reaches(r, keys(r))
        for n, e in r.estimates.items(): print("B4", last, lo, n, "psi %.8f" % e.psi, "CI", np.round(e.plugin_interval, 8), "R %.3f" % e.bound_ratio, {a: round(float(b), 3) for a, b in k[n].items()})
print("truth of the contrast", 120 / 60130)
S = np.repeat([0, 1], [50, 1001]); A = np.concatenate([np.arange(50) < 4, np.arange(1001) < 100]) * 1; Y = np.full(1051, .5); Y[:4] = [0, 0, 1, 1]
r = LTMLE({"always": (1,)}, g_bounds=(.1, 1.0), outcome_learner=CellMeans(), pseudo_learner=CellMeans(), treatment_learner=CellProbabilities(), **kw).fit(pd.DataFrame(dict(S=S * 1.0, A=A, Y=Y)), **col)
f = next(iter(r.fits.values())); D = f.influence_curve_scaled; O = f.omitted_curve_scaled; a, b = (np.sqrt(influence_variance(x, None)) for x in (D, D + O))
C = next(iter(reaches(r, keys(r)).values()))["rev14"]; q = f.steps[0].trained_on; o = np.where(q, 1 / f.cumulative_unbounded[:, 0] - 1 / f.cumulative[:, 0], 0)
print("M1 se %.6f raw %.6f ratio %.4f C %.4f | k %d bound %.4f | effective k %.2f bound %.4f" % (a, b, b / a, C, (o > 0).sum(), 1 + C / (o > 0).sum() ** .5, o.sum() / o.max(), 1 + C * (o.max() / o.sum()) ** .5))
n = 40000; W = np.repeat([0, 1], n // 2); i = np.arange(n) % (n // 2); A = (i < 400) * 1; R = np.where(A == 1, i < 80, True); Y = np.where(R, (np.arange(n) % 2) * 1.0, np.nan)
p = Stochastic(lambda h: np.tile([.8, .2], (len(h), 1)), "random", density_kind="known")
for pool in (None, "pooled"):
    m = LTMLE({"random": (p,)}, g_bounds=(.018, 1.0), outcome_learner=CellMeans(), pseudo_learner=CellMeans(), treatment_learner=CellProbabilities(), censoring_learner=CellProbabilities(), **({"hazard_pooling": pool} if pool else {}), **kw)
    r = m.fit(pd.DataFrame(dict(W=W * 1.0, A=A, C=R * 1, Y=Y)), outcome="Y", treatment=["A"], baseline=["W"], time_varying=[[]], censoring=["C"])
    c = r.repeats[0].mechanism; e = next(iter(r.estimates.values())); print("M6", pool, "R %.6f" % e.bound_ratio, "models", c.censoring_models, "observed", np.unique(c.censoring_observed[0], return_counts=True), {k: np.unique(v) for k, v in c.censoring[0].items()})

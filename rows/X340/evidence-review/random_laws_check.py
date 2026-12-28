"""random_laws_check.py: the formulas of random_laws.py against the library on 20 frames (largest relative difference of estimate, error, ratio and reaches)."""
import os, warnings; warnings.simplefilter("ignore"); os.environ["CLEVERLY_NUM_THREADS"] = "1"
import numpy as np, pandas as pd
from sklearn.dummy import DummyRegressor
from cleverly.longitudinal import LTMLE
from tests.discrete_law_hazard_time_varying import CellProbabilities
from reach_sizes import NAMES, reaches
worst = 0
for i in range(20):
    r = np.random.default_rng([346, i]); n = 5000; b = r.uniform(.2, .3); S = r.choice(4, n, p=[.95, .02, .02, .01]); A = (r.random(n) < np.array([.6, .3, .1, .05])[S]) * 1; Y = np.array([0, 2, -1, 3.])[S] + r.standard_normal(n)
    f = LTMLE({"always": (1,)}, g_bounds=(b, 1.0), n_folds=1, outcome_learner=DummyRegressor(), pseudo_learner=DummyRegressor(), treatment_learner=CellProbabilities(), simultaneous=False).fit(pd.DataFrame(dict(S=S * 1.0, A=A, Y=Y)), outcome="Y", treatment=["A"], baseline=["S"], time_varying=[[]])
    x = next(iter(f.estimates.values())); k = reaches(f, {0: [(next(iter(f.fits.values())), 1.0)]})[0]
    g = np.array([A[S == s].mean() for s in range(4)])[S]; gb = np.maximum(g, b); up = np.where(A == 1, 1 / np.where(g > 0, g, 1), 0); psi = np.sum(A * Y / gb) / np.sum(A / gb); e = Y - psi; D, O = A * e / gb, e * (up - A / gb); se = np.sqrt(np.mean(D ** 2) / n)
    R = se / np.sqrt(np.var(D + O) / n + O.mean() ** 2); o = up - A / gb; c = o > 0; q = lambda w: np.sum(w * e ** 2) / np.sum(w); m = np.mean(1 - g / gb); a = q(A / gb)
    cap = max(q(np.minimum(o, v)) for v in np.unique(o[c])); mine = [psi, se, R, *(m * np.sqrt(max(a, v)) / se for v in (q(o), max(q(o), q(c * 1.0)), max(q(o), q(c * 1.0), cap)))]
    lib = [x.psi, x.plugin_std_error, x.bound_ratio, k["rev14"], k["plain"], k["caps"]]; d = np.abs(np.array(mine) / np.array(lib) - 1); worst = np.maximum(worst, d)
    if d.max() > .01: print(i, b, [(int((S == s).sum()), int(A[S == s].sum())) for s in range(4)], np.round(mine, 4), np.round(lib, 4))
print("largest relative difference: psi, se, R, rev14, plain, caps", worst)

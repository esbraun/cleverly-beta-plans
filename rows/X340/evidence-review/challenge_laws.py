"""challenge_laws.py LAW ROWS BOUND UPPER DRAWS [key=value ..]: the laws of the challenge with random draws.

Run from a checkout of the library with this folder on PYTHONPATH.  LAW is
policy  one visit, a known random plan that treats with probability q, dropout after treatment (B1)
upper   one visit, `always`, a bound on the upper side (B2)
small   one visit, `always`, a small group treated rarely (B3)
`wrong=1` is a constant outcome model, `hazard=1` a hazard fit, whose reach has the planned inner size of .5.
Each draw is fitted at the bound and at 1e-7, on the same rows.
"""
import os, sys, warnings; warnings.simplefilter("ignore"); os.environ["CLEVERLY_NUM_THREADS"] = "1"
import numpy as np, pandas as pd
from sklearn.dummy import DummyClassifier
from cleverly.interventions import Stochastic
from cleverly.longitudinal import LTMLE
from tests.discrete_law_hazard_time_varying import CellMeans, CellProbabilities
from reach_variants import VARIANTS, reaches

law, N, lo, hi, D = sys.argv[1], int(sys.argv[2]), sys.argv[3], float(sys.argv[4]), int(sys.argv[5])
P = dict(kv.split("=") for kv in sys.argv[6:]); g = lambda k, d: float(P.get(k, d)); wrong = g("wrong", 0); folds = int(g("folds", 1)); seed = int(g("seed", 0))
haz = g("hazard", 0); q = g("q", .2)
def draw(r):
    if law == "policy":
        W = (r.random(N) < .5) * 1; A = (r.random(N) < g("a", .02)) * 1; C = (r.random(N) < np.where(A == 1, g("keep1", .2), g("keep0", 1))) * 1
        Y = (r.random(N) < np.where(A == 1, g("y1", .5), g("y0", .5)) + g("w", 0) * (W - .5)) * 1.0
        return pd.DataFrame(dict(W=W, A=A, C=C, Y=np.where(C == 1, Y, np.nan)))
    if law == "upper":
        W = (r.random(N) < g("p", .5)) * 1; A = (r.random(N) < np.where(W == 1, g("g1", .9), g("g0", .4))) * 1; Y = (r.random(N) < np.where(W == 1, g("y1", .7), g("y0", .3))) * 1.0
    else:
        W = (r.random(N) < g("p", .02)) * 1; A = (r.random(N) < np.where(W == 1, g("g1", .01), g("g0", .5))) * 1; Y = (r.random(N) < np.where(W == 1, g("y1", .5), g("y0", .5))) * 1.0
    return pd.DataFrame(dict(W=W, A=A, Y=Y))
truth = {"policy": q * g("y1", .5) + (1 - q) * g("y0", .5), "upper": g("p", .5) * g("y1", .7) + (1 - g("p", .5)) * g("y0", .3), "small": g("p", .02) * g("y1", .5) + (1 - g("p", .02)) * g("y0", .5)}[law]
plan = {"policy": (Stochastic(lambda h: np.tile([1 - q, q], (len(h), 1)), "random", density_kind="known"),)} if law == "policy" else {"always": (1,)}
def fit(d, b, haz=haz):
    drop = dict(censoring=["C"]) if law == "policy" and not g("nodrop", 0) else {}
    ol = DummyClassifier() if wrong else (CellProbabilities() if haz else CellMeans())
    ex = dict(survival_model="hazard") if haz else {}
    return LTMLE(plan, g_bounds=b, n_folds=folds, outcome_learner=ol, treatment_learner=CellProbabilities(), censoring_learner=CellProbabilities(), simultaneous=False, random_state=1, **ex).fit(d, outcome=["Y"] if haz else "Y", treatment=["A"], baseline=["W"], time_varying=[[]], **drop)
twin = lambda d, b: fit(d, b, 0)
bound = lo if lo == "auto" else (float(lo), hi); rows = []; lost = 0
for i in range(D):
    d = draw(np.random.default_rng([340, seed, i]))
    try: f, u = fit(d, bound), fit(d, (1e-7, 1.0))
    except Exception as e:
        lost += 1
        if lost < 3: print(repr(e)[:300])
        continue
    x, o = next(iter(f.estimates.values())), next(iter(u.estimates.values()))
    if haz:  # one visit: the masses of the iterated-mean twin, times the planned .5, over the hazard error
        t = twin(d, bound); k = next(iter(reaches(t).values())); s = x.plugin_std_error
        k = dict(k, plan=.5 * k["mass"] / s, arm=.5 * k["mass_arm"] / s, follow=.5 * k["mass_follow"] / s, stop=np.inf)
    else: k = next(iter(reaches(f).values()))
    c = lambda e: int(e.plugin_interval[0] <= truth <= e.plugin_interval[1])
    rows.append(dict(R=x.bound_ratio, shown_now=x.supplies_inference, cov=c(x), open=c(o), err=x.psi - truth, se=x.plugin_std_error, **k))
T = pd.DataFrame(rows); low = T.R < .95
def cell(s): return f"{s.mean():.3f}: {T[s]['cov'].mean():.3f} / {T[s].open.mean():.3f}" if s.any() else "0"
print(" ".join(sys.argv[1:]), "| n", len(T), "lost", lost, "| medians R %.3f plan %.2f arm %.2f follow %.2f mass %.4f %.4f clip %.4f" % tuple(T[["R", "plan", "arm", "follow", "mass", "mass_follow", "clip"]].median()), "bias/se %.2f se/sd %.2f" % (T.err.mean() / T.se.mean(), T.se.mean() / T.err.std()))
print("  all", cell(T.R > -1), "| 5% line", cell(T["clip"] <= .05), "| ratio", cell(~low), *[f"| +{v} {cell(~(low & (T[v] >= .65)))}" for v in VARIANTS], "| added by plan", cell(low & (T.plan < .65)), "| reach doubled", cell(~(low & (2 * T.plan >= .65))), flush=True)

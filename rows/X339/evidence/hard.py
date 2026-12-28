"""X339 pilot: coverage and count labels of a null covariate V's coefficients (true value 0).

python hard.py OUT FAMILY KIND LEVEL J REPS [SEED]
Set TMLE_REPO to a cleverly-tmle checkout, and M to the rows per cluster (40; 10 for drtmle).
FAMILY in_sample|stacked|drtmle (declared mechanism); KIND cate|crr|identity|logit|log, with _w for
projection weights exp(W), _ow for the same as observation weights; LEVEL site | row | icc<x> (between-cluster share x) | t3 (row-level, t with 3 df) | logn (row-level, lognormal) | bin1 (a balanced site sign plus 1% noise in one site) | in<k> (a row-level
indicator held only in k clusters, by half of their rows).
"""
import os, sys, warnings
for v in ("OMP", "OPENBLAS"): os.environ[v + "_NUM_THREADS"] = "1"
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from scipy.special import expit
from cleverly.estimators import TMLE, DRTMLE
from cleverly.learners import GLM
from cleverly.bases import Linear, Modifiers
from cleverly.effect_modification import EffectModification
from cleverly.msm import MSM
if "drtmle" in sys.argv[2:3]:
    sys.path.insert(0, os.environ["TMLE_REPO"])
    from sklearn.linear_model import LinearRegression
    from tests.studies.canonical_drtmle import ColumnLogistic
def X(a, w):
    v = np.asarray(w["V"], float); a = float(a)
    return np.column_stack([np.ones_like(v), np.full_like(v, a), v, a * v])
def h(a, w): return np.exp(np.asarray(w["W"], float))
def make(g, J, level, m=int(os.environ.get("M", 40))):
    n = J * m; c = np.repeat(np.arange(J), m); W = g.normal(size=n)
    if level == "site": V = g.normal(size=J)[c]
    elif level == "bin1": V = np.where(c % 2, 1., -1.) + .01 * (c == 0) * W
    elif level == "row": V = g.normal(size=n)
    elif level == "logn": V = np.exp(g.normal(size=n))
    elif level == "t3": V = g.standard_t(3, size=n)
    elif level.startswith("icc"):
        r = float(level[3:]); V = np.sqrt(r) * g.normal(size=J)[c] + np.sqrt(1 - r) * g.normal(size=n)
    else: V = ((c < int(level[2:])) & (g.random(n) < .5)).astype(float)
    p1 = expit(.4 * W); A = (g.random(n) < p1).astype(int)
    u = (g.choice((-1., 1.), (J, 2)) * g.uniform(.5, 1, (J, 2)))[c, A]
    p = expit(-.4 + .4 * W + .5 * A); Y = (g.random(n) < p + .95 * u * np.minimum(p, 1 - p)).astype(int)
    return pd.DataFrame(dict(Y=Y, A=A, W=W, V=V, id=c, g0=1 - p1, g1=p1))
def one(a):
    fam, kind, level, J, s = a
    warnings.simplefilter("ignore")
    d = make(np.random.default_rng([339, s]), J, level)
    if kind in ("cate", "crr"):
        kw = dict(estimands=None, effect_modification=EffectModification(Linear(["V"]), Modifiers(["V"]), "difference" if kind == "cate" else "log_ratio"))
    else:
        extra = dict(weights=h, weights_kind="known") if kind.endswith("_w") else {}
        kw = dict(estimands=None, msm=MSM(design=X, terms=("1", "a", "V", "aV"), design_kind="known", link=kind.split("_")[0], **extra))
    fk = {}
    if kind.endswith("_ow"): d["w"] = np.exp(d["W"]); fk = dict(weights="w")
    if fam == "in_sample": kw |= dict(cross_fit=False)
    else: kw |= dict(cross_fit=True, n_folds=5)
    cls = TMLE
    if fam == "drtmle": cls = DRTMLE; kw |= dict(g_bounds=(.01, .99), reduced_crossfit="foldwise", reduced_outcome_learner=LinearRegression(), reduced_mechanism_residual_learner=LinearRegression(), reduced_treatment_learner=ColumnLogistic()); fk = dict(treatment_probabilities={0: "g0", 1: "g1"})
    if fam != "drtmle": kw |= dict(treatment_learner=GLM(), simultaneous=False)
    try: f = cls(outcome_learner=GLM(), random_state=1, **kw).fit(d, outcome="Y", treatment="A", covariates=["W", "V"], id="id", **fk).single()
    except Exception as e: return [("lost", type(e).__name__ + str(e)[:300]) + (np.nan,) * 7]
    r = []
    for k, e in f.estimates.items():
        if "V" not in k: continue
        try: ci = e.ci; se = e.std_error
        except Exception: ci = (np.nan, np.nan); se = np.nan
        r.append((k, e.inference, e.psi, se, *ci, f.estimand_floors.get(k), f.estimand_floor_reasons.get(k), e.deciding_df))
    return r
if __name__ == "__main__":
    out, fam, kind, level, J, reps = sys.argv[1:7]; J, reps = int(J), int(reps)
    jobs = [(fam, kind, level, J, s) for s in range(reps)]
    with ProcessPoolExecutor(4) as x: D = pd.DataFrame([q for z in x.map(one, jobs, chunksize=5) for q in z], columns="k st psi se lo hi floor why df".split())
    D.to_csv(out, index=False)
    for k, g in D.groupby("k"):
        if k == "lost": print(fam, kind, level, J, "lost", len(g), g.st.iloc[0]); continue
        o = g.dropna(subset=["lo"])
        print(f"{fam:9s} {kind:10s} {level:7s} J={J:3d} {k:22s} n={len(g)} shown={len(o)} cover={((o.lo<=0)&(o.hi>=0)).mean():.3f} rmsSE/SD={np.sqrt((o.se**2).mean())/o.psi.std():.3f} floor={g.floor.iloc[0]} {g.why.iloc[0]} {g.st.value_counts().to_dict()}", flush=True)

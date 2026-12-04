"""Part B rev B3 pre-study: the declared Super Learner Q-ok (D1) and Q-ok-C (D1-C) at the ladder's top rung.

Derived from review B2's lp.py. Usage: prestudy.py <pipeline> <start> <reps> <R> <out.jsonl>.
Appends one JSON line per data set and skips seeds already in <out.jsonl> (checkpointing)."""
import sys, time, warnings, json
import numpy as np, pandas as pd
warnings.simplefilter("ignore")
sys.path.insert(0, "/home/user/cleverly-tmle")
import cleverly.validation._learner_refusals as lr
lr.learner_tools_refusal = lambda result, what="": None  # lift the Part A dose refusal for the pilot
from cleverly.data import CausalData
from cleverly.estimators import TMLE
from cleverly.interventions import Shift
from cleverly.validation import refute
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures

COV = ["W1", "W2", "W3", "W4", "B1"]

def law(n, kind, r):
    clustered = kind == "C"
    if clustered:
        G = n // 5; cl = np.repeat(np.arange(G), 5)
        W5 = r.standard_normal(G)[cl]; ug = r.normal(0, 0.5, G)[cl]; vg = r.normal(0, 0.7, G)[cl]
    else:
        cl = None; W5 = np.zeros(n); ug = 0.0; vg = 0.0
    W = r.standard_normal((n, 4)); B = r.integers(0, 2, n).astype(float)
    mu = 0.6*W[:, 0] - 0.5*W[:, 1] + 0.4*B + 0.5*W[:, 2]*B + 0.4*W5
    A = mu + ug + r.standard_normal(n)
    Y = (A*(1 + 0.4*W[:, 0]) - 0.15*A**2 + 0.5*W[:, 0]**2 + 0.8*W[:, 1]*W[:, 2] + B + 0.5*W5 + vg
         + (0.6 + 0.4*np.abs(W[:, 0]))*r.standard_normal(n))
    f = pd.DataFrame(W, columns=COV[:4]); f["B1"] = B; f["A"] = A; f["Y"] = Y
    cov = list(COV)
    if clustered:
        f["W5"] = W5; f["c"] = cl; cov.append("W5")
    if kind == "M":
        p = 1/(1 + np.exp(-(1.5 + 0.5*W[:, 0] - 0.4*A)))
        f["d"] = (r.random(n) < p).astype(int); f.loc[f.d == 0, "Y"] = np.nan
    return f, cov

def pipeline(name):
    poly = make_pipeline(PolynomialFeatures(2), LinearRegression())
    rf = RandomForestRegressor(n_estimators=50, random_state=0)
    ok = dict(outcome_learner=poly, cross_fit=True, n_folds=5)
    ins = dict(outcome_learner=rf, cross_fit=False)
    okin = dict(outcome_learner=poly, cross_fit=False)
    from cleverly import SuperLearner
    from sklearn.ensemble import ExtraTreesRegressor
    sl = SuperLearner(library=[("glm2", make_pipeline(PolynomialFeatures(2), LinearRegression())), ("et", ExtraTreesRegressor(n_estimators=40, min_samples_leaf=10, random_state=0))], n_folds=3, random_state=0)
    oksl = dict(outcome_learner=sl, cross_fit=True, n_folds=5)
    return {"oksl": oksl, "oksl-C": oksl, "ok": ok, "ins": ins, "ok-C": ok, "ins-C": ins, "ok-M": okin, "ins-M": ins}[name]

name, start, reps, R, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
import os
done = set()
if os.path.exists(out):
    for line in open(out):
        try:
            q = json.loads(line); done.add((q["pipeline"], q["seed"]))
        except ValueError:
            pass
kind = "C" if name.endswith("-C") else "M" if name.endswith("-M") else "D"
for s in range(start, start + reps):
    if (name, s) in done:
        continue
    r = np.random.default_rng(50000 + s)
    f, cov = law(1000, kind, r)
    extra = {"id": "c"} if kind == "C" else {"delta": "d"} if kind == "M" else {}
    data = CausalData.from_frame(f, outcome="Y", treatment="A", covariates=cov, treatment_kind="continuous", **extra)
    est = TMLE(policies=[Shift(0.5, cap=None)], treatment_learner=LogisticRegression(max_iter=2000),
               ratio="density", random_state=s, q_bounds=(-40.0, 40.0), **pipeline(name))
    t = time.time()
    fit = est.fit(data).single()
    alias = next(iter(fit.estimates))
    rep = refute(fit, estimand=alias, tests=("subset",), subset_fraction=(0.7,), n_replicates=R, random_state=s)
    test = rep.tests[0]
    rec = {"pipeline": name, "seed": s, "secs": round(time.time() - t, 1), "psi": float(fit[alias].psi),
           "se": float(fit[alias].plugin_std_error)}
    from scipy.stats import chi2
    vals = np.asarray(test.values, dtype=float); vals = vals[np.isfinite(vals)]
    N = int(f["c"].nunique()) if kind == "C" else len(f); m = int(0.7*N)
    ref = rec["se"]*np.sqrt((N/m - 1.0)*N/(N - 1.0))
    rho = float(vals.std(ddof=1)/ref); k = len(vals); stat = (k - 1)*rho**2
    pv = float(2*min(chi2.cdf(stat, k - 1), chi2.sf(stat, k - 1)))
    rec.update(rho=rho, pvalue=pv, refits=k, lib_statistic=test.statistic, lib_p=test.statistic_pvalue)
    with open(out, "a") as fh:
        fh.write(json.dumps(rec) + "\n")

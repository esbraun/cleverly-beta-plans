"""Random weights over routes that the plan's controls leave out. One JSON line per fit.

PYTHONPATH=<tree>/src:<tree> python control.py OUT.json ; python control.py BASE.json BUILD.json
"""
import json, sys
if len(sys.argv) == 3 and sys.argv[2].endswith(".json"):
    from collections import Counter
    a, b = (json.load(open(f)) for f in sys.argv[1:])
    assert a.keys() == b.keys()
    c = Counter()
    for k in a:
        x, y = a[k], b[k]; fx, fy = isinstance(x, list), isinstance(y, list)
        kind = ("same" if x == y else "MOVED") if fx and fy else "FINITE LOST: " + y if fx else ("now finite, was " if fy else "refused, was ") + x[:60] + ("" if fy else " -> " + y[:60])
        c[k.split("|")[0] + " | " + kind] += 1
        if fx and x != y: print(k, x, y)
    for k, n in sorted(c.items()): print(n, k)
    sys.exit()
import warnings, itertools
import numpy as np
from joblib import Parallel, delayed
from sklearn.linear_model import LinearRegression, LogisticRegression
import cleverly
from cleverly.estimators import TMLE, CTMLE, DRTMLE
from tests.unit.test_projection_fold_rank import frame

def one(key, est, d, kw, cols):
    warnings.simplefilter("ignore")
    try:
        r = est(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), simultaneous=False,
                q_bounds=(-5., 25.), n_jobs=1, g_bounds=(.05, .95), **kw).fit(d, outcome="Y", treatment="A", covariates=["V", "W"], weights="wt", **cols)
        rs = r if cols.get("intermediate") else [r.single() if hasattr(r, "single") else r]
        v = [(k, float(e.psi), float(e.variance), str(e.inference)) for r in (rs.values() if hasattr(rs, "values") else rs) for k, e in r.estimates.items()]
        return key, v if all(np.isfinite(x[1]) and (np.isfinite(x[2]) or "few" in x[3]) for x in v) else "nan"
    except Exception as x:
        return key, f"{type(x).__name__}: {str(x)[:90]}"

jobs = []
def data(seed, n, p, arms=2):
    rng = np.random.default_rng(seed)
    d = frame(np.arange(40), seed=seed, arms=arms).iloc[:n].reset_index(drop=True)
    d["V"] = rng.integers(0, 2, n) * 1.; d["wt"] = np.where(rng.random(n) < p, 0, rng.uniform(.5, 2, n)); return d, rng
for seed in range(24):
    p = .2 if seed % 2 else .72
    d, rng = data(seed, 70, p)
    for strat, t in itertools.product(("greedy", "ordered", "discrete", "lasso", "oat"), ("ate", "att")):
        kw = dict(strategy=strat, estimands=(t,), random_state=seed, n_folds=2)
        if strat != "oat": kw.update(selection_folds=7)
        if strat == "discrete": kw["candidates"] = [["V"], ["V", "W"]]
        jobs.append((f"ctmle {strat} {t}|{seed}", CTMLE, d, kw, {}))
    g = np.full(len(d), .5)
    for ts, cv in (("pooled", True), ("fold", False), ("pooled", False)):
        kw = dict(targeting_scheme=ts, cv_evaluation=cv, n_folds=8, random_state=seed)
        for t in ("att", "atc"):
            jobs.append((f"known_score {t}|{seed} {ts} {cv}", TMLE, d, kw | dict(estimands=(t,), conditional_form="known_score", treatment_probabilities="gA"), "G"))
        jobs.append((f"all|{seed} {ts} {cv}", TMLE, d, kw | dict(estimands="all"), {}))
        jobs.append((f"pair ate+att|{seed} {ts} {cv}", TMLE, d, kw | dict(estimands=("ate", "att")), {}))
        jobs.append((f"rr/or|{seed} {ts} {cv}", TMLE, d.assign(Y=(d.Y > 6) * 1.), kw | dict(estimands=("rr", "or"), q_bounds_="b"), {}))
        d3, _ = data(seed, 110, p, 3)
        for t in ("att", "atc", "ate"):
            jobs.append((f"3arm {t}|{seed} {ts} {cv}", TMLE, d3, kw | dict(estimands=(t,)), {}))
        dm = d.assign(D=(rng.random(len(d)) > .2) * 1); dm.loc[dm.D == 0, "Y"] = np.nan
        for t in ("ate", "att"):
            jobs.append((f"missing {t}|{seed} {ts} {cv}", TMLE, dm, kw | dict(estimands=(t,)), dict(delta="D")))
        dz = d.assign(Z=rng.integers(0, 2, len(d)))
        jobs.append((f"cde att|{seed} {ts} {cv}", TMLE, dz, kw | dict(estimands=("ate", "att")), dict(intermediate="Z")))
    jobs.append((f"drtmle|{seed}", DRTMLE, d, dict(estimands=("ate",), n_folds=8, random_state=seed), {}))
def run(key, est, d, kw, cols):
    kw = dict(kw)
    if cols == "G":
        kw.pop("treatment_probabilities"); cols = dict(treatment_probabilities=np.full(len(d), .5), mechanism_law="target")
    if kw.pop("q_bounds_", None):
        warnings.simplefilter("ignore")
        try:
            r = est(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(), simultaneous=False, n_jobs=1, g_bounds=(.05, .95), **kw).fit(d, outcome="Y", treatment="A", covariates=["V", "W"], weights="wt").single()
            v = [(k, float(e.psi), float(e.variance), str(e.inference)) for k, e in r.estimates.items()]
            return key, v if np.isfinite([x[1:3] for x in v]).all() else "nan"
        except Exception as x: return key, f"{type(x).__name__}: {str(x)[:90]}"
    return one(key, est, d, kw, cols)
print(cleverly.__file__, len(jobs))
if len(sys.argv) > 2 and sys.argv[2]: jobs = [j for j in jobs if j[0].startswith(tuple(sys.argv[2].split(",")))]
json.dump(dict(Parallel(4)(delayed(run)(*j) for j in jobs)), open(sys.argv[1], "w"))

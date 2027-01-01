"""X424 rev 3: PAF width and coverage against main, on laws the plan does not name, and for AdaptiveIPTW.

Usage: ordinary.py ESTIMATOR LAW[,LAW] R    ESTIMATOR: tmle, cf, onestep, targeted
"""
import os, sys, warnings
H_ = os.path.dirname(os.path.abspath(__file__)); P = os.environ.get("ROWS", os.path.join(H_, "../.."))
sys.path[:0] = [f"{P}/X426/independent-plan-review", f"{P}/X424/probes", f"{P}/X424/independent-plan-review", f"{P}/X399/independent-plan-review"]
import numpy as np, pandas as pd
import mar, surface as x
from dataclasses import replace
from cleverly.estimators import AdaptiveIPTW
x.mode = "new"; LR = lambda: mar.LogisticRegression(C=1e6, max_iter=500)


def one(est, nm, i):
    d, cov, (t1, t0, to), m = mar.draw(nm, i)
    mk = (lambda: mar.c.ix()) if cov == ["W"] else LR
    kw = dict(outcome_learner=mk(), treatment_learner=LR(), missingness_learner=mk(), simultaneous=False, random_state=i, estimands=("par", "paf"))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        with x.candidate():
            if est in ("tmle", "cf"): f = mar.c.TMLE(cross_fit=est == "cf", n_folds=5, **kw)
            else: f = AdaptiveIPTW(form=dict(onestep="one_step", targeted="targeted")[est], cross_fit=False, **kw)
            f = f.fit(d, outcome="Y", treatment="A", delta="R", covariates=cov).single()
            e = f["paf"]; r = dict(m=m, lab=e.support.label, codes=" ".join(sorted({u.code for u in getattr(e, "cautions", ())})))
            if not x.log: return dict(r, none=True)
            for k, b in zip(("main", "new"), (x.log[-1][0], x.log[-1][2])):
                lo, hi = replace(e, _contrast=replace(e._contrast, bound=b)).plugin_interval
                r[k] = lo <= 1 - t0 / to <= hi; r["L" + k] = hi - lo
    return r


for nm in sys.argv[2].split(","):
    rows = []; err = []
    for i in range(int(sys.argv[3])):
        try: rows.append(one(sys.argv[1], nm, i))
        except Exception as q: err.append(repr(q)[:150])
    d = pd.DataFrame(rows)
    if err: print(nm, "errors", len(err), err[0])
    if not len(d) or "new" not in d: print(nm, "no interval", d.head(1).to_dict()); continue
    d = d[d.new.notna() & np.isfinite(d.Lmain)]; q = d.Lnew / d.Lmain
    g = lambda u: f"main {int(u.main.sum())} rev3 {int(u.new.sum())} of {len(u)}"
    print(sys.argv[1], nm, g(d), "| empty", g(d[d.m == 0]), "| widened %.2f median %.3f q95 %.3f length %.2f" % ((q > 1 + 1e-9).mean(), q.median(), q.quantile(.95), d.Lmain.median()), dict(d.lab.value_counts()), flush=True)

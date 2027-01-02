"""X399 rev 4: tilted PAF on laws the plan does not name, with three continuous covariates.

Usage: ordinary_tilt.py LAW[:tilt],... R [cf]. LAW as in X426's mar.py. Scores main (shown intervals) and the rule.
"""
import os, sys, warnings
H_ = os.path.dirname(os.path.abspath(__file__)); P = os.environ.get("ROWS", os.path.join(H_, "../.."))
sys.path[:0] = [f"{P}/X426/independent-plan-review", f"{P}/X424/independent-plan-review", f"{P}/X399/independent-plan-review"]
import numpy as np, pandas as pd
import targeted as T, mar
from scipy.special import expit
from cleverly.sensitivity.missingness import missingness_tilt
LR = lambda: mar.LogisticRegression(C=1e6, max_iter=500)


def truth(nm, t):
    from scipy.optimize import brentq
    n, rate, m = mar.SMOOTH[nm]; W = np.random.default_rng(1).normal(size=(400000, 3)); mild = m == "mild"
    lin = lambda a: .6 * W[:, 0] + .4 * W[:, 1] + .5 * a
    k = brentq(lambda k: expit(k + lin(0)).mean() - rate, -12, 5); g = expit(-.3 + (.4 if mild else .9) * W[:, 0] - .3 * W[:, 2])
    p = lambda a: expit((1.6 if mild else .9) + (.3 if mild else .8) * W[:, 1] - .3 * a)
    M = lambda a: p(a) * expit(k + lin(a)) + (1 - p(a)) * expit(k + lin(a) + t)
    return 1 - M(0).mean() / (g * M(1) + (1 - g) * M(0)).mean()


for item in sys.argv[1].split(","):
    nm, _, t = item.partition(":"); t = float(t or 1); tr = truth(nm, t); rows = []; cf = len(sys.argv) > 3
    for i in range(int(sys.argv[2])):
        d, cov, _, _ = mar.draw(nm, i); r = {}; T.SEEN.clear()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore"); T.MODE[0] = "main"
            try:
                f = mar.c.TMLE(outcome_learner=LR(), treatment_learner=LR(), missingness_learner=LR(), cross_fit=cf, n_folds=5, simultaneous=False, random_state=i,
                               estimands=("par", "paf")).fit(d, outcome="Y", treatment="A", delta="R", covariates=cov).single()
                for mode in ("main", "targ"):
                    T.MODE[0] = mode; F = missingness_tilt(f, [t], estimands=["paf"]).to_frame().iloc[0]
                    r[mode] = F.ci_lower <= tr <= F.ci_upper; r["L" + mode] = F.ci_upper - F.ci_lower
            except Exception as q: r = dict(err=repr(q)[:100])
        r["gap"] = T.SEEN.get("gap", 0); rows.append(r)
    d = pd.DataFrame(rows)
    if "err" in d: print(nm, "errors", d.err.notna().sum(), d.err.dropna().iloc[0]); d = d[d.err.isna()]
    s = d[d.Lmain.notna()]; h = d[d.Lmain.isna()]; q = s.Ltarg / s.Lmain
    print(nm, "tilt", t, "cf" if cf else "", "gap %.0e" % d.gap.max(), "| shown", len(s), "main", int(s.main.sum()), "rule", int(s.targ.sum()), "widened %.2f median %.2f q95 %.2f" % ((q > 1 + 1e-9).mean(), q.median(), q.quantile(.95)), "| withheld today", len(h), "rule covers", int(h.targ.sum()), "median length %.2f against %.2f" % (h.Ltarg.median(), s.Lmain.median()), flush=True)

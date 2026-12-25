"""B3: a learned value whose curve is 0 on every row while rules of the pairs differ."""
from small_fits import *
from cleverly.interventions import LearnedRule, Static
def go(d, tag, **kw):
    try:
        r = run(d, "plug", 5, outcome_by_arm=True, interventions=[Static(0., name="none"), Static(1., name="all")], **kw)
    except Exception as x: return print(tag, type(x).__name__, str(x)[:160])
    for k, e in r.estimates.items():
        f = getattr(e, "folds", None)
        try: ci = f"[{e.ci[0]:.4f}, {e.ci[1]:.4f}]"
        except Exception as x: ci = "withheld"
        try: se = f"{e.std_error:.4g}"
        except Exception: se = f"plugin {e.plugin_std_error:.4g}"
        print(tag, k, f"{e.psi:.5f}", se, ci, e.inference, None if f is None else (f.influence_variance, f.covariance, f.dropped))
r = np.random.default_rng(0); n = 200
from cleverly.learners.crossfit import random_partition
d0 = frame(n, 0)
base = run(d0, "plug", 5); fold = np.asarray(base.repeats[0].nuisance.folds.assignment)
for where in ((0, 1), (0, 1, 2)):
    d = d0.copy(); d["Y"] = 1.0
    for v in where:                      # failures of arm 0 sit in these folds only
        rows = np.flatnonzero((fold == v) & (d.A.to_numpy() == 0))[:8]; d.loc[rows, "Y"] = 0.0
    go(d, f"all treated succeed, failures in folds {where}")
    go(d, f"same, stacked {where}", cv_evaluation=False)

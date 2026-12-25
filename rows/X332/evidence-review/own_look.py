"""Saved and reloaded results, a missing outcome, weights with strata."""
import tempfile, os
from dropped_and_repeats import *
import cleverly
d = law(600, 3, .1); d["w"] = np.random.default_rng(0).uniform(.3, 3, 600)
def est(**k):
    s = dict(learned_rule=LearnedRule(), outcome_learner=L(), treatment_learner=LogisticRegression(), n_folds=5, simultaneous=True, random_state=0, cross_fit=True, cv_evaluation=True, interventions=KN); s.update(k); return TMLE(**s)
for cv in (True, False):
    f = est(cv_evaluation=cv).fit(d, outcome="Y", treatment="A", covariates=["W1", "W2"], weights="w", strata="W2"); r = f.single()
    g = est(cv_evaluation=cv, learned_rule=LearnedRule(fold_covariance=False)).fit(d, outcome="Y", treatment="A", covariates=["W1", "W2"], weights="w", strata="W2").single()
    path = os.path.join(tempfile.mkdtemp(), "r"); 
    r.save(path); q = cleverly.load(path); q = q.single() if hasattr(q, "single") else q
    ok = all(q.estimates[k].ci == e.ci and q.estimates[k].std_error == e.std_error for k, e in r.estimates.items())
    c1, c2 = (x.contrast(lambda p: p[0] - p[1], [V, "ey_known_regime[none]"]) for x in (r, q))
    print("cv_evaluation", cv, "reload equal", ok, "contrast equal", c1.ci == c2.ci)
    for k, e in r.estimates.items():
        b = g.estimates[k]; assert e.psi == b.psi
        assert np.isclose(e.variance, b.variance + (0 if e.folds is None else e.folds.added), rtol=1e-12), k
        if e.folds is not None: print("  ", k, f"{e.psi:.4f} SE {b.std_error:.4f} -> {e.std_error:.4f} [{e.ci[0]:.4f}, {e.ci[1]:.4f}]")
m = d.copy(); m.loc[:20, "Y"] = np.nan; m["D"] = m.Y.notna().astype(float)
for c in (dict(), dict(delta="D")):
    try: est().fit(m, outcome="Y", treatment="A", covariates=["W1", "W2"], **c); print("missing outcome ran")
    except Exception as x: print("missing outcome:", type(x).__name__, str(x)[:140])

"""The preview of the fit count on the fits whose pairs cannot be fitted (B2, M2)."""
from small_fits import *
from cleverly.learners import SuperLearner
def rare_y(n, s, py):
    d = frame(n, s, True); d["Y"] = np.random.default_rng(s + 99).binomial(1, py, n).astype(float); return d
sl = lambda: SuperLearner([LogisticRegression(), LogisticRegression(C=.01)], task="classification")
def plan(tag, d, kind, V, **kw):
    warnings.simplefilter("ignore")
    s = dict(learned_rule=rule(kind), outcome_learner=LogisticRegression() if set(np.unique(d.Y)) <= {0., 1.} else LinearRegression(), treatment_learner=LogisticRegression(), n_folds=V, simultaneous=False, random_state=0, cross_fit=True, cv_evaluation=True)
    if not set(np.unique(d.Y)) <= {0., 1.}: s["q_bounds"] = (-8., 10.)
    s.update(kw)
    try: p = TMLE(**s)._planned_fits(d, outcome="Y", treatment="A", covariates=["W1", "W2"], **({"id": "c"} if "c" in d else {})); print(tag, "planned", str(p).replace("\n", " / ")[:300], "| pairs counted:", "pair of outer" in str(p) or "pair of outer" in repr(p))
    except Exception as x: print(tag, type(x).__name__, str(x)[:120])
plan("24 rows", frame(24, 0), "blip", 3)
plan("3 clusters", frame(300, 1, False, clusters=3), "blip", 3, cv_evaluation=False)
plan("rare arm", frame(200, 0, False, .02), "blip", 5)
plan("rare outcome, super learner", rare_y(100, 0, .05), "plug", 5, outcome_learner=sl())
plan("3 clusters, super learner", frame(300, 1, False, clusters=3), "plug", 3, cv_evaluation=False, outcome_learner=SuperLearner([LinearRegression()], task="regression"))
plan("ordinary", frame(300, 1), "blip", 5)

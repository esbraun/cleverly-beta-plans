"""B1: outcomes of the two excluded folds do not reach the pair's rule, and q_bounds is required."""
from small_fits import *
from cleverly.interventions.learned import pair_rules
d = frame(300, 1, False)
try: TMLE(learned_rule=rule("blip"), outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), n_folds=5, random_state=0, cross_fit=True).fit(d, outcome="Y", treatment="A", covariates=["W1", "W2"])
except Exception as x: print(type(x).__name__, str(x)[:120])
from sklearn.linear_model import Lasso
for kind in ("plug", "blip", "blip-tree", "class"):
    kw = dict(outcome_learner=Lasso(alpha=.01))
    a = run(d, kind, 5, **kw); fo = np.asarray(a.repeats[0].nuisance.folds.assignment); e = d.copy()
    e.loc[(fo == 0) | (fo == 1), "Y"] = -8 + 18*np.random.default_rng(2).random(((fo == 0) | (fo == 1)).sum())
    b = run(e, kind, 5, **kw); A, B = (pair_rules(x.repeats[0].nuisance) for x in (a, b))
    print(kind, "rule without folds 0 and 1 unchanged:", np.array_equal(A[fo == 0, 1], B[fo == 0, 1]) and np.array_equal(A[fo == 1, 0], B[fo == 1, 0]), "| other pairs changed at", int((A != B).sum()), "entries")

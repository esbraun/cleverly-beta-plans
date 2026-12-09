"""G1: FrozenLearnedRule replay: exact on the same frame; on a reordered frame?"""
import warnings; warnings.simplefilter("ignore")
from base import *
from cleverly.estimators import TMLE
from cleverly.interventions.learned import freeze_learned_rule
from sklearn.linear_model import LogisticRegression
df, _ = synth(n=1000, seed=31)
kw = dict(outcome_learner=oq(), treatment_learner=LogisticRegression(max_iter=1000), cv_evaluation=True, n_folds=5, random_state=4)
fit = lambda d, rule: TMLE(learned_rule=rule, **kw).fit(d, outcome="Y", treatment="A", covariates=["W1", "W2"]).single()
from cleverly.interventions import LearnedRule
r = fit(df, LearnedRule()); e = r[list(r.keys())[0]]; print("fit", e.psi, e.support.label, e.support.row)
for fr in (False, True):
    fz = freeze_learned_rule(r, fold_rules=fr)
    for lab, d in [("same frame", df), ("rows reversed", df.iloc[::-1]), ("rows reversed, index reset", df.iloc[::-1].reset_index(drop=True)), ("rows shuffled", df.sample(frac=1, random_state=0))]:
        try:
            x = fit(d, fz); k = list(x.keys())[0]; print(f"fold_rules={fr} {lab:28s} psi={x[k].psi:.4f} {x[k].support.label} {x[k].support.row}")
        except Exception as ex: print(f"fold_rules={fr} {lab:28s} {type(ex).__name__}: {str(ex)[:160]}")
# what does the replay's rule per row look like vs the hand rule on reversed rows

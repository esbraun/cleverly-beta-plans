"""Point regime labels: T19 covers in-sample only; cross-fitted reads experimental. Clustered learned-rule folds move whole clusters."""
import warnings; warnings.simplefilter("ignore")
from base import *
from cleverly import RegimeMean
from cleverly.interventions import Static, Rule
from sklearn.linear_model import LogisticRegression
df, tr = synth(n=2000, seed=5, clusters=100)
rule = Rule(lambda w: np.where(w["W1"] > 0, 1, 0), name="W1>0", rule_kind="known")
for lab, m in [("in-sample LR", smethod(enabled=False, q=LogisticRegression())), ("cf LR", smethod(n_folds=10, fold_evaluation=False, q=LogisticRegression()))]:
    r = sstudy(df).estimate(RegimeMean([rule]), method=m); e = r[list(r.keys())[0]]
    print(lab, e.support.label, e.support.row, "|", e.support.reason[:200])
r = sstudy(df, cluster="cid").estimate(LearnedRuleValue(), method=smethod(n_folds=5))
fa = np.asarray(r.nuisance.folds.assignment)
print("clusters split across folds:", int((df.groupby("cid").apply(lambda g: len(set(fa[g.index]))) > 1).sum()))

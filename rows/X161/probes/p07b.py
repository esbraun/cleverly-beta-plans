import warnings; warnings.simplefilter("ignore")
from base import *
from cleverly import RegimeMean
from cleverly.interventions import Static, Rule
from sklearn.linear_model import LogisticRegression
df, tr = synth(n=2000, seed=5)
rule = Rule(lambda w: np.where(w["W1"] > 0, 1, 0), name="W1>0", rule_kind="known")
for lab, m in [("cf default", TMLEMethod()), ("in-sample default", TMLEMethod(cross_fitting=CrossFitting(enabled=False))), ("cf LR", smethod(n_folds=10, fold_evaluation=False, q=LogisticRegression()))]:
    r = sstudy(df).estimate(RegimeMean([rule]), method=m); e = r[list(r.keys())[0]]
    print(lab, e.support.label, e.support.row, e.support.reason[:300])

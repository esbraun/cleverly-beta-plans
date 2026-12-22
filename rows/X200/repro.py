import sys, warnings, itertools
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.tree import DecisionTreeRegressor, DecisionTreeClassifier
from cleverly import rank_exposures
from cleverly.estimators import TMLE
g = np.random.default_rng(119); n = 600
x, a = g.uniform(-1,1,n), g.integers(3,size=n)
f = pd.DataFrame(dict(x=x, a=a, email=g.integers(2,size=n), sms=g.integers(2,size=n), w=g.normal(size=n),
    y=a*(.4+x)+np.clip(g.standard_t(3,n),-20,20)), index=100+g.permutation(n))
if sys.argv[1]=="cat":
    from catboost import CatBoostRegressor, CatBoostClassifier
    k = dict(iterations=12, depth=4, thread_count=1, allow_writing_files=False, verbose=False, random_seed=119)
    q,p = CatBoostRegressor(**k), CatBoostClassifier(**k)
else:
    k = dict(max_depth=3, max_features=1, random_state=0)
    q,p = DecisionTreeRegressor(**k), DecisionTreeClassifier(**k)
m = TMLE(outcome_learner=q, treatment_learner=p, n_folds=3, q_bounds=(-22.,23.), random_state=119, n_jobs=1)
names=["a","email","sms"]
def tab(c,o,**kw):
    t=rank_exposures(f,candidates=list(o),covariates=c,outcome="y",estimator=m,**kw).to_frame()
    t=t.sort_values(["candidate","parameter"]).reset_index(drop=True)
    return t.select_dtypes("number")
for lab,cols,kw in (("mutual",["x","w"],{}),("bh",["x","w"],dict(adjustment="bh")),("fixed control",["x","w",*names],{}),("no mutual",["x","w"],dict(adjust_for_other_candidates=False))):
    r=tab(cols,names,**kw); worst=max((tab(cols,o,**kw)-r).abs().max().max() for o in itertools.permutations(names))
    print(lab, "max abs move", worst, flush=True)

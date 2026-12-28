"""M2 on the merge base: the truncation status loses its label by the same route."""
import numpy as np,pandas as pd,warnings; warnings.simplefilter("ignore")
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression,LinearRegression
import cleverly; from cleverly.longitudinal import LTMLE
rows=[p for p,c in {(0,0):460,(0,1):40,(1,0):250,(1,1):250}.items() for _ in range(c)]
f=pd.DataFrame(rows,columns=["A1","A2"]); f["W"]=np.arange(len(f))%2; f["Y"]=(np.random.default_rng(5).random(len(f))<.3).astype(int)
r=LTMLE({"always":1},g_bounds=(.6,1.),n_bootstrap=20,n_folds=1,random_state=0,simultaneous=False,outcome_learner=LogisticRegression(),pseudo_learner=LinearRegression(),treatment_learner=DummyClassifier()).fit(f,outcome="Y",treatment=["A1","A2"],baseline=["W"])
k=list(r.estimates)[0]
print(cleverly.__file__)
for x in (r[k].bootstrap,r.bootstrap.interval(k)): print(r[k].inference,x.diagnostic,x.withheld,x.ci)

import numpy as np,pandas as pd,warnings
from sklearn.tree import DecisionTreeClassifier as Tree
from sklearn.dummy import DummyClassifier
from cleverly.estimators import TMLE
warnings.filterwarnings("ignore")
r=np.random.default_rng(412)
x=np.repeat([0,1],[20,180])
d=pd.DataFrame(dict(X=x,A=x*r.integers(2,size=len(x)),Y=r.binomial(1,.2,len(x))))
f=TMLE(cross_fit=False,estimands=("rr","or","ey1"),
 outcome_learner=DummyClassifier(strategy="most_frequent"),
 treatment_learner=Tree(),random_state=1).fit(d,outcome="Y",
 treatment="A",covariates=["X"]).single()
print(np.unique(f.nuisance.propensity.values[:,1]),np.unique(f.nuisance.outcome.arms[1]))
from cleverly.validation._point_generated import PointTarget
m=f.nuisance.outcome.arms
for k in ("rr","or"):
 t=PointTarget(k,"all",1.,0.)
 w=np.ones(len(x))
 try: t.truth(m,w)
 except ZeroDivisionError:
  print(k,f[k].supplies_inference,round(f[k].psi,4),"undefined",
        all(0<a<1 for a in t.levels(m,w)))

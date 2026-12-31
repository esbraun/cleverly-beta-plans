import numpy as np,pandas as pd,warnings
from sklearn.dummy import DummyClassifier as D
from cleverly.estimators import TMLE
from cleverly.validation._point_generated import PointTarget
warnings.filterwarnings("ignore")
r=np.random.default_rng(412)
x=r.normal(size=500)
for p,name,j in [(.2,"att",1),(.8,"atc",0)]:
 a=r.binomial(1,p,len(x))
 y=r.binomial(1,.3+.1*a)
 f=TMLE(cross_fit=False,estimands=(name,),treatment_learner=D(strategy="most_frequent"),
  calibrate_propensity=False,random_state=1).fit(pd.DataFrame(dict(X=x,A=a,Y=y)),
  outcome="Y",treatment="A",covariates=["X"]).single()
 w=f.nuisance.propensity.values[:,j]
 print(name,f[name].supplies_inference,f[name].ci,w.sum())
 try: print(PointTarget(name,"all",1.,0.).truth(f.nuisance.outcome.arms,w))
 except ValueError as e: print(e)

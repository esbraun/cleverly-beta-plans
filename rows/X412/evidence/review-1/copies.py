import warnings,numpy as np,pandas as pd
from sklearn.tree import DecisionTreeClassifier as Tree
from cleverly.estimators import TMLE
warnings.filterwarnings("ignore")
r=np.random.default_rng(412)
x=np.repeat(np.arange(20),10)
a=r.integers(2,size=x.size)
y=r.binomial(1,.2+.5*a)
d=pd.DataFrame(dict(X=x,A=a,Y=y))
f=TMLE(cross_fit=True,n_folds=5,repeats=2,estimands=("ey1",),
 outcome_learner=Tree(),treatment_learner=Tree(),random_state=1).fit(
 d,outcome="Y",treatment="A",covariates=["X"]).single()
for nu in f.nuisances:
 g=nu.propensity.values[:,1].reshape(-1,10)
 m=nu.outcome.arms[1].reshape(-1,10)
 u=g.mean(1)
 v=m.mean(1)
 print(f["ey1"].supplies_inference,(np.ptp(g,1)>0).sum(),
       (u==0).sum(),round(m.mean(),6),round(((g*m).mean(1)/u).mean(),6),
       round(((u*v)/u).mean(),6))

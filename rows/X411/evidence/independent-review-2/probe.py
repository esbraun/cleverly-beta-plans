import warnings, numpy as np, pandas as pd
from cleverly.estimators import TMLE
from sklearn.linear_model import LogisticRegression as LR
warnings.simplefilter("ignore")
for seed,n,s,p,b,d,lo in [(41139,4000,.021,.015,.05,.8,.005),
                          (41140,6000,.004,.003,.015,.835,.05)]:
 rows=[]
 for i in range(400):
  r=np.random.default_rng([seed,i]); x=r.binomial(1,s,n)
  g=np.where(x,p,.5); a=r.binomial(1,g); y=r.binomial(1,b+d*x*a)
  f=TMLE(cross_fit=False,estimands=("ey1",),random_state=1,
    outcome_learner=LR(C=1e6),treatment_learner=LR(C=1e6),
    g_bounds=(lo,1-lo)).fit(pd.DataFrame(dict(X=x,A=a,Y=y)),
    treatment="A",outcome="Y",covariates=["X"],
    **({"treatment_probabilities":g} if seed==41139 else {})).single()
  e=f["ey1"]; l,u=e.plugin_interval; h=f.nuisance.propensity.values[:,1]
  if seed==41139: assert np.allclose(h,g)
  z=np.sort(np.maximum(h,5/(np.sqrt(n)*np.log(n)))); v=(1/z).cumsum()
  c=z[:v.searchsorted(v[-1]/2)+1].sum()
  q=np.maximum(1-h/lo,0).mean()/np.sqrt(e.variance)
  rows.append([l<=b+d*s<=u,c,q*y.std(),q,(a*x).sum()])
 hit,c,sd,unit,t=np.array(rows).T
 print(seed,round(np.median(c),2),sum(c<20),sum(sd>.25),sum(unit>.25))
 for mask in [c>=0,(c>=20)&(sd<=.25),t==0]:
  print(int(hit[mask].sum()),"/",int(mask.sum()))

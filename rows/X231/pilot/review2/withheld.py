import numpy as np,pandas as pd,warnings
from cleverly.longitudinal import StructuralNestedMean
from cleverly.learners import GLM
warnings.simplefilter('ignore')
rng=np.random.default_rng(1)
for J,m in ((2,200),(4,100),(10,40)):
  cl=np.repeat(np.arange(J),m);n=J*m;W=rng.normal(size=n);A1=rng.binomial(1,.5,n);L2=W+A1+rng.normal(size=n);A2=rng.binomial(1,.5,n)
  C=(cl==1)*1;f=pd.DataFrame(dict(W=W,C=C,A1=A1,L2=L2,A2=A2,Y=L2+A1+A2+rng.normal(size=n),id=cl))
  for nf in (1,5):
    try:
      r=StructuralNestedMean({"a":1,"n":0},reference="n",blip_features={1:["C"],2:[]},outcome_learner=GLM(family="gaussian"),treatment_learner=GLM(family="binomial"),n_folds=nf,random_state=1).fit(f,outcome="Y",treatment=["A1","A2"],baseline=["W","C"],time_varying=[[],["L2"]],family="gaussian",id="id")
      e=[v for k,v in r.estimates.items() if k.endswith(':C]')][0];print('J',J,'folds',nf,'fits',e.name,e.inference,'psi',round(e.psi,3),'variance',e.variance)
    except Exception as x: print('J',J,'folds',nf,type(x).__name__,str(x)[:150])

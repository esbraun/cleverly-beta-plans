import sys,warnings,json; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from cleverly.estimators import TMLE
import cleverly; 
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
sat=lambda: make_pipeline(PolynomialFeatures(3,interaction_only=True,include_bias=False),LogisticRegression(C=1e6,max_iter=500))
E=("ey0","ey1","ey_obs","ate","rr","or","par","paf")
out={}
for i in range(int(sys.argv[2]),int(sys.argv[3])):
  for law in ("small12","few","extrap","smooth"):
    r=np.random.default_rng([99,i,len(law)]); n=1000
    w=r.binomial(1,.03 if law=="small12" else .4,n); a=r.binomial(1,.5,n); v=r.normal(size=n)
    c=w*a if i%2 else w*(1-a)
    R=r.binomial(1,np.where(c,.02 if law!="extrap" else .005,.85)); q=np.where(c,.9 if law=="small12" else .15,.07)
    if law=="smooth": R=r.binomial(1,1/(1+np.exp(-.6-1.3*v+.6*a))); q=1/(1+np.exp(1.5-.9*v-.3*a))
    y=r.binomial(1,q); d=pd.DataFrame(dict(W=w,V=v,A=a,R=R,Y=np.where(R,y,np.nan),Z=np.arange(n)//4,wt=r.choice([0.,1,2],n,p=[.05,.6,.35]),S=r.binomial(1,.5,n)))
    for mode,kw,fk in (("plain",{},{}),("id",{},dict(id="Z")),("wt",{},dict(weights="wt")),("cf",dict(cross_fit=True,n_folds=5),{}),("rep",dict(cross_fit=True,n_folds=5,repeats=2),{}),("st",{},dict(strata="S"))):
      if i%3 and mode in("rep","st"): continue
      try: f=TMLE(outcome_learner=sat(),treatment_learner=sat(),missingness_learner=sat(),random_state=1,simultaneous=False,estimands=E,**{**dict(cross_fit=False),**kw}).fit(d,outcome="Y",treatment="A",delta="R",covariates=["W","V"] if law=="smooth" else ["W"],**fk).single()
      except Exception as x: out[f"{i}/{law}/{mode}"]=[type(x).__name__]; continue
      for k,e in f.estimates.items(): out[f"{i}/{law}/{mode}/{k}"]=[float(e.psi),*(map(float,e.ci) if e.supplies_inference else (0,0)),float(e._added),str(e.inference),e.support.label]
json.dump(out,open(sys.argv[1],"w"))

"""Named regime references on clustered fits; direct-estimator references by code; other label routes."""
import warnings, traceback
import numpy as np, pandas as pd, cleverly as cl
from cleverly.interventions import Static
from cleverly.estimators import TMLE, DRTMLE, CTMLE
from cleverly.data import CausalData
from sklearn.linear_model import LogisticRegression
warnings.simplefilter("ignore")
g = np.random.default_rng(3); n=1600; x=g.normal(size=n); h=np.arange(n)%80
a=g.binomial(1,.4,n); y=g.binomial(1,1/(1+np.exp(-.9*x-.5*a)))
L=dict(outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),cross_fit=False,random_state=1)
def show(tag,f):
    try:
        r=f(); r=r.single() if callable(getattr(r,"single",None)) else r
        print(tag,{k:(round(e.psi,5),round(e.std_error,6)) for k,e in r.estimates.items()})
    except Exception as ex:
        fr=traceback.extract_tb(ex.__traceback__)[-1]
        print(tag,type(ex).__name__,str(ex)[:150],fr.filename.split('/')[-1],fr.lineno)
def data(enc,cluster=True):
    f=pd.DataFrame(dict(x=x,h=h,a=np.array([enc[i] for i in a]),y=y))
    return f, dict(outcome="y",treatment="a",**({"id":"h"} if cluster else {}))
import inspect; print(inspect.signature(TMLE.fit))
for enc in [(0,1),("no","yes"),(10,20)]:
  for cl_ in (False,True):
    f,k=data(enc,cl_)
    iv=[Static(enc[0],name="never"),Static(enc[1],name="always")]
    show(f"regime named ref {enc} cluster={cl_}",lambda:TMLE(interventions=iv,reference="never",**L).fit(f,covariates=["x"],**k))
    show(f"regime default   {enc} cluster={cl_}",lambda:TMLE(interventions=iv,**L).fit(f,covariates=["x"],**k))
for enc in [(0,1),(1,2),(10,20),(-1,0),("no","yes")]:
  f,k=data(enc)
  for ref in (0,1,enc[0],enc[1]):
    show(f"direct TMLE ref={ref!r} {enc}",lambda:TMLE(reference=ref,estimands=("ate","att"),**L).fit(f,covariates=["x"],**k))
for E in (DRTMLE,CTMLE):
  for enc in [(0,1),(10,20),("no","yes")]:
    f,k=data(enc)
    show(f"{E.__name__} {enc}",lambda:E(reference=enc[0],**L).fit(f,covariates=["x"],**k))
    show(f"{E.__name__} att {enc}",lambda:E(reference=enc[0],estimands=("att",),**L).fit(f,covariates=["x"],**k))

"""effect_modification, difference and alternating log ratio: best against last."""
import warnings;warnings.simplefilter('ignore')
import numpy as np,pandas as pd,sys

from sklearn.dummy import DummyClassifier
from fit import Pilot
from cleverly.estimators import TMLE
import cleverly
from tests.unit._capability_sweep_support import _projection
import inspect
from cleverly.bases import Linear,Modifiers
EM=type(_projection())
class Ext(Pilot):
    def predict_proba(self,X): p=np.where(np.asarray(X)[:,0]==1,.015,.25); return np.column_stack([1-p,p])
def go(s,it,rule,scale):
    r=np.random.default_rng([11,s]);n=400;v=r.integers(0,3,n)
    d=pd.DataFrame(dict(L2=(v==2)*1.,L1=(v==1)*1.,X=r.normal(size=n),A=r.binomial(1,.5,n),Y=r.binomial(1,np.choose(v,[.25,.35,.15]))))
    f=TMLE(effect_modification=EM(Linear(['L1','L2']),Modifiers(['L1','L2']),scale),outcome_learner=Ext(),treatment_learner=DummyClassifier(),n_folds=5,random_state=1,step_bound=.5,stopping=rule,iterate=it,simultaneous=False,max_iter=300).fit(d,outcome='Y',treatment='A',covariates=['L2','L1','X']).single()
    return np.array([e.psi for e in f.estimates.values()]),[(x.converged,x.best_iterate,x.n_iter,x.projection and (x.projection.converged,len(x.projection.trace))) for x in f.fluctuations.values()]
for scale in('difference','log_ratio'):
  for rule in('relative','scaled_var'):
    o=[]
    for s in range(6):
        try:b,l=go(s,'best',rule,scale),go(s,'last',rule,scale)
        except Exception as e:o.append(type(e).__name__+str(e)[:150]);break
        o.append((b[1],l[1][0][0],float(np.nanmax(np.abs(b[0]-l[0])))))
    print(scale,rule,*o,sep='\n  ')

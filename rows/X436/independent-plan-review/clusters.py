import warnings, sys
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
warnings.simplefilter("ignore")
lr=LogisticRegression(C=np.inf,tol=1e-10,max_iter=2000)
def show(tag,x,**f):
    try:
        z=TMLE(cross_fit=False,simultaneous=False,treatment_learner=lr,outcome_learner=lr,random_state=1).fit(x,treatment='A',outcome='Y',weights='wt',covariates=['W'],**f).single()
        for k,e in z.estimates.items():
            if k in('ate','rr') or len(z.estimates)>8:
                ic=np.asarray(e.influence_curve) if e.influence_curve is not None else None
                print(tag,k,round(e.psi,6),e.plugin_std_error,getattr(e,'ci',None) if not callable(getattr(e,'ci',None)) else e.ci(),e.inference, 'ic0', None if ic is None else np.abs(ic[x.wt.to_numpy()==0]).max(initial=0))
    except Exception as err: print(tag,type(err).__name__,str(err)[:300])
r=np.random.default_rng(5); n=400
W=r.normal(size=n); g=np.arange(n)%40
A=r.binomial(1,1/(1+np.exp(-.5*W))); Y=r.binomial(1,1/(1+np.exp(-W-A+r.normal(size=40)[g])))
d=pd.DataFrame(dict(A=A,W=W,Y=Y,wt=1.,g=g))
for keep in (36,20,12,8):
    x=d.copy(); x.loc[x.g>=keep,'wt']=0
    show(f'cl{keep} zero',x,id='g'); show(f'cl{keep} drop',x[x.wt>0],id='g')
x=d.copy(); x.loc[40:,'wt']=0
show('iid40 zero',x); show('iid40 drop',x[x.wt>0])
t=d.iloc[:40].assign(wt=0.,A=2); p=pd.concat([d,t],ignore_index=True); show('arm',p)
t=d.iloc[:40].assign(wt=0.,Y=7); p=pd.concat([d,t],ignore_index=True); show('family',p); show('plain',d)

# two dose policies: identical ratio, different plug-in?  and the record's prediction for a dose policy
import numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.estimators import TMLE
from cleverly.interventions import *
r=np.random.default_rng(0); n=300
W=r.normal(size=n); D=r.normal(.3*W,1); Y=r.binomial(1,1/(1+np.exp(-(-1+.4*W+.4*D))))
f=pd.DataFrame(dict(W=W,D=D,Y=Y))
def go(p):
    R=TMLE(outcome_learner=LogisticRegression(),cross_fit=False,random_state=0,simultaneous=False,policies=p,estimands=None).fit(f,outcome="Y",treatment="D",covariates=["W"]).single()
    for k,e in R.estimates.items():
        if e.components:
            a,b=(c._record for c in e.components)
            print(k,round(e.psi,5),np.round(e.ci,5),e.interval_scale,e.support.label,"added/var",round(e._added/e.variance,3),"identical",a.identical(b),"same predictions",np.array_equal(a.predictions[0],b.predictions[0]),"ratio gap rows",int((np.abs(a.chances[0]-b.chances[0])>1e-9).sum()))

from cleverly.inference.node_variance import hazard_bound
from scipy.stats import norm; import functools; hazard_bound=functools.lru_cache(None)(hazard_bound)
def ref(a,b):
    p=a.population; w=p.weights; y=p.outcome; q=a.predictions[0][:,0]; g=a.chances[0][:,0]-b.chances[0][:,0]; T=w.sum(); z=norm.ppf(.975)
    def cut(key,m,y,val):
        best=0
        for t in np.unique(key):
            s=key>=t; v=set(y[s])
            if len(v)==1 and (val is None or v=={val}):
                best=max(best,hazard_bound(int(s.sum()),.05)*max(max(v),1-max(v))*m[s].sum())
        return best
    es=[];B=[]
    for s in(1,-1):
        m=w*np.maximum(s*g,0); u=m>0
        B.append((max(cut(m[u],m[u],y[u],None),cut(-q[u],m[u],y[u],0.),cut(q[u],m[u],y[u],1.))/T/z)**2); es.append(m*a.residuals[0])
    sq=es[0]**2+es[1]**2; f=np.minimum(1,np.divide((es[0]-es[1])**2,sq,out=np.ones_like(sq),where=sq>0))
    return sum(max(0,b-(f*e**2).sum()/T**2) for b,e in zip(B,es))
for d in(.5,.02,.0005):
    R=TMLE(outcome_learner=LogisticRegression(),cross_fit=False,random_state=0,simultaneous=False,policies=[Shift(0.,cap=None),Shift(d,cap=None)],estimands=None).fit(f,outcome="Y",treatment="D",covariates=["W"]).single()
    e=[e for e in R.estimates.values() if e.components][0]; print(d,e._added,ref(*(c._record for c in e.components)))

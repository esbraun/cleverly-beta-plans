"""X327's count on structural nested means: dose groups of growing size, and confounded data."""
import sys,warnings; warnings.simplefilter('ignore')
import numpy as np,pandas as pd
from joblib import Parallel,delayed
from sklearn.linear_model import LinearRegression,LogisticRegression
from cleverly.learners import GLM
from cleverly.longitudinal import StructuralNestedMean
ex=lambda z:1/(1+np.exp(-z))
def one(law,s):
    warnings.simplefilter('ignore'); r=np.random.default_rng(s); kind,k,p=law.split('_'); p=float(p); n=1000 if kind=='dose' else int(k)
    x=r.normal(size=n); a1=r.binomial(1,.5,n)
    if kind=='dose':
        k=int(k); v=r.uniform(0,.02,n); v[:k]=r.uniform(.9,1,k); a2=r.binomial(1,.5,n)
        y=r.binomial(1,.3+(p-.3)*v+a2*.25*v)*1.; truth=.25
    else:
        v=r.binomial(1,.5,n)*1.; a1=r.binomial(1,ex(1.5*x)); a2=r.binomial(1,ex(1.5*x+1.5*(a1-.5))); y=r.binomial(1,np.minimum(p*np.exp(.5*x),1))*1.; truth=0.
    f=pd.DataFrame(dict(V=v,X=x,A1=a1,A2=a2,Y=y))
    try:
        res=StructuralNestedMean({'always':[1,1],'never':[0,0]},reference='never',simultaneous=False,blip_features={1:[],2:['V']},regression_learner=GLM(family='gaussian'),outcome_learner=GLM(family='binomial'),treatment_learner=GLM(family='binomial'),n_folds=5,random_state=0).fit(f,outcome='Y',treatment=['A1','A2'],baseline=['V','X'],time_varying=[[],[]],family='binomial')
        nm=[q for q in res.estimates if q.startswith('blip[A2') and q.endswith('V]')][0]; e=res.estimates[nm]
        se=np.sqrt(np.sum(np.asarray(e.influence_curve)**2))/n
        silent=False
        if kind=='dose': silent=any(y[:k][a2[:k]==q].sum()==0 for q in(0,1))
        return dict(law=law,silent=silent,shown=e.supplies_inference,cov=float(abs(e.psi-truth)<=1.96*se))
    except Exception as q_: return dict(law=law,err=repr(q_)[:200])
t=pd.DataFrame(Parallel(4)(delayed(one)(l,s) for l in sys.argv[2].split(',') for s in range(int(sys.argv[1]))))
if 'err' in t: print(t.err.value_counts()); t=t[t.err.isna()]
print(t.groupby(['law','silent','shown'])['cov'].agg(['size','mean']))

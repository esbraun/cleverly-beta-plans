"""Own check: direct replay against the fit on routes the builder's tests do not combine."""
import warnings;warnings.simplefilter('ignore')
import numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression as L
from cleverly.estimators import TMLE
def d(s,n=500,p=.08):
    r=np.random.default_rng([88,s]);x=r.normal(size=n);a=r.binomial(1,1/(1+np.exp(-np.log(p/(1-p))-.4*x)));y=r.binomial(1,.3+.2*a).astype(float)
    y[r.random(n)<.15]=np.nan
    return pd.DataFrame(dict(D=(~np.isnan(y)).astype(int),X=x,A=a,Y=y,W=r.exponential(size=n),C=np.arange(n)//4))
tot=bad=corr=0
for s in range(2):
  for kw in ({},dict(weights='W'),dict(id='C'),dict(weights='W',id='C')):
    for o in (dict(cross_fit=False),dict(n_folds=5),dict(cross_fit=False,targeting='one_step')):
      for b in (None,(.05,.95)):
        mk=lambda **k:TMLE(estimands=('ate','rr','ey1'),outcome_learner=L(),treatment_learner=L(),missingness_learner=L(),random_state=1,simultaneous=False,**o,**k).fit(d(s),outcome='Y',treatment='A',covariates=['X'],delta='D',**kw).single()
        r=mk();q=mk(g_bounds=b) if b else r
        e=r.estimator.retarget(r.data,r.nuisance,estimands=r.config.estimands,conditions=r.config.support_conditions,g_bounds=b,g_bounds_conditional=b)[0]
        for k in q.estimates:
            tot+=1;A,B=e[k],q[k];corr+=A.leverage is not None
            f=lambda z:z.ci if z.supplies_inference else (0,0)
            if not(np.allclose([A.psi,*f(A)],[B.psi,*f(B)],rtol=1e-8) and A.inference==B.inference and A.support.label==B.support.label):
                bad+=1;print(s,kw,o,b,k,A.support.label,B.support.label,f(A),f(B)) if bad<5 else 0
print(tot,'compared',bad,'differ',corr,'corrected')

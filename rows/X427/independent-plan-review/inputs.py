"""Inputs the plan does not name: direct retarget against the fit, prototype on PYTHONPATH."""
import warnings;warnings.simplefilter('ignore')
import numpy as np,pandas as pd,cleverly
from sklearn.linear_model import LogisticRegression,LinearRegression
from cleverly.estimators import TMLE,DRTMLE
print(cleverly.__file__)
def data(seed,n=400,pt=.04,k=2,cont=False):
    r=np.random.default_rng([61,seed]);x=r.normal(size=n)
    a=r.choice(k,n,p=[1-pt*(k-1)]+[pt]*(k-1));y=.4*x+a+r.standard_t(3,n) if cont else r.binomial(1,1/(1+np.exp(-.3*x-.4*a)))
    return pd.DataFrame(dict(X=x,A=a,Y=y,V=r.integers(0,2,n),W=np.where(r.random(n)<.2,0,r.exponential(size=n)),C=np.repeat(np.arange(n//4),4)[:n]))
def ci(e):
    try: return e.ci
    except Exception: return None
def cmp(lab,build,fits=6):
    bad=[];m=0
    for s in range(fits):
        try:r=build(s)
        except Exception as e: bad.append(type(e).__name__+': '+str(e)[:90]);continue
        try:
            e,_=r.estimator.retarget(r.data,r.repeats[0].nuisance,estimands=r.config.estimands,conditions=r.config.support_conditions,g_bounds=r.config.g_bounds if 'bounds' in lab else None,g_bounds_conditional=r.config.g_bounds_conditional if 'bounds' in lab else None)
        except Exception as q: bad.append('RET '+type(q).__name__+': '+str(q)[:120]);continue
        for k,f in r.estimates.items():
            m+=1;a=e.get(k)
            if a is None: bad.append((s,k,'absent'));continue
            fc,ac=ci(f),ci(a)
            same=(fc is None)==(ac is None) and (fc is None or np.allclose(fc,ac,rtol=1e-8,atol=1e-8,equal_nan=True))
            if not same or f.inference!=a.inference or f.support.label!=a.support.label or f.support.reason!=a.support.reason: bad.append((s,k,f.inference,a.inference,fc,ac,f.support.label,a.support.label))
    print(lab,'estimates',m,'differences',len(bad),*bad[:2],sep='  ')
B=dict(outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),random_state=1,simultaneous=False)
L=B|dict(outcome_learner=LinearRegression())
fit=lambda m,d,**k:m.fit(d,outcome='Y',treatment='A',covariates=k.pop('cov',['X']),**k).single()
import sys
E3=('ate','att','atc','ey1','ey0')
J=dict(
 a=('ate att atc, units x1000, bounds passed',lambda s:fit(TMLE(estimands=E3,cross_fit=False,**L),data(s,cont=True).assign(Y=lambda d:d.Y*1000+5))),
 b=('weights with zeros, clusters',lambda s:fit(TMLE(estimands=E3,cross_fit=False,**B),data(s),weights='W',id='C')),
 c=('strata, 3 folds',lambda s:fit(TMLE(estimands=('ate',),n_folds=3,**B),data(s,pt=.1),strata=['V'],cov=['X','V'])),
 d=('three arms',lambda s:fit(TMLE(estimands=('ate','ey'),cross_fit=False,**B),data(s,k=3))),
 e=('rr or, no event in the treated',lambda s:fit(TMLE(estimands=('ate','rr','or'),cross_fit=False,**B),data(s).assign(Y=lambda d:np.where(d.A==1,0,d.Y)))),
 f=('alpha .1, one-step',lambda s:fit(TMLE(estimands=('ate','rr'),cross_fit=False,targeting='one_step',alpha_sig=.1,**B),data(s))),
 g=('fold targeting',lambda s:fit(TMLE(estimands=('ate',),n_folds=5,targeting_scheme='fold',**B),data(s,n=600,pt=.3))),
 h=('scaled_var',lambda s:fit(TMLE(estimands=('ate',),cross_fit=False,stopping='scaled_var',**B),data(s))),
 i=('cv evaluation',lambda s:fit(TMLE(estimands=('ate',),n_folds=5,cv_evaluation=True,targeting_scheme='fold',**B),data(s,n=600,pt=.3))),
 j=('max_iter 1, not converged',lambda s:fit(TMLE(estimands=('ate','att'),cross_fit=False,max_iter=1,tol=1e-14,**B),data(s))),
)
for k,(lab,b) in J.items(): cmp(lab,b,4)
from cleverly.estimators import CTMLE
J=dict(
 a=('unsolved score, balanced',lambda s:fit(TMLE(estimands=('ate','ey1'),n_folds=10,step_bound=.001,max_iter=2,**B),data(s,n=2000,pt=.4))),
 b=('strata in sample',lambda s:fit(TMLE(estimands=('ate','att'),cross_fit=False,**B),data(s,pt=.1),strata=['V'],cov=['X','V'])),
 c=('DRTMLE',lambda s:fit(DRTMLE(estimands=('ate',),n_folds=5,**B),data(s,n=600,pt=.1))),
 d=('CTMLE greedy',lambda s:fit(CTMLE(estimands=('ate',),n_folds=5,**B),data(s,n=600,pt=.1).assign(X2=lambda d:d.X**2),cov=['X','X2'])),
)
for k,(lab,b) in J.items(): cmp(lab,b,4)

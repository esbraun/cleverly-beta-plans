import hashlib, warnings
import numpy as np
import pandas as pd
from scipy.special import expit,logit
from tests.studies.x424 import TMLE,ix,lr
from cleverly.sensitivity.missingness import missingness_tilt
def sample(j,i,root):
    rng=np.random.default_rng([root,j+1,i,84,39])
    p=[.5,.5,.012,.012,.5,.012,.008,.012,.1][j]
    n=400 if j==8 else 2000
    w=rng.binomial(1,p,n)
    a=rng.binomial(1,.25 if j==8 else .5,n)
    focal=a*w==1
    r=rng.binomial(1,np.where(focal,.7 if j==8 else .002 if p==.5 else .02,.9))
    q=np.where(focal,.9,.05)
    g=-1 if j==2 else 0
    def M(x,y):
        return y*x+(1-y)*expit(logit(x)+g)
    B=M(.05,.9)
    O=B+p*.5*(M(.9,.02)-B)
    if p==.5:
        q=np.array([[.01,.30],[.05,.01]])[a,w]
        B,O=.155,.0925
    if j==8:
        q=np.array([[.08,.20],[.12,.16]])[a,w]
        B,O=.092,.1
    y=rng.binomial(1,q)
    d=pd.DataFrame(dict(W=w,A=a,R=r,Y=np.where(r,y,np.nan)))
    return d,r[focal].sum(),(r*y)[focal].sum(),B,O

def fit(j,d):
    return TMLE(outcome_learner=ix(),treatment_learner=lr(),missingness_learner=ix(),
                cross_fit=j not in (1,3,5,6),n_folds=5,simultaneous=False,random_state=71,
                estimands=("par","paf","ey0","ey_obs")).fit(d,outcome="Y",treatment="A",delta="R",
                                              covariates=["W"]).single()

if __name__=="__main__":
    for j,i in [(3,9),(0,4),(2,55),(8,1)]:
     for route in ['raw','cluster','single','complete','weighted']:
        d,*_=sample(j,i,433970121)
        if route=='complete': d=d.dropna().drop(columns='R')
        d['Z']=np.arange(len(d))//(2 if route=='cluster' else 1)
        d['wt']=np.where(np.arange(len(d))%13,1.,0.)
        with warnings.catch_warnings(record=True) as ws:
            warnings.simplefilter("always")
            f=TMLE(outcome_learner=ix(),treatment_learner=lr(),missingness_learner=ix(),
                    cross_fit=j not in (1,3,5,6),n_folds=5,simultaneous=False,random_state=71,
                    estimands=("par","paf","ey0","ey_obs")).fit(d,outcome="Y",treatment="A",delta="R" if "R" in d else None,
                    covariates=["W"],**({"id":"Z"} if route in ('cluster','single') else {"weights":"wt"} if route=="weighted" else {})).single()
            for k in ('par','paf','ey0','ey_obs'):
                x=f[k]
                print(j,route,k,float(x.psi).hex(),hashlib.sha256(x.influence_curve.tobytes()).hexdigest(),x.support.label,x.inference,[float(v).hex() for v in x.ci],flush=True)
            if j==2 and 'R' in d: print(missingness_tilt(f,[-1.],estimands=['par','paf']).to_frame().to_json(double_precision=15))
            print([w.category.__name__ for w in ws])

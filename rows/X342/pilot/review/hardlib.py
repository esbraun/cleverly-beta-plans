import sys,warnings,time; sys.path.insert(0,'.'); sys.path.insert(0,'/home/user/cleverly-beta-plans/rows/X342/pilot'); sys.dont_write_bytecode=True
import numpy as np
from joblib import Parallel,delayed
from scipy.special import expit
from t12 import L,fit
def ucl(r,J,kind):
    if kind=="u": return r.uniform(.1,.7,J),r.uniform(.2,.8,J)
    if kind=="hi": return r.beta(.4,.6,J),r.beta(.5,.5,J)
    if kind=="rare": return r.beta(1,14,J),r.beta(1,9,J)   # means 1/15, .1
MEAN={"u":(.4,.5),"hi":(.4,.5),"rare":(1/15,.1)}
def draw(cell,r):
    J,m,share,out=cell; sz=np.full(J,m) if isinstance(m,int) else r.integers(m[0],m[1]+1,J)
    c=np.repeat(np.arange(J),sz); n=c.size; w=r.normal(size=(J,2))
    if share[0]=="u": p=r.uniform(*share[1:],J)
    elif share[0]=="b": p=r.beta(share[1],share[2],J)
    elif share[0]=="conf": p=expit(share[2]+share[1]*w[:,0])
    if out=="logit":
        b=r.normal(size=J); q0=expit(-.5+1.*w[:,0]+b); q1=expit(.1+1.*w[:,0]+b)
    else: q0,q1=ucl(r,J,out)
    a=(r.random(n)<p[c]).astype(int); f=L._covariate_frame(w[c]); f["A"]=a; f["Y"]=(r.random(n)<np.where(a==1,q1[c],q0[c])).astype(float); f["cluster"]=c
    return f
z,wt=np.polynomial.hermite_e.hermegauss(80); wt=wt/wt.sum()
MEAN["logit"]=tuple(float(wt@expit(k+z*np.sqrt(2))) for k in (-.5,.1))
CELLS={"high_icc":(50,20,("u",.1,.9),"hi"),"high_icc_beta":(68,20,("b",.25,.25),"hi"),"unequal":(64,(2,18),("u",.1,.9),"u"),"unequal_hi":(64,(2,18),("u",.1,.9),"hi"),"confounded":(60,20,("conf",1.,0.),"logit"),"low_share":(100,20,("b",.35,1.4),"u"),"rare":(55,20,("u",.1,.9),"rare"),"small":(60,5,("u",.05,.95),"u")}
def one(name,s):
    warnings.simplefilter('ignore'); cell=CELLS[name]; r=np.random.default_rng([342,77,s+1])
    e0,e1=MEAN[cell[3]]; T={"ate":e1-e0,"ey1":e1,"ey0":e0,"rr":e1/e0,"or":e1/(1-e1)/(e0/(1-e0))}
    for k in range(60):
        f=draw(cell,r)
        if not L.shares_vary(f): continue
        x=fit(f)
        if x["ate"].support.row!="T12": continue
        return k+1,[(e.ci[0]<=v<=e.ci[1],np.log(e.psi/v) if q in("rr","or") else e.psi-v,e.std_error,e.support.label=="supported") for q,v in T.items() for e in [x[q]]]
    return None
MEAN["rarer"]=(1/20,1/14); _u=ucl
def ucl(r,J,kind):
    return (r.beta(1,19,J),r.beta(1,13,J)) if kind=="rarer" else _u(r,J,kind)
CELLS["rarer"]=(55,20,("u",.1,.9),"rarer"); CELLS["rare_novary"]=(55,20,("u",.1,.9),"rare")
import os
if os.environ.get("CONST"):
    from sklearn.dummy import DummyClassifier
    from cleverly.estimators import TMLE
    def fit(f,p=2,est=("ate","ey1","ey0","rr","or")):
        d=DummyClassifier(strategy="prior")
        return TMLE(outcome_learner=d,treatment_learner=DummyClassifier(strategy="prior"),cross_fit=False,simultaneous=False,random_state=0,n_jobs=1,estimands=est,reference=0).fit(f,outcome="Y",treatment="A",covariates=["W0","W1"],id="cluster").single()

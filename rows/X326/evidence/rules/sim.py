"""Store the parts of each bound end, so that any limit rule can be read later."""
import os, sys, math, warnings, numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from multiprocessing import Pool
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.sensitivity import omitted_variable as ov
from cleverly.sensitivity._limits import bound_limits
from cleverly.inference.cluster import influence_variance
# name: (c1, c0, n): intercept of each arm
LAWS={"375":(.3,-.5,2000),"37":(-2.6,-3.4,2000),"38":(-1.8,-2.6,1000),"6":(-3.8,-4.6,1000),
 "10v1":(-4.1,-6.6,1000),"25v2":(-3.2,-5.9,1000),"100v5":(-2.4,-5.5,2000),"100v20":(-2.4,-4.1,2000),"1v10":(-6.6,-4.1,1000),"hi":(4.4,2.0,1000)}
S=(.0305,.1054,.2739,.4629,.7071)
def law(w,c1,c0):
    i=.5*w[0]+.4*w[1]; return expit(.5*w[0]-.3*w[1]),expit(c1+i),expit(c0+i)
def truth(c1,c0):
    x,p=np.polynomial.hermite_e.hermegauss(80); p=p/p.sum(); u,v=np.meshgrid(x,x,indexing="ij"); o=np.outer(p,p).ravel()
    g,q1,q0=law((u.ravel(),v.ravel()),c1,c0); s2=o@(g*q1*(1-q1)+(1-g)*q0*(1-q0))
    return {"ey1":(o@q1,math.sqrt(s2*(o@(1/g)))),"ey0":(o@q0,math.sqrt(s2*(o@(1/(1-g)))))}
def one(job):
    name,seed=job; c1,c0,n=LAWS[name]; rng=np.random.default_rng([777,list(LAWS).index(name),seed]); w=rng.normal(size=(2,n)); g,q1,q0=law(w,c1,c0)
    a=rng.binomial(1,g); y=rng.binomial(1,np.where(a==1,q1,q0)).astype(float)
    f=pd.DataFrame({"W1":w[0],"W2":w[1],"A":a.astype(float),"Y":y}); L=LogisticRegression(C=np.inf,max_iter=2000); out=[]
    try:
        r=TMLE(outcome_learner=L,treatment_learner=L,cross_fit=False,simultaneous=False,estimands=("ey1","ey0"),random_state=0).fit(f,outcome="Y",treatment="A").single()
    except Exception as e: return [dict(law=name,seed=seed,name="fail",status=repr(e)[:80])]
    for k in ("ey1","ey0"):
        e=r[k]; base=dict(law=name,seed=seed,n=n,name=k,status=str(e.inference),label=e.support.label,scale=e.interval_scale,psi=e.psi,e1=y[a==1].sum(),e0=y[a==0].sum())
        try: el=ov.sensitivity_elements(r,k)
        except Exception as x: out.append({**base,"status":repr(x)[:60]}); continue
        lev=e.leverage; F=1. if lev is None or not lev.scales_variance else lev.multiplier
        o=np.asarray(e.influence_curve); u=np.asarray(el.psi_max_bias); V=lambda c: influence_variance(c,None)*F
        base.update(vo=V(o),vu=V(u),cov=(V(o+u)-V(o-u))/4,b=el.max_bias,df=bound_limits(e,level=.95,sided="one",std_error=math.sqrt(V(o))).df or np.inf)
        out.append(base)
    return out
if __name__=="__main__":
    with Pool(4) as p: rows=[r for x in p.imap_unordered(one,[(l,s) for s in range(int(sys.argv[1])) for l in LAWS],chunksize=10) for r in x]
    pd.DataFrame(rows).to_parquet("parts.parquet")

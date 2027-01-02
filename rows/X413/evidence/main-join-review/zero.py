import warnings;warnings.simplefilter("ignore")
import numpy as np,pandas as pd,re
from sklearn.linear_model import LogisticRegression as LR, LinearRegression
from cleverly.estimators.tmle import TMLE
from cleverly.longitudinal import LTMLE
import inspect
rng=np.random.default_rng(3);n=400
x=rng.normal(size=n);a=(rng.random(n)<1/(1+np.exp(-(-2.6+1.9*x)))).astype(int);y=(rng.random(n)<.05+.03*a).astype(int)
d=pd.DataFrame(dict(x=x,a=a,y=y,w=rng.uniform(.5,2,n),g=np.arange(n)//12))
m=300;z=pd.DataFrame(dict(x=rng.normal(size=m),a=rng.integers(0,2,m),y=rng.integers(0,2,m),w=0.,g=1000+np.arange(m)))
b=pd.concat([d,z],ignore_index=True)
def show(f): return {k:(round(e.psi,6),round(e.std_error,6),[(c.code,None if c.count is None else round(c.count,3),c.line,c.where,None if c.share is None else round(c.share,4)) for c in e.cautions],e.assumptions) for k,e in f.estimates.items()}
def cmp(name,fit):
    p,q=show(fit(d)),show(fit(b))
    print(name,"SAME" if p==q else "DIFF")
    if p!=q:
        for k in p:
            if p[k]!=q[k]:
                print("  ",k,p[k][:2],q[k][:2]); print("   only without",sorted(map(str,set(p[k][2])-set(q[k][2])))[:6]);print("   only with",sorted(map(str,set(q[k][2])-set(p[k][2])))[:6]); break
for cl in (None,"g"):
  for est in (("ate","ey1","ey0"),("att",),("rr",)):
    cmp(f"tmle {est} {cl}",lambda D:TMLE(estimands=est,outcome_learner=LR(C=np.inf,tol=1e-12,max_iter=5000),treatment_learner=LR(C=np.inf,tol=1e-12,max_iter=5000),cross_fit=False).fit(D,outcome="y",treatment="a",covariates=["x"],weights="w",id=cl)[None])
# longitudinal
n=300;L0=rng.normal(size=n);A1=(rng.random(n)<1/(1+np.exp(-L0*1.5))).astype(int);L1=rng.normal(size=n)+.4*A1;A2=(rng.random(n)<1/(1+np.exp(-L1*1.5))).astype(int);Y=(rng.random(n)<.08).astype(int)
d=pd.DataFrame(dict(L0=L0,A1=A1,L1=L1,A2=A2,Y=Y,w=rng.uniform(.5,2,n),g=np.arange(n)//10))
z=d.sample(200,random_state=1).copy();z["w"]=0.;z["g"]+=1000;z["Y"]=1;b=pd.concat([d,z],ignore_index=True)
for cl in (None,"g"):
    cmp(f"ltmle {cl}",lambda D:LTMLE({"always":[1,1],"never":[0,0]},pseudo_learner=LinearRegression(),outcome_learner=LR(C=np.inf,tol=1e-12,max_iter=5000),treatment_learner=LR(C=np.inf,tol=1e-12,max_iter=5000),n_folds=1,simultaneous=False).fit(D,outcome="Y",treatment=["A1","A2"],baseline=["L0"],time_varying=[[],["L1"]],weights="w",id=cl))

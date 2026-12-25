"""Stability: a floor from cluster sums against the shipped one. 1-NN outcome fit, right propensity, clusters of 20."""
from common import *
from sklearn.neighbors import KNeighborsRegressor
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE, _outcome_floor as of
from cleverly.utils import bounds as B
import dataclasses
CL=[None]; D=int(sys.argv[1]); M=int(sys.argv[2]) if len(sys.argv)>2 else 200; K=20
orig=of.resolve_outcome_floor
def clustered(spec,y,q,w,*,groups,**k):
    f=orig(spec,y,q,w,groups=groups,**k)
    if CL[0] is None or len(y)!=len(CL[0]): return f
    lo,hi=f.lower,1-f.upper
    for g in groups:
        v=np.asarray(g,float)*w
        s=np.sqrt(np.sum(np.bincount(CL[0],weights=v*(y-q))**2))
        for z,side in ((y,0),(1-y,1)):
            sq=np.sum((v*z)**2)
            if sq<=0: continue
            r=s/(v.sum()*max(1,np.log(max(np.sum(v*z)**2/sq,1))))
            if side: hi=min(hi,r)
            else: lo=min(lo,r)
    return dataclasses.replace(f,lower=max(lo,1e-12),upper=1-max(hi,1e-12))
R={}
for s in range(D):
    r=np.random.default_rng(s); c=np.repeat(np.arange(M),K); n=M*K; w=r.normal(size=n); b=r.normal(size=M)[c]
    a=r.binomial(1,ex(.6*w)); y=r.binomial(1,np.minimum(np.exp(-5.8+.6*w+.8*b-.32+.4*a),.9)).astype(float)
    d=pd.DataFrame(dict(id=c,w=w,a=a,y=y))
    from sklearn.neighbors import KNeighborsClassifier
    for tag in ("rate","cluster","1e-9"):
        CL[0]=c if tag=="cluster" else None; of.resolve_outcome_floor=clustered
        x=TMLE(outcome_learner=KNeighborsClassifier(1),treatment_learner=LogisticRegression(),n_folds=2,random_state=0,estimands=["ate","ey"],**({"alpha":1-1e-9} if tag=="1e-9" else {})).fit(d,outcome="y",treatment="a",covariates=["w"],id="id").single()
        for k in ("ate","ey[0]","ey[1]"): R.setdefault((k,tag),[]).append((x[k].psi,x.fluctuations["mean"].outcome_floor.lower))
for k,v in sorted(R.items()): v=np.array(v); print(k,"mean %.5f SD %.6f floor %.3g"%(v[:,0].mean(),v[:,0].std(),np.median(v[:,1])))
# the review's witness
exec(open("f1.py").read().split("d=witness()")[0]); d=witness(); 
for tag in ("rate","cluster"):
    CL[0]=d.id.to_numpy() if tag=="cluster" else None
    x=TMLE(outcome_learner=Known(lambda x:.5*x[:,1]),treatment_learner=half(),q_bounds=(0,1),n_folds=2,random_state=0,estimands=["ate"]).fit(d,outcome="y",treatment="a",covariates=["w"],id="id").single(); show("witness "+tag,x); info(x)

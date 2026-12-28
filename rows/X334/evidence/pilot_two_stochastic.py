"""Package fits of the cell `two_stochastic`: two known stochastic policies that differ at both nodes and give the path (1, 1) one chance.
LTMLE in sample, constant treatment model, saturated outcome regressions. rev8: plain squares in V and one sum over all groups.
one_sum: the credit factor, but the nodes added as variances. rev9: the rule of the plan. Argument: fits."""
import sys,warnings;warnings.filterwarnings("ignore");sys.path.insert(0,".")
import numpy as np,pandas as pd
from dataclasses import replace
from multiprocessing import get_context
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LinearRegression,LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.longitudinal import LTMLE,DynamicRegimen
from cleverly.interventions import Stochastic
from hidden_variance import added,group_reach,Z
N=3000;G=(.2,.3);P1=(.72,.58);P0=(.58,.72);RISK=np.array([[.56,.0007],[.0016,.22]])
pr=lambda p,a:np.where(a==1,p,1-p)
X=lambda m:make_pipeline(PolynomialFeatures(2,interaction_only=True,include_bias=False),m)
def one(i):
    rng=np.random.default_rng([334,9,i]);A=rng.binomial(1,G,(N,2));a,b=A.T;Y=rng.binomial(1,RISK[a,b]).astype(float);w=lambda p:np.outer([1-p[0],p[0]],[1-p[1],p[1]]);tr=float(((w(P1)-w(P0))*RISK).sum())
    f=pd.DataFrame(dict(W=rng.normal(size=N),L1=rng.normal(size=N),A0=a,A1=b,Y=Y));st=lambda p,nm:DynamicRegimen(nm,tuple(Stochastic(lambda h,u=u:np.tile([1-u,u],(len(h),1)),f"{nm}{k}",density_kind="known") for k,u in enumerate(p)),rule_kind="known")
    try:r=LTMLE({"one":st(P1,"one"),"zero":st(P0,"zero")},reference="zero",n_folds=1,simultaneous=False,random_state=0,outcome_learner=X(LogisticRegression(C=1e6,max_iter=1000)),pseudo_learner=X(LinearRegression()),treatment_learner=DummyClassifier()).fit(f,outcome="Y",treatment=("A0","A1"),baseline=("W",),time_varying=((),("L1",)))
    except Exception as x: return ("fail:"+type(x).__name__+str(x)[:200],)+(np.nan,)*9
    e=[v for k,v in r.estimates.items() if k.startswith("ate")][0]
    if e.components is None or not e.supplies_inference: return ("withheld",)+(np.nan,)*9
    yb=np.array([[Y[(a==x)&(b==z)].mean() for z in(0,1)] for x in(0,1)]);last=yb[a,b];res=Y-last;h=a.mean(),b.mean();gr=[]
    for l in(0,1):
        d=pr(P1[0],l)-pr(P0[0],l);F=P1 if d>0 else P0;at=a==l;H=np.where(at,abs(d)/pr(h[0],l)*pr(F[1],b)/pr(h[1],b),0);gr.append(dict(node=1,sign=np.sign(d),e=H*res,mass=np.full(N,abs(d)),g=pr(h[0],l),y=np.where(at,Y,np.nan),H=H,Q=np.full(N,yb[l]@[1-F[1],F[1]]),last=last))
        d=pr(P1[1],l)-pr(P0[1],l);m=np.minimum(pr(P1[0],a),pr(P0[0],a))/pr(h[0],a)*abs(d);at=b==l;gr.append(dict(node=2,sign=np.sign(d),e=np.where(at,m/pr(h[1],l)*res,0),mass=m,g=pr(h[1],l),y=np.where(at,Y,np.nan),Q=yb[a,l]))
    S=sum(x["e"]**2 for x in gr);t=sum(x["sign"]*x["e"] for x in gr);fa=np.minimum(1,np.divide(t**2,S,out=np.ones(N),where=S>0));R=[group_reach(**{k:v for k,v in x.items() if k not in("node","sign","e")},n=N) for x in gr]
    pa=lambda f:sum(max(0,(r/Z)**2-np.sum(f*x["e"]**2)/N**2) for r,x in zip(R,gr));b_=replace(e,components=None,skew_interval=True);c=lambda z:float(z.ci[0]<=tr<=z.ci[1]);v=[pa(1.),pa(fa),added(gr,N)]
    return e.support.label,c(e),c(b_),*[c(replace(b_,variance=e.variance+x)) for x in v],*[np.sqrt(1+x/e.variance) for x in v],(e.ci[1]-e.ci[0])/(b_.ci[1]-b_.ci[0])
if __name__=="__main__":
    with get_context("spawn").Pool(4) as p:D=pd.DataFrame(p.map(one,range(int(sys.argv[1])),chunksize=10),columns="label mover none rev8 one_sum rev9 f8 f_one_sum f9 mover_length".split())
    print(D.label.value_counts().to_dict(),D.iloc[:,1:].mean().round(4).to_dict())

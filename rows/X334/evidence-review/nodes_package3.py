"""LTMLE fits, two nodes and three treatment levels, a constant fitted treatment model: two known stochastic policies that never give level 2.
plan and credit both use the plan's reference group(); credit scales each residual by sqrt(min(1, D^2 / sum of the groups' H^2)), with D the
unit's combined weight. Laws: law numbers of nodes_search.py. Arguments: fits, "law,seed,kind" ..."""
from pathlib import Path
import sys,warnings;warnings.filterwarnings("ignore");H_=Path(__file__).resolve().parent;sys.path[:0]=[str(H_),str(H_.parent/"evidence")]
import numpy as np,pandas as pd
from dataclasses import replace
from multiprocessing import get_context
from sklearn.linear_model import LinearRegression,LogisticRegression
from sklearn.dummy import DummyClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.longitudinal import LTMLE,DynamicRegimen
from cleverly.interventions import Stochastic
from nodes_search import law
from hidden_variance import group
C2=.1 # chance of level 2 at each node
def one(a):
    key,i=a;s,seed,kind=key.split(",");n,g,p1,p0,q=law(2,int(s),int(seed),kind);rng=np.random.default_rng([98,int(s),i])
    G=np.array([[(1-u)*(1-C2),u*(1-C2),C2] for u in g]);P1=np.array([[1-u,u,0] for u in p1]);P0=np.array([[1-u,u,0] for u in p0]);risk=np.full((3,3),.05);risk[:2,:2]=np.asarray(q).reshape(2,2)
    A=np.column_stack([rng.choice(3,n,p=x) for x in G]);Y=rng.binomial(1,risk[A[:,0],A[:,1]]).astype(float);tr=float(((np.outer(P1[0],P1[1])-np.outer(P0[0],P0[1]))*risk).sum())
    f=pd.DataFrame(dict(W=rng.normal(size=n),L1=rng.normal(size=n),A0=A[:,0],A1=A[:,1],Y=Y))
    st=lambda P,nm:DynamicRegimen(nm,tuple(Stochastic(lambda h,u=u:np.tile(u,(len(h),1)),f"{nm}{k}",density_kind="known") for k,u in enumerate(P)),rule_kind="known")
    try:r=LTMLE({"one":st(P1,"one"),"zero":st(P0,"zero")},reference="zero",n_folds=1,simultaneous=False,random_state=0,outcome_learner=OUTL(),pseudo_learner=OUTL(True),treatment_learner=DummyClassifier()).fit(f,outcome="Y",treatment=("A0","A1"),baseline=("W",),time_varying=((),("L1",)))
    except Exception as x: return key,"fail:"+type(x).__name__+str(x)[:300],*[np.nan]*6
    e=[v for k,v in r.estimates.items() if k.startswith("ate")][0]
    if e.components is None or not e.supplies_inference: return key,"other:"+str(e.inference),*[np.nan]*6
    yb=np.array([[Y[(A[:,0]==x)&(A[:,1]==z)].mean() if ((A[:,0]==x)&(A[:,1]==z)).any() else .5 for z in range(3)] for x in range(3)]);last=yb[A[:,0],A[:,1]];res=Y-last;gr=[]
    g0,g1=G[0][A[:,0]],G[1][A[:,1]]
    for l in(0,1):
        d=P1[0][l]-P0[0][l]
        if abs(d)>1e-12:
            F=P1 if d>0 else P0;at=(A[:,0]==l)&(F[1][A[:,1]]>0);H=np.where(at,abs(d)/G[0][l]*F[1][A[:,1]]/g1,0);gr.append((np.full(n,abs(d)),G[0][l],at,H,H,np.full(n,yb[l]@F[1])))
        d=P1[1][l]-P0[1][l]
        if abs(d)>1e-12: m=np.minimum(P1[0],P0[0])[A[:,0]]/g0*abs(d);at=(A[:,1]==l)&(m>0);gr.append((m,G[1][l],at,None,np.where(at,m/G[1][l],0),yb[A[:,0],l]))
    D=(P1[0][A[:,0]]*P1[1][A[:,1]]-P0[0][A[:,0]]*P0[1][A[:,1]])/g0/g1;S=sum(x[4]**2 for x in gr);w=np.sqrt(np.minimum(1,np.divide(D**2,S,out=np.ones(n),where=S>0)))
    ad=lambda w:sum(group(m,gl,np.where(at,Y,np.nan),np.where(at,res*w,0),n,H,Q,last if H is not None else None) for m,gl,at,H,_,Q in gr)
    b=replace(e,components=None,skew_interval=True);c=lambda z:float(z.ci[0]<=tr<=z.ci[1])
    return key,e.support.label+("" if e.support.label=="supported" else " "+str(e.support.reason)[:260]),c(e),c(b),*[c(replace(b,variance=e.variance+ad(x))) for x in(1.,w)],e.psi-tr,float(abs(e.psi-tr)/e.std_error)
def OUTL(lin=False):
    return make_pipeline(PolynomialFeatures(2,interaction_only=True,include_bias=False),LinearRegression() if lin else LogisticRegression(C=1e6,max_iter=1000))
if __name__=="__main__":
    with get_context("spawn").Pool(4) as p:D=pd.DataFrame(p.map(one,[(k,i) for k in sys.argv[2:] for i in range(int(sys.argv[1]))],chunksize=5),columns="key label mover none plan credit err z".split())
    for k,g in D.groupby("key"): print(k,len(g),g.label.value_counts().to_dict(),g.iloc[:,2:].mean().round(4).to_dict())

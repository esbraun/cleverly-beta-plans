"""Two LTMLE regimens that part at node 1 in S and then share one node 2 policy: added variance of plan section 2 for the group of node 1.
even, heavy2, heavy2b: node 2 is stochastic, treat with chance u. late_parts: node 2 always treats, and S holds two parts with unlike chances there.
"late" reads the second set of cuts (full weight to the end), "one" only the first set."""
import sys,warnings;warnings.filterwarnings("ignore");sys.path.insert(0,".")
import numpy as np,pandas as pd
from dataclasses import replace
from multiprocessing import get_context
from sklearn.linear_model import LinearRegression
from cleverly.longitudinal import LTMLE,DynamicRegimen
from cleverly.interventions import Stochastic
from cleverly.inference import implied_correlation
from pilot_reach import LR,IX
from hidden_variance import group
#  n, share S, g1, g2, u, outside risk, S risks: (a1=1,a2=1),(a1=0,a2=1), (a2=0 either)
LAWS={"heavy2":(6000,.10,.5,.10,.99,.20,.03,.05,.10),"heavy2b":(6000,.10,.5,.10,.95,.20,.03,.05,.10),"even":(6000,.10,.10,.5,.9,.20,.03,.05,.05),"late_parts":(6000,.06,.3,0,1.,.20,.05,.05,.05)}
def rule(h): return (np.asarray(h["S"])==0).astype(float)
def one(a):
    c,i,known=a;n,ps,g1,g2,u,qo,q1,q0,ql=LAWS[c];rng=np.random.default_rng([77,list(LAWS).index(c),i]);S=rng.binomial(1,ps,n);A1=rng.binomial(1,g1,n);B=S*rng.binomial(1,.7,n);late=c=="late_parts";g2=np.where(S==0,.5,np.where(B==1,.05,.6)) if late else np.full(n,g2);A2=rng.binomial(1,g2)
    Y=rng.binomial(1,np.where(S==0,qo,np.where(late&(B==0),.4,np.where(A2==1,np.where(A1==1,q1,q0),ql)))).astype(float);f=pd.DataFrame(dict(S=S,B=B,A1=A1,A2=A2,Y=Y));f["L"]=rng.normal(size=n);tr=ps*u*(q1-q0)
    d=Stochastic(lambda h:np.tile([1-u,u],(len(h),1)),"d",density_kind="known")
    try:r=LTMLE({"always":DynamicRegimen("always",(1,d),rule_kind="known"),"adapt":DynamicRegimen("adapt",(rule,d),rule_kind="known")},reference="adapt",n_folds=1,simultaneous=False,random_state=0,outcome_learner=IX(),pseudo_learner=LinearRegression(),treatment_learner=LR()).fit(f,outcome="Y",treatment=("A1","A2"),baseline=("S","B"),time_varying=((),("L",)))
    except Exception as x: return (c,"fail "+type(x).__name__+str(x)[:150],*[np.nan]*8)
    e=[v for k,v in r.estimates.items() if k.startswith("ate")][0]
    if "[adapt" in e.name: tr=-tr
    if e.components is None or e.inference!="influence_curve": return (c,"other:"+e.inference,*[np.nan]*8)
    G1=np.where(S==1,A1[S==1].mean(),A1[S==0].mean());Q=pd.Series(Y).groupby([S+B,A1,A2]).transform("mean").to_numpy()
    G2=pd.Series(A2).groupby([S+B,A1]).transform("mean").to_numpy() if late else g2;G1=np.where(S==1,pd.Series(A1).groupby(S+B).transform("mean"),.5)
    add={"any":0.,"heavy":0.}
    for lev in(1,0):
        gl=G1 if lev else 1-G1;p2=np.where(A2==1,u,1-u);fol=(S==1)&(A1==lev)&(p2>0);H=np.where(fol,p2/np.where(A2==1,G2,1-G2)/gl,0.);y=np.where(fol,Y,np.nan);res=np.where(fol,Y-Q,0)
        at=lambda a2:pd.Series(np.where((A1==lev)&(A2==a2),Y,np.nan)).groupby(S+B).transform('mean').fillna(.5).to_numpy()
        QL=u*at(1)+(1-u)*at(0);last=np.where(A2==1,at(1),at(0))
        add["any"]+=group((S==1)*1.,gl,y,res*np.where(fol,H*gl,0),n,None,QL);add["heavy"]+=group((S==1)*1.,gl,y,res,n,H,QL,last)
    rr=implied_correlation(e._default_variance(),e.components[0].variance,e.components[1].variance);x=replace(e,components=None,skew_interval=True) if rr>.3 else e
    cv=lambda z:float(z.ci[0]<=tr<=z.ci[1])
    return c,e.support.label,cv(e),cv(x),cv(replace(x,variance=e.variance+add["any"])),cv(replace(x,variance=e.variance+add["heavy"])),float(add["heavy"]>0),rr,x.std_error,e.std_error
if __name__=="__main__":
    N=int(sys.argv[1]);C=sys.argv[2:] or list(LAWS)
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame(P.map(one,[(c,i,0) for c in C for i in range(N)],chunksize=10),columns="c label mover none one late added r new_se se".split())
    for c,g in D.groupby("c",sort=False):
        print(c,len(g),g.label.value_counts().to_dict(),"r %.3f"%g.r.median(),g[["mover","none","one","late","added"]].mean().round(3).to_dict())

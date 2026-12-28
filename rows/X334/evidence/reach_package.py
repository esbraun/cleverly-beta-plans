"""Package fits of single laws of reach.py, given as "(seed,law)", or of the named laws below, with a fitted saturated mechanism.
static: the library's own static contrast, treated against untreated, fitted on the rows where the policies differ (first 200 fits)."""
import sys,warnings;warnings.filterwarnings("ignore");sys.path.insert(0,".")
import numpy as np,pandas as pd
from dataclasses import replace
from multiprocessing import get_context
from cleverly.estimators import TMLE
from cleverly.interventions import Static,Stochastic
from cleverly.inference import implied_correlation
from pilot_reach import LR
from hidden_variance import group
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
IX=lambda:make_pipeline(PolynomialFeatures(2,interaction_only=True),LogisticRegression(C=1e6,max_iter=1000))
from reach import law
C3=["S1","S2","S3"]
def mk(p):
    def d(W): g=lambda c:np.asarray(W[c]) if c in W else np.zeros(len(W));x=np.asarray(p)[(g("S1")+2*g("S2")+3*g("S3")).astype(int)];return np.column_stack([1-x,x])
    return d
O=np.ones(4);W3=lambda a,b:np.array([1-a-b,a,b,0.]);P0=np.array([1,0,0,1.])
OWN={"v1":(6000,W3(.02,.02),np.array([.1,.5,.05,.5]),[(.2,.2),(.3,.3),(.1,.1),(.1,.1)],O,P0),
"v2":(6000,W3(.01,.02),np.array([.1,.5,.05,.5]),[(.2,.2),(.3,.3),(.2,.1),(.1,.1)],O,P0),
"v3":(6000,W3(.005,.05),np.array([.1,.5,.05,.5]),[(.2,.2),(.8,.8),(.05,.05),(.1,.1)],O,P0),
"v4":(20000,W3(.01,.02),np.array([.1,.5,.05,.5]),[(.2,.2),(.3,.3),(.05,.05),(.1,.1)],O,P0),
"v5":(6000,W3(.01,.10),np.array([.1,.5,.1,.5]),[(.2,.2),(.5,.5),(.05,.03),(.1,.1)],O,P0),
"u4":(20000,W3(.01,.01),np.array([.3,.5,.05,.5]),[(.2,.2),(.3,.3),(.1,.1),(.1,.1)],O,P0),
"hidden":(6000,np.array([.9,.1,0,0]),np.full(4,.1),[(.2,.2),(.05,.03),(.1,.1),(.1,.1)],np.ones(4),np.array([1,0,1,1.]))}
def one(a):
    key,i=a
    if key in OWN: n,w,g,q,p1,p0=OWN[key]
    else: _,n,w,g,q,p1,p0,_,_=law(key[1],10,key[0])
    rng=np.random.default_rng([5,i,hash(str(key))%1 if 0 else sum(map(ord,str(key)))]);k=rng.choice(4,n,p=w/w.sum());A=rng.binomial(1,g[k]);qa=np.array(q);Y=rng.binomial(1,qa[k,A]).astype(float)
    f=pd.DataFrame(dict(Y=Y,A=A,S1=k==1,S2=k==2,S3=k==3)).astype(float);f["A"]=A;tr=float(np.sum(w/w.sum()*(p1-p0)*(qa[:,1]-qa[:,0])))
    cv=[c for c in C3 if f[c].any()]
    def D(name,p): return Stochastic(mk(p),name=name,density_kind="known")
    f0=f.copy()
    try:r=TMLE(outcome_learner=IX(),treatment_learner=LR(),cross_fit=False,simultaneous=False,estimands=None,random_state=0,interventions=[Static(1) if np.all(p1==1) else D("one",p1),D("st",p0)]).fit(f,outcome="Y",treatment="A",covariates=cv).single()
    except Exception as x: return (str(key),"fail:"+type(x).__name__+str(x)[:100],*[np.nan]*5,"",np.nan)
    e=[v for kk,v in r.estimates.items() if kk.startswith("ate")][0]
    if "[st" in e.name: tr=-tr
    gap=(p1-p0)[k];gh=pd.Series(A).groupby(k).transform("mean").to_numpy();lb=5/(np.sqrt(n)*np.log(n));gh=np.clip(gh,lb,1-lb);Q=pd.Series(Y).groupby([k,A]).transform("mean").to_numpy();res=Y-Q
    ad=sum(group(np.maximum(sg*(gap if lv else -gap),0),gl,np.where(A==lv,Y,np.nan),np.where(A==lv,res,0),n,None,pd.Series(np.where(A==lv,Y,np.nan)).groupby(k).transform('mean').fillna(.5).to_numpy()) for lv,gl in((1,gh),(0,1-gh)) for sg in(-1,1))
    sl,sc="",np.nan
    if i<200:
        keep=np.abs(gap)>1e-9;fs=f[keep].reset_index(drop=True);cs=[c for c in C3 if fs[c].nunique()>1]
        if not cs: fs["c"]=rng.normal(size=len(fs));cs=["c"]
        ww=w*(np.abs(p1-p0)>1e-9);ts=float(np.sum(ww/ww.sum()*(qa[:,1]-qa[:,0])))
        try:
            z=TMLE(outcome_learner=IX(),treatment_learner=LR(),cross_fit=False,simultaneous=False,random_state=0).fit(fs,outcome="Y",treatment="A",covariates=cs).single()["ate"];sl=z.support.label+("" if z.supplies_inference else ":"+str(z.inference))
            sc=float(z.ci[0]<=ts<=z.ci[1]) if z.supplies_inference else np.nan
        except Exception as x: sl="fail"
    if e.components is None or not e.supplies_inference: return (str(key),"other:"+str(e.inference),*[np.nan]*5,sl,sc)
    rr=implied_correlation(e._default_variance(),e.components[0].variance,e.components[1].variance);x=e
    b=replace(e,components=None,skew_interval=True) if rr>.3 else e
    c=lambda z:float(z.ci[0]<=tr<=z.ci[1]);X=replace(b,variance=e.variance+ad) if rr>.3 else e;L=lambda z:z.ci[1]-z.ci[0]
    return str(key),e.support.label,c(e),c(b),c(X),L(X)/L(b),rr,sl,sc
if __name__=="__main__":
    N=int(sys.argv[1]);K=[eval(x) if x[0]=="(" else x for x in sys.argv[2:]]
    with get_context("spawn").Pool(4) as P:D_=pd.DataFrame(P.map(one,[(c,i) for c in K for i in range(N)],chunksize=10),columns="c label mover none added length r sl sc".split())
    for c,g in D_.groupby("c",sort=False):
        print(c,len(g),g.label.value_counts().to_dict(),g[["mover","none","added","length"]].astype(float).mean().round(3).to_dict(),"r %.3f"%g.r.median(),"| static:",g.sl[g.sl!=""].value_counts().to_dict(),"%.3f"%g.sc.mean())
        gg=g[g.label=="supported"];
        if 0<len(gg)<len(g): print("   supported only:",gg[["mover","none","added"]].astype(float).mean().round(3).to_dict())

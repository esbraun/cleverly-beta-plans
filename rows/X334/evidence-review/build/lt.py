import numpy as np, pandas as pd, warnings
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.longitudinal import LTMLE, DynamicRegimen
from cleverly.interventions import Stochastic
from ref import added
def run(seed,kind,cens,wt,cf,n=1500):
    r=np.random.default_rng(seed); X=r.binomial(1,.3,n)
    ga=r.uniform(.04,.8,2); A=r.binomial(1,ga[X]); lp=r.uniform(.2,.8,(2,2)); Z=r.binomial(1,lp[X,A])
    C1=r.binomial(1,np.where(A==1,.85,.95),n) if cens else np.ones(n,int)
    gb=r.uniform(.05,.8,(2,2)); B=r.binomial(1,gb[Z,A])*1.
    C2=r.binomial(1,.9,n)*C1 if cens else np.ones(n,int)
    ry=np.exp(r.uniform(np.log(.004),np.log(.6),(2,2,2,2))); Y=r.binomial(1,ry[X,A,Z,B.astype(int)])*1.
    Zf=Z*1.
    if cens:
        Zf=np.where(C1==1,Zf,np.nan);B=np.where(C1==1,B,np.nan);Y=np.where(C2==1,Y,np.nan)
    f=pd.DataFrame(dict(X=X,A=A,Z=Zf,B=B,Y=Y))
    if cens: f["C1"]=C1; f["C2"]=C2
    if wt: f["w"]=r.uniform(.3,2,n)
    p=r.uniform(.05,.95,4)
    S=lambda q,nm:Stochastic(lambda h:np.tile([1-q,q],(len(h),1)),nm,density_kind="known")
    plans={"static":{"a":(1,1),"b":(1,0)},"far":{"a":(1,1),"b":(0,1)},
      "rule":{"a":DynamicRegimen("a",(1,lambda h:np.asarray(h["Z"])*1.),rule_kind="known"),"b":(1,1)},
      "one":{"a":DynamicRegimen("a",(S(p[0],"s0"),1),rule_kind="known"),"b":(1,1)},
      "two":{"a":DynamicRegimen("a",(S(p[0],"s0"),S(p[1],"s1")),rule_kind="known"),"b":DynamicRegimen("b",(S(p[2],"s2"),S(p[3],"s3")),rule_kind="known")}}[kind]
    zz=np.nan_to_num(Zf)
    c=lambda q:np.column_stack((np.full(n,1-q),np.full(n,1.*q))) if np.isscalar(q) else np.column_stack((1-q,q))
    P={"static":([1.,1.],[1.,0.]),"far":([1.,1.],[0.,1.]),"rule":([1.,zz],[1.,1.]),"one":([p[0],1.],[1.,1.]),"two":([p[0],p[1]],[p[2],p[3]])}[kind]
    lr=make_pipeline(PolynomialFeatures(3,interaction_only=True),LogisticRegression(C=20,max_iter=800))
    lm=make_pipeline(PolynomialFeatures(3,interaction_only=True),LinearRegression())
    kw={}
    if cens: kw["censoring_learner"]=lr
    R=LTMLE(plans,reference="b",n_folds=3 if cf else 1,simultaneous=False,random_state=0,outcome_learner=lr,pseudo_learner=lm,treatment_learner=lr,**kw).fit(
       f,outcome="Y",treatment=("A","B"),baseline=("X",),time_varying=((),("Z",)),**(dict(censoring=("C1","C2")) if cens else {}),**({"weights":"w"} if wt else {}))
    e=[e for e in R.estimates.values() if e.components][0]
    r1,r0=(q._record for q in e.components)
    M=R.repeats[0].mechanism
    act=[np.ones(n,bool),C1==1]
    a=[A,np.nan_to_num(B).astype(int)]
    lo,hi=R.g_bounds if hasattr(R,"g_bounds") else (None,None)
    w=f["w"].to_numpy() if wt else np.ones(n); w=w/w.mean()
    g=[M.treatment_observed[k] for k in(0,1)]; ce=[M.censoring_observed[k] if cens else np.ones(n) for k in(0,1)]
    # denominators recomputed from the mechanism and the fit's own cumulative bound
    bd=BD[0]
    pre=np.ones(n);prev=np.ones(n);gbd=[];ob=([],[]);orr=([],[]);omit=([],[])
    for k in(0,1):
        raw=g[k]*ce[k][:,None]
        gbd.append(np.clip(pre[:,None]*raw,*bd)/prev[:,None])
        for j,(lab,st) in enumerate((("a",kind in("two",) or(kind=="one" and k==0)),("b",kind=="two"))):
            om=bool(cens and st); omit[j].append(om)
            o=g[k] if (om or not cens) else g[k]*M.censoring[k][lab][:,None]
            orr[j].append(o); ob[j].append(np.clip(pre[:,None]*o,*bd)/prev[:,None])
        pre=pre*raw[np.arange(n),a[k]]; prev=np.clip(pre,*bd)
    fits=R.repeats[0]
    Q=[list(r1.predictions),list(r0.predictions)]; Rr=[[np.asarray(x) for x in r1.residuals],[np.asarray(x) for x in r0.residuals]]
    v,t,_=added([c(q) for q in P[0]],[c(q) for q in P[1]],a,gbd,None,ob,orr,Y,Q[0],Q[1],Rr[0],Rr[1],w,act,e.alpha,omit)
    return v,e
BD=[None]
import cleverly.longitudinal.estimator as E
_o=E._regimen_record
def cap(data,fit,scaler,mechanism,bounds,*x,**k): BD[0]=bounds; return _o(data,fit,scaler,mechanism,bounds,*x,**k)
E._regimen_record=cap
def job(x):
    try: v,e=run(*x)
    except Exception as ex:
        import traceback; return("ERR",x,traceback.format_exc()[-300:])
    exp=v if e.interval_scale=="skew_t" else 0
    return("ok" if np.isclose(exp,e._added,rtol=1e-7,atol=1e-15) else "DIFF",x,v,e._added,e.variance,e.interval_scale,e.support.label)
if __name__=="__main__":
    import itertools,multiprocessing as mp,collections
    J=[(s,k,c,w,cf) for k in("static","far","rule","one","two") for c,w,cf in itertools.product((0,1),(0,1),(0,1)) for s in range(4)]
    with mp.Pool(4) as p:o=p.map(job,J,chunksize=2)
    print(collections.Counter(x[0] for x in o),"positive",sum(x[0]!="ERR" and x[3]>0 for x in o))
    for x in [x for x in o if x[0]!="ok"][:8]:print(x)

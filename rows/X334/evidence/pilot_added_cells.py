"""Package fits of the two cells rev 2 adds, and of the sparse law that must take the experimental label."""
import sys,warnings;warnings.filterwarnings("ignore");sys.path.insert(0,".")
import numpy as np,pandas as pd
from dataclasses import replace
from multiprocessing import get_context
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from scipy import stats
from cleverly.estimators import TMLE
from cleverly.interventions import Static,Rule,Incremental
from cleverly.inference import implied_correlation
Z=1.959963984540054;K=2*Z*Z+1
LR=lambda:LogisticRegression(C=1e6,max_iter=500)
PAIR={"subset_pair":(1000,.10,.5,.20,.15,.10),"sparse_pair":(1000,.05,.3,.20,.10,.05)}
def rule(W): return (np.asarray(W["S"])==0).astype(float)
def one(a):
    c,i=a;rng=np.random.default_rng([334,["thin_tilt","subset_pair","sparse_pair"].index(c),i])
    if c=="thin_tilt":
        n,g,p1,p0,od=4000,.05,.07,.021,1.25;W=rng.normal(size=n);A=rng.binomial(1,g,n);f=pd.DataFrame(dict(Y=rng.binomial(1,np.where(A==1,p1,p0)),A=A,W=W,g0=1-g,g1=g))
        tr=(od*g/(od*g+1-g)-g)*(p1-p0);kw=dict(incremental=[Incremental(1.0),Incremental(od)]);cov=["W"];fk=dict(treatment_probabilities={0:"g0",1:"g1"});q=LR()
    else:
        n,pw,g,qo,q1,q0=PAIR[c];S=rng.binomial(1,pw,n);A=rng.binomial(1,g,n);f=pd.DataFrame(dict(Y=rng.binomial(1,np.where(S==1,np.where(A==1,q1,q0),qo)),A=A,S=S))
        tr=pw*(q1-q0);kw=dict(interventions=[Static(1),Rule(rule,name="rule",rule_kind="known")]);cov=["S"];fk={};q=make_pipeline(PolynomialFeatures(2,interaction_only=True),LR())
    try: r=TMLE(outcome_learner=q,treatment_learner=LR(),cross_fit=False,simultaneous=False,estimands=None,random_state=0,**kw).fit(f,outcome="Y",treatment="A",covariates=cov,**fk).single()
    except Exception as ex: return c,"fail:"+type(ex).__name__,*[True]*8,np.nan,np.nan,np.nan
    e=[v for k,v in r.estimates.items() if k.startswith("ate")][0]
    if "[rule" in e.name: tr=-tr
    if e.inference!="influence_curve" or e.components is None or e.interval_scale!="mover": return c,"shown:"+e.interval_scale+":"+e.inference,*[True]*8,np.nan,np.nan,np.nan
    rr=implied_correlation(e._default_variance(),e.components[0].variance,e.components[1].variance)
    x=replace(e,components=None,skew_interval=True) if rr>.3 else e
    l,h=x.ci;m1,m2=e.ci;s=e.std_error;t=stats.t.ppf(.975,max(e.small_sample_df,5));ac=e.acceleration
    fl,fh=e.psi-s*max(t,t+ac*K),e.psi+s*max(t,t-ac*K)
    return c,e.support.label,l>tr,h<tr,m1>tr,m2<tr,e.psi-Z*s>tr,e.psi+Z*s<tr,fl>tr,fh<tr,rr,e.small_sample_df,(h-l)/(2*Z*s)
if __name__=="__main__":
    from size import chances
    J=[(c,i) for c in ("thin_tilt","subset_pair","sparse_pair") for i in range(int(sys.argv[1]) if c!="sparse_pair" else 1000)]
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame(P.map(one,J,chunksize=20),columns="c label nl nh ml mh wl wh fl fh r df len".split())
    for c,g in D.groupby("c",sort=False):
        print(c,len(g),g.label.value_counts().to_dict(),"r",g.r.quantile([.01,.5,.99]).round(3).tolist(),"df",g.df.quantile([.1,.5,.9]).round(1).tolist(),"df<20: %.3f"%(g.df<20).mean(),"len %.3f"%g.len.mean())
        for k,n in dict(n="new",m="MOVER",w="wald",f="sign flipped").items():
            a,b=g[k+"l"].mean(),g[k+"h"].mean();v=chances(a,b);print("   %-12s cov %.4f below %.4f above %.4f | coverage leg passes %.4f, cell passes >= %.4f, a tail fails %.4f"%(n,v[0],a,b,v[1],max(v[2],0),v[3]))

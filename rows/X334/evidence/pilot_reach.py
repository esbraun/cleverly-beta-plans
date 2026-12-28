"""Package fits of the second rule with the added variance of plan section 2 (known truth, one line per law)."""
import sys,warnings;warnings.filterwarnings("ignore");sys.path.insert(0,".")
import numpy as np,pandas as pd
from dataclasses import replace
from multiprocessing import get_context
from sklearn.linear_model import LogisticRegression,LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.estimators import TMLE
from cleverly.interventions import Static,Rule,Stochastic,Incremental
from cleverly.inference import implied_correlation
from hidden_variance import group
from cleverly.longitudinal import LTMLE,DynamicRegimen
Z=1.959963984540054
LR=lambda:LogisticRegression(C=1e6,max_iter=500)
IX=lambda:make_pipeline(PolynomialFeatures(2,interaction_only=True),LR())
#      rows, share of S, treated, risk outside S, risks in S treated and untreated, fits
LAWS={"subset_pair":(1000,.10,.5,.20,.15,.10,4000),"hidden_side":(6000,.10,.10,.20,.03,.05,4000),"empty_side":(6000,.008,.05,.20,.40,.10,4000),"two_ways":(2000,.4,.5,.1,.13,.1,4000),"graded_pair":(6000,.10,.10,.20,.03,.05,4000),
"small_known":(6000,.0167,.05,.20,.50,.20,1000),"small_fitted":(6000,.0167,.05,.20,.50,.20,1000),"smooth_tilt":(2000,0,0,0,.075,.05,1000),"tilt_steep":(6000,.10,.10,.20,.03,.05,1000),"node_two":(6000,.10,.10,.20,.03,.05,1000),"node_one":(6000,.008,.05,.20,.40,.10,1000),"two_parts":(6000,.03,0,.20,.10,.20,4000),"low_corr":(4000,.20,.05,.10,.40,.01,4000)}
def rule(W): return (np.asarray(W["S"])==0).astype(float)
def r1(W): return (np.asarray(W["X"])<.4).astype(float)
def r2(W): return (np.asarray(W["X"])>.98).astype(float)
def d99(W): p=np.where(np.asarray(W["S"])==1,0.,.99);return np.column_stack([1-p,p])
def one(a):
    c,i=a;n,pw,g,qo,q1,q0,_=LAWS[c];rng=np.random.default_rng([3345,list(LAWS).index(c),i]);S=rng.binomial(1,pw,n);lb=5/(np.sqrt(n)*np.log(n));kw=dict(estimands=None);fk={};cov=["S"];q=IX();ref="[rule";prior=np.ones(n)
    gt=np.full(n,g) if g else None
    B=S*rng.binomial(1,2/3,n) if c=="two_parts" else 0*S
    if c=="two_parts": gt=np.where(S==0,.1,np.where(B==1,.05,.5))
    if c=="tilt_steep": gt=np.where(S==1,g,.95)
    X=rng.uniform(size=n);V=rng.normal(size=n)
    if c=="smooth_tilt": gt=1/(1+np.exp(-V))
    A=rng.binomial(1,gt);risk=np.where(S==1,np.where(A==1,q1,q0),qo)
    if c in("two_ways","smooth_tilt"): risk=np.where(A==1,q1,q0)
    if c=="two_parts": risk=np.where((S==1)&(B==0),.3,risk)
    if c=="low_corr": risk=np.where((S==0)&(A==1),.01,risk)
    Y=rng.binomial(1,risk).astype(float);f=pd.DataFrame(dict(Y=Y,A=A,S=S,B=B,X=X,V=V));tr=.02*(q1-q0) if c=="two_parts" else pw*(q1-q0);one_=np.ones(n)
    if c.startswith("node"):
        A2=rng.binomial(1,.5,n);W=rng.normal(size=n);last=c=="node_two"
        f=pd.DataFrame(dict(S=S,W=W,A1=A2 if last else A,A2=A if last else A2,Y=Y))
        plan=DynamicRegimen("adapt",(1,rule) if last else (rule,1),rule_kind="known");kw2=dict(baseline=("W",),time_varying=((),("S",))) if last else dict(baseline=("S",),time_varying=((),("W",)))
        r=LTMLE({"always":(1,1),"adapt":plan},reference="adapt",n_folds=1,simultaneous=False,random_state=0,outcome_learner=IX(),pseudo_learner=LinearRegression(),treatment_learner=LR()).fit(f,outcome="Y",treatment=("A1","A2"),**kw2);ref="[adapt"
        at=(S==1)&(A2==1) if last else S==1;gap=at/(.5 if last else 1.);m=at.any() and A[at].mean();gh=np.full(n,np.clip(m,lb,1-lb));seen=(A2==1)
    else:
        seen=np.ones(n,bool)
        if c=="two_ways": kw["interventions"]=[Rule(r1,name="one",rule_kind="known"),Rule(r2,name="two",rule_kind="known")];cov=["X"];q=LR();gap=r1(f)-r2(f);tr=.38*.03;ref="[two";gh=LR().fit(X[:,None],A).predict_proba(X[:,None])[:,1]
        elif c=="smooth_tilt": kw["incremental"]=[Incremental(1.0),Incremental(2.0)];cov=["V"];q=LR();t=LR().fit(V[:,None],A);gh=t.predict_proba(V[:,None])[:,1];gap=2*gh/(2*gh+1-gh)-gh;x=np.linspace(-8,8,4001);u=np.exp(-x*x/2);v=1/(1+np.exp(-x));tr=np.sum(u*(2*v/(1+v)-v))/u.sum()*(q1-q0);ref="none"
        else:
            gh=pd.Series(A).groupby(S+B).transform('mean').to_numpy();cov=['S','B'] if c=='two_parts' else cov;gh=np.clip(gh,lb,1-lb)
            if c=="small_known": gh=np.full(n,g);f["g0"]=1-g;f["g1"]=g;fk=dict(treatment_probabilities={0:"g0",1:"g1"})
            if c=="graded_pair": kw["interventions"]=[Static(1),Stochastic(d99,name="st",density_kind="known")];gap=np.where(S==1,1.,.01);ref="[st";tr=pw*(q1-q0)+(1-pw)*0
            elif c=="tilt_steep": kw["incremental"]=[Incremental(1.0),Incremental(10.)];gap=10*gh/(10*gh+1-gh)-gh;ref="none";tr=pw*(10*g/(10*g+1-g)-g)*(q1-q0)
            elif c=="low_corr": kw["interventions"]=[Rule(rule,name="rule",rule_kind="known"),Stochastic(lambda W:np.tile([1-g,g],(len(W),1)),name="course",density_kind="known")];gap=np.where(S==1,0.,1.)-g;ref="[course";tr=.8*.95*(.01-.10)-.2*.05*(.40-.01)
            else: kw["interventions"]=[Static(1),Rule(rule,name="rule",rule_kind="known")];gap=(S==1).astype(float)
        r=TMLE(outcome_learner=q,treatment_learner=LR(),cross_fit=False,simultaneous=False,random_state=0,**kw).fit(f,outcome="Y",treatment="A",covariates=cov,**fk).single()
    e=[v for k,v in r.estimates.items() if k.startswith("ate")][0]
    if ref in e.name: tr=-tr
    if e.inference!="influence_curve" or e.components is None: return c,"other "+e.inference,*[np.nan]*10
    X_=dict(two_ways=lambda:X[:,None],smooth_tilt=lambda:V[:,None]).get(c,lambda:S[:,None])();b=seen;Q=np.zeros(n);Z_=np.column_stack([A,X_])
    if c in("two_ways","smooth_tilt"): Q=LR().fit(Z_,Y).predict_proba(Z_)[:,1]
    else: Q=pd.Series(np.where(b,Y,np.nan)).groupby([A,S+B]).transform("mean").fillna(0).to_numpy()
    
    if c in("two_ways","smooth_tilt"): qm=LR().fit(Z_,Y);QL=lambda lev:qm.predict_proba(np.column_stack([np.full(n,lev),X_]))[:,1]
    else: QL=lambda lev:pd.Series(np.where((A==lev)&seen,Y,np.nan)).groupby(S+B).transform("mean").fillna(.5).to_numpy()
    late=c=="node_one";add=0.
    for lev,gl in((1,gh),(0,1-gh)):
        for s in(-1,1):
            mass=np.maximum(s*(gap if lev else -gap)*np.ones(n),0);fol=(A==lev)&seen;add+=group(mass,gl,np.where(fol,Y,np.nan),np.where(fol,Y-Q,0),n,np.where(fol,mass/gl/.5,0) if late else None,QL(lev),QL(lev) if late else None)
    rr=implied_correlation(e._default_variance(),e.components[0].variance,e.components[1].variance);x=y=e
    if rr>.3 or c=="low_corr": x=replace(e,components=None,skew_interval=True);y=replace(x,variance=e.variance+add)
    M=lambda z:(float(z.ci[0]>tr),float(z.ci[1]<tr))
    return c,e.support.label,*M(e),*M(x),*M(y),rr,y.std_error/e.std_error,(y.ci[1]-y.ci[0])/(x.ci[1]-x.ci[0]),(e.ci[1]-e.ci[0])/(x.ci[1]-x.ci[0])
if __name__=="__main__":
    C=sys.argv[1:] or list(LAWS)
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame(P.map(one,[(c,i) for c in C for i in range(LAWS[c][-1])],chunksize=20),columns="c label ml mh nl nh al ah r se len mlen".split())
    for c,g in D.groupby("c",sort=False):
        cov=lambda d,a:1-d[a+"l"].mean()-d[a+"h"].mean();b=g[(g.nl+g.nh)>0]
        print("%-12s %d %s r %.3f | MOVER %.4f nothing added %.4f added %.4f (below %.4f above %.4f) | mean length over nothing added: %.4f (95%% %.2f), MOVER %.3f | SE factor median %.3f"%(c,len(g),g.label.value_counts().to_dict(),g.r.median(),cov(g,"m"),cov(g,"n"),cov(g,"a"),g.al.mean(),g.ah.mean(),g.len.mean(),g.len.quantile(.95),g.mlen.mean(),g.se.median()))

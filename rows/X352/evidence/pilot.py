"""Package fits: the ratio of two policies under today's interval and under the repair (rules named as in search.py)."""
import sys,warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from pathlib import Path
sys.path[:0]=[str(Path(__file__).parents[2]/"X334/evidence")]
from hidden_variance import group
from ratio_hidden import hidden
from dataclasses import replace
from multiprocessing import get_context
from scipy import stats
from sklearn.linear_model import LogisticRegression,LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.estimators import TMLE
from cleverly.interventions import Static,Rule,Incremental,Stochastic
from cleverly.longitudinal import LTMLE,DynamicRegimen
import cleverly.inference.influence as _i
REC=hasattr(_i,'hidden_variance')  # X334's build
Z=stats.norm.ppf(.975);K=2*Z*Z+1
LR=lambda:LogisticRegression(C=1e6,max_iter=500)
IX=lambda:make_pipeline(PolynomialFeatures(2,interaction_only=True),LR())
#        rows, share of S, treated, risk outside S untreated and treated, risks in S untreated and treated, fits
LAWS={"skewed":(4000,.05,.1,(.2,.2),(.05,.2),4000),"skewed_or":(4000,.05,.1,(.2,.2),(.05,.2),4000),"hidden_side":(4000,.05,.1,(.2,.2),(.1,.1),4000),"empty_side":(4000,.01,.1,(.2,.2),(.1,.4),2000),
 "shared_rare":(3000,.106,.1,(.0254,.0072),(.0527,.8737),4000),"two_parts":(6000,.03,.1,(.2,.2),None,4000),"natural":(3000,.3,.9,(.0124,.0172),(.0106,.2774),4000),"tilt":(4000,0.,.5,(.0045,.045),(.0045,.045),4000),"large":(4000,.3,.5,(.2,.2),(.1,.2),4000),"two_ways":(2000,.4,.5,(.1,.13),(.1,.13),4000),"regimens":(4000,.10,.3,(.2,.2),(.1,.03),4000)}
def rule(W): return (np.asarray(W["S"])==0).astype(float)
def adapt(h): return (np.asarray(h["S"])==0).astype(float)
def r1(W): return (np.asarray(W["X"])<.4).astype(float)
def r2(W): return (np.asarray(W["X"])>.98).astype(float)
def one(a):
    c,i=a;n,pw,g,qo,qs,_=LAWS[c];rng=np.random.default_rng([352,list(LAWS).index(c),i]);S=rng.binomial(1,pw,n);A=rng.binomial(1,g,n);qs=qs or (0,0);q=np.where(S==1,np.where(A==1,qs[1],qs[0]),np.where(A==1,qo[1],qo[0]))
    if c=="two_parts":  # a part of 1% with chance .5 and risk .3, and a part of 2% with chance .05 and risks .2 untreated and .1 treated
        S2=S*rng.binomial(1,2/3,n);A=np.where(S==0,A,rng.binomial(1,np.where(S2==1,.05,.5)));q=np.where(S==0,.2,np.where(S2==0,.3,np.where(A==1,.1,.2)))
    else: S2=0*S
    X=rng.uniform(size=n);Y=rng.binomial(1,q);f=pd.DataFrame(dict(Y=Y,A=A,S=S,S2=S2,X=X));kw=dict(treatment_learner=LR(),cross_fit=False,simultaneous=False,estimands=None,random_state=0);base=np.zeros(n);earlier=1.
    pred=None;kind="or" if c.endswith("_or") else "rr";mean=lambda p,s:p*(qs if s else qo)[1]+(1-p)*(qs if s else qo)[0];pop=lambda po,ps:(1-pw)*mean(po,0)+pw*mean(ps,1)
    gh=pd.Series(A).groupby(S+S2).transform("mean").to_numpy(float)
    if c=="tilt":
        f["g1"]=.5;f["g0"]=.5;r=TMLE(outcome_learner=LR(),**kw,incremental=[Incremental(1.),Incremental(2.)]).fit(f,outcome="Y",treatment="A",covariates=["X"],treatment_probabilities={0:"g0",1:"g1"}).single();d=(np.full(n,2/3),np.full(n,.5));nm=("ey_ipsi[odds x2]","ey_ipsi[natural course]");t=(pop(2/3,2/3),pop(.5,.5));gh=np.full(n,.5)
    elif c=="two_ways":
        r=TMLE(outcome_learner=LR(),**kw,interventions=[Rule(r1,name="one",rule_kind="known"),Rule(r2,name="two",rule_kind="known")]).fit(f,outcome="Y",treatment="A",covariates=["X"]).single();d=(r1(f),r2(f));nm=("ey_regime[one]","ey_regime[two]");t=(pop(.4,.4),pop(.02,.02));gh=np.full(n,A.mean())
    elif c=="natural":
        # "treat all except in S" against the natural course
        chance=lambda W:np.tile([1-g,g],(len(W),1))
        r=TMLE(outcome_learner=IX(),**kw,interventions=[Rule(rule,name="rule",rule_kind="known"),Stochastic(chance,name="course",density_kind="known")]).fit(f,outcome="Y",treatment="A",covariates=["S"]).single();d=(1.-S,np.full(n,g));nm=("ey_regime[rule]","ey_regime[course]");t=(pop(1,0),pop(g,g))
    elif c=="regimens":
        W=rng.normal(size=n);A1=rng.binomial(1,.5,n);f=pd.DataFrame(dict(W=W,A1=A1,S=S,A2=A,Y=Y));earlier=np.where(A1==1,2.,0.);rr=(A1==1);gh=np.where(S==1,A[rr&(S==1)].mean() if (rr&(S==1)).any() else g,A[rr&(S==0)].mean())
        r=LTMLE({"always":(1,1),"adapt":DynamicRegimen("adapt",(1,adapt),rule_kind="known")},reference="always",n_folds=1,simultaneous=False,random_state=0,outcome_learner=IX(),pseudo_learner=LinearRegression(),treatment_learner=LR()).fit(f,outcome="Y",treatment=("A1","A2"),baseline=("W",),time_varying=((),("S",)))
        d=(1.-S,np.ones(n));nm=[next(k for k in r.estimates if k.startswith("ey") and x in k) for x in("adapt","always")];t=(pop(1,0),pop(1,1))
    else:
        r=TMLE(outcome_learner=IX(),**kw,interventions=[Static(1),Rule(rule,name="rule",rule_kind="known")]).fit(f,outcome="Y",treatment="A",covariates=["S","S2"] if c=="two_parts" else ["S"]).single();d=(1.-S,np.ones(n));nm=("ey_regime[rule]","ey_regime[always 1]");t=(pop(1,0),pop(1,1)) if c!="two_parts" else (.97*.2+.01*.3+.02*.2,.97*.2+.01*.3+.02*.1)
    e1,e0=(r.estimates[k] for k in nm)
    # the initial outcome prediction of every row at each level, from the same learner and columns as the fit
    cols={"tilt":["X"],"two_ways":["X"],"two_parts":["S","S2"],"regimens":["W","A1","S"]}.get(c,["S"]);tn="A2" if c=="regimens" else "A";mod=(LR() if c in("tilt","two_ways") else IX()).fit(f[[tn]+cols].to_numpy(float),Y);pred=[mod.predict_proba(np.column_stack([np.full(n,float(a)),f[cols].to_numpy(float)]))[:,1] for a in(0,1)]
    s=(lambda p:p*(1-p)) if kind=="or" else (lambda p:p);link=(lambda p:np.log(p/(1-p))) if kind=="or" else np.log
    e=r.ratio(*nm,kind=kind);lab=e.support.label+("" if e.supplies_inference else " withheld")
    p1,p0=e1.psi,e0.psi;I=np.asarray(e1.influence_curve)/s(p1)-np.asarray(e0.influence_curve)/s(p0);est=link(p1)-link(p0);tr=link(t[0])-link(t[1]);v=I.var()/n
    assert abs(e._default_variance()/v-1)<.1 and abs(np.log(e.psi)-est)<1e-9;v=e._default_variance()  # the package adds its leverage multiplier
    x=replace(e,psi=est,scale="difference",bounds=None,log_psi=None,skew_interval=True,influence_curve=I,variance=v,components=None,transform=None,**({'_record':None} if REC else {}))
    D=np.asarray(e1.influence_curve)-np.asarray(e0.influence_curve);v1,v0,vd=(np.asarray(u).var() for u in(e1.influence_curve,e0.influence_curve,D));hd=ho=0.;state="both"
    for a in(0,1):
        ga=gh if a else 1-gh;H1=(d[0] if a else 1-d[0])/ga*earlier;H0=(d[1] if a else 1-d[1])/ga*earlier
        for sg in(-1,0,1):
            u=(np.sign(np.round(H1-H0,12))==sg)&(H1+H0>0)
            if not u.any(): continue
            y=Y[u&(A==a)]
            if sg and not y.size: state="empty"
            elif sg and y.min()==y.max() and state!="empty": state="constant"
            GA=np.broadcast_to(ga,n);took=u&(A==a);res=np.where(took,Y-pd.Series(np.where(took,Y,np.nan)).groupby(S+S2).transform("mean").to_numpy(float),0.)
            add=n**2*group(np.where(u,abs(H1/s(p1)-H0/s(p0))*GA,0.),GA,np.where(took,Y.astype(float),np.nan),res,n,Q=pred[a]);hd+=add;ho+=add*(sg!=0)
    if REC:  # the part from the fit's own records
        R=e1._record,e0._record,1/s(p1),-1/s(p0);old=hd;hd=n**2*hidden(*R)*1.;ho=n**2*hidden(*R,shared=False);DIFF=abs(np.sqrt(1+hd/n**2/v)-np.sqrt(1+old/n**2/v))
    else: DIFF=0.
    y=replace(x,variance=v+hd/n**2);M=lambda lo,hi:(float(lo>tr),float(hi<tr));sd=np.sqrt(v)
    now=np.log(e.plugin_interval)
    back=lambda z:tuple(2*est-np.array(z._interval_limits(.05,0.))[::-1]);w=replace(x,variance=v+ho/n**2);corr=(v1+v0-vd)/2/np.sqrt(v1*v0)
    return c,lab,state,*M(*back(y)),*M(*w._interval_limits(.05,0.)),*(M(*y._interval_limits(.05,0.)) if corr>.3 else M(*now)),*M(*now),*M(*x._interval_limits(.05,0.)),*M(*y._interval_limits(.05,0.)),(v1+v0-vd)/2/np.sqrt(v1*v0),np.sqrt(1+hd/n**2/v),np.diff(y._interval_limits(.05,0.))[0]/2/Z/sd,y.interval_scale,DIFF,np.diff(np.exp(y._interval_limits(.05,0.)))[0]/np.diff(e.plugin_interval)[0]
if __name__=="__main__":
    names=sys.argv[2:] or list(LAWS);share=float(sys.argv[1]) if len(sys.argv)>1 else 1.
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame(P.map(one,[(c,i) for c in names for i in range(int(LAWS[c][-1]*share))],chunksize=10),columns="c label state rl rh ol oh sl sh wl wh nl nh al ah r se len scale diff width".split())
    for c,g in D.groupby("c",sort=False):
        cov=lambda d,a:1-d[a+"l"].mean()-d[a+"h"].mean();k=g.state!="both"
        print(c,len(g),g.label.value_counts().to_dict(),g.state.value_counts().to_dict(),list(g.scale.unique()),"r %.3f"%g.r.median(),"| today %.4f (below %.4f above %.4f) | skew-t %.4f | with added %.4f (below %.4f above %.4f) length over Wald median %.3f mean %.3f SD %.3f; over nothing added mean %.3f SD %.3f"%(cov(g,"w"),g.wl.mean(),g.wh.mean(),cov(g,"n"),cov(g,"a"),g.al.mean(),g.ah.mean(),g.len.median(),g.len.mean(),g.len.std(),g.se.mean(),g.se.std()))
        print("    controls: sign of the skew reversed %.4f (below %.4f above %.4f) | shared rows left out %.4f | only where r is over .3 %.4f"%(cov(g,"r"),g.rl.mean(),g.rh.mean(),cov(g,"o"),cov(g,"s")))
        print("    SE factor from records against cell means: largest difference %.4f, mean %.5f | median length ratio in reported units %.3f"%(g["diff"].max(),g["diff"].mean(),g.width.median()))
        for st in g.state.unique():
            h=g[g.state==st];print("    side:",st,len(h),"today %.3f skew-t %.3f added %.3f"%(cov(h,"w"),cov(h,"n"),cov(h,"a")))

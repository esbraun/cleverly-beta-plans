import sys,warnings,hashlib,re
import numpy as np,pandas as pd,cleverly
from cleverly.learners import GLM
from cleverly.estimators import TMLE,CTMLE,DRTMLE
from cleverly.longitudinal import LTMLE,SDR,IPSI,BlipProjection,StructuralNestedMean
from cleverly.interventions import Incremental
from cleverly.estimators.serialize import dumps,loads
rng=np.random.default_rng(11);n=600
w=rng.normal(size=n);a=rng.binomial(1,1/(1+np.exp(-.4*w)));l=w+a+rng.normal(size=n);b=rng.binomial(1,1/(1+np.exp(-.3*l)))
y=rng.binomial(1,1/(1+np.exp(-.4*l-.3*b)))
F=pd.DataFrame(dict(W=w,A1=a,L2=l,A2=b,Y=y,g=np.arange(n)%60,wt=rng.integers(0,4,n)*1.0))
P=dict(outcome="Y",treatment="A2",covariates=["W","L2"]);L=dict(outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L2"]])
G=dict(outcome_learner=GLM(),treatment_learner=GLM(),random_state=5)
H={**G,"pseudo_learner":GLM()};S=dict(simultaneous=False)
def num(e): 
    o=[e.psi,e.plugin_std_error,e.inference,str(e.support),hashlib.sha1(np.asarray(e.influence_curve).tobytes()).hexdigest()]
    try:o+=[e.ci,e.pvalue]
    except Exception as x:o+=[type(x).__name__]
    return o
def rep(r):
    o=[(k,num(e)) for k,e in r.estimates.items()]
    for f in (lambda:r.covariance().tolist(),lambda:dict(r.repeat_spread()),lambda:str(r.summary()),lambda:str(r.simultaneous),
              lambda:str(r.diagnostics.score_equations().to_frame().to_dict()),lambda:str(r.diagnostics.support()),lambda:str(r.diagnostics.nuisance_models())):
        try:o.append(f())
        except Exception as x:o.append((type(x).__name__,str(x)))
    return re.sub(r"\s+"," ",repr(o))
def extra(r,names):
    o=[]
    for f in (lambda:num(r.contrast(lambda p:p[0]-p[1],names)),lambda:num(r.ratio(*names))):
        try:o.append(f())
        except Exception as x:o.append((type(x).__name__,str(x)[:150]))
    return repr(o)
C={
"tmle w+cl R3 K5":lambda:TMLE(estimands=("ey1","ey0","ate","rr","or"),n_folds=5,repeats=3,**G,**S).fit(F,weights="wt",id="g",**P).single(),
"tmle R2 K2 att":lambda:TMLE(estimands=("ey1","ey0","att"),n_folds=2,repeats=2,**G,**S).fit(F,**P).single(),
"ctmle R3":lambda:CTMLE(estimands=("ey1","ey0"),n_folds=5,repeats=3,**G,**S).fit(F,**P).single(),
"drtmle R3":lambda:DRTMLE(estimands=("ey1","ey0"),n_folds=3,repeats=3,**G,**S).fit(F,**P).single(),
"ltmle w+cl R4":lambda:LTMLE({"always":1,"never":0},reference="never",n_folds=3,repeats=4,**H).fit(F,weights="wt",id="g",**L),
"sdr R3":lambda:SDR({"always":1,"never":0},reference="never",n_folds=2,repeats=3,**H).fit(F,**L),
"ipsi R3":lambda:IPSI({"u":(Incremental(2.),)*2,"d":(Incremental(.5),)*2},reference="d",n_folds=5,repeats=3,**H).fit(F,**L),
"snm R11":lambda:StructuralNestedMean({"always":1,"never":0},reference="never",n_folds=2,repeats=11,**G).fit(F.assign(Y=F.L2+F.A2+F.W),**L),
"blip K2":lambda:BlipProjection(n_folds=2,**G).fit(F,**L),
"blip K5 cl":lambda:BlipProjection(n_folds=5,**G).fit(F,id="g",**L),
}
warnings.simplefilter("ignore");print(cleverly.__file__,file=sys.stderr)
for k,f in C.items():
    try:r=f()
    except Exception as x: print(k,type(x).__name__,str(x)[:120]);continue
    names=tuple(r.estimates)[:2]; x=rep(r);z=extra(r,names)
    o=""
    if hasattr(r,"repeats"):
        v=r.repeats; [list(d.estimates) for d in v]
    try:
        q=getattr(r.diagnostics,"truncation_curve")
        o=repr(q([.01,.05]).to_frame().to_dict()) 
    except Exception as e:o=type(e).__name__+str(e)[:100]
    try: o+=repr(r.sensitivity.omitted_variable(names[0]))if "tmle R" in k else ""
    except Exception as e:o+=type(e).__name__+str(e)[:200]
    x=x.replace("result.node_fit(t) gives diagnostics only at two to four folds and the fit otherwise.","N").replace("Each node's own fit is result.node_fit(t).","N")
    h=lambda s:hashlib.sha256(s.encode()).hexdigest()[:10]
    print(k,h(x),h(z),h(o),"reload same",rep(loads(dumps(r)))==rep(r),"|",z[:60] if "Error" in z[:40] else "",o[:60])

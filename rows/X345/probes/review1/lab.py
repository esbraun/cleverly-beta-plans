import warnings,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
from cleverly.estimators import TMLE,DRTMLE
from cleverly.interventions import Static,Rule,Stochastic
from cleverly.validation.score import score_check
import cleverly as c
rng=np.random.default_rng(5); n=1500
W=rng.normal(size=n);V=rng.binomial(1,.5,n);A=rng.binomial(1,1/(1+np.exp(-.3*W)))
def show(tag,r):
    print("##",tag)
    print("  est",{k:(e.inference[:14],e.support.label[:4]) for k,e in r.estimates.items()})
    for rep in r.repeats:
        for g,f in rep.fluctuations.items(): print("  fluct",g,"names",list(f.names),"score",np.round(np.asarray(f.score)*rep.nuisance.scaler.range,8),"thr",None if f.thresholds is None else 1,"rooted",f.rooted)
    print("  failed",[(x.name,x.kind,float(x.score),float(x.threshold)) for x in score_check(r).rows if not x.passed][:6])
for kind in ("yesno","cost"):
    y=rng.binomial(1,.4,n) if kind=="yesno" else rng.gamma(2,2.5,n)
    d=pd.DataFrame(dict(W=W,V=V,A=A,Y=np.where(A==1,y,0.)))
    d2=d.assign(Y=np.where((A==0)&(V==0),0.,y))
    k=dict(outcome_learner=Log() if kind=="yesno" else Lin(),treatment_learner=Log(),random_state=1,simultaneous=False)
    if kind=="cost": k["q_bounds"]=(0,100)
    f=dict(outcome="Y",treatment="A",covariates=["W","V"])
    def go(tag,**kk):
        fit=kk.pop("fit",{});data=kk.pop("data",d)
        try: show(kind+" "+tag,TMLE(**{**k,**kk}).fit(data,**{**f,**fit}).single())
        except Exception as x: print("##",kind,tag,type(x).__name__,str(x)[:250])
    go("means",estimands=("ey0","ey1","ate"))
    go("regimes",interventions=[Static(1),Static(0)])
    go("strata, arm 0 constant in V=0",data=d2,estimands=("ey0","ey1","ate"),fit=dict(strata="V",covariates=["W","V"]))
    go("fold targeting",estimands=("ey0","ey1","ate"),targeting_scheme="fold")

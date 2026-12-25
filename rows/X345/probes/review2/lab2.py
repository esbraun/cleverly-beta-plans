import warnings,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
from cleverly.estimators import TMLE,DRTMLE
from cleverly.interventions import Static
from cleverly.validation.score import score_check
import os; os.environ["X345"]="1"
rng=np.random.default_rng(5); n=1500
W=rng.normal(size=n);V=rng.binomial(1,.5,n);A=rng.binomial(1,1/(1+np.exp(-.3*W)))
def show(tag,r):
    print("##",tag,{k:(e.inference[:14],e.support.label[:4]) for k,e in r.estimates.items()})
    for i,rep in enumerate(r.repeats):
        for g,f in rep.fluctuations.items(): print("  fluct",i,g,list(f.names),"score",None if f.score is None else np.shape(f.score),"folds",len(f.folds or ()),"thr",None if f.thresholds is None else np.round(f.thresholds,8),"red",None if f.reduction is None else np.shape(f.reduction.score),"mech",f.mechanism is not None)
    print("  rows",[(x.name,x.kind,x.passed) for x in score_check(r).rows])
for kind in ("yesno","cost"):
    y=rng.binomial(1,.4,n) if kind=="yesno" else rng.gamma(2,2.5,n)
    d=pd.DataFrame(dict(W=W,V=V,A=A,Y=np.where(A==1,y,0. if kind=="yesno" else 5.)))
    k=dict(outcome_learner=Log() if kind=="yesno" else Lin(),treatment_learner=Log(),random_state=1,simultaneous=False)
    if kind=="cost": k["q_bounds"]=(0,100)
    f=dict(outcome="Y",treatment="A",covariates=["W","V"])
    def go(tag,cls=TMLE,**kk):
        fit=kk.pop("fit",{})
        try: show(kind+" "+tag,cls(**{**k,**kk}).fit(d,**{**f,**fit}).single())
        except Exception as x: print("##",kind,tag,type(x).__name__,str(x)[:250])
    go("means+att",estimands=("ey0","ey1","ate","att"))
    go("dr",cls=DRTMLE,estimands=("ey0","ey1","ate"))
    go("fold",estimands=("ey0","ey1","ate"),targeting_scheme="fold")
    go("weights in loss",estimands=("ey0","ey1","ate"),target_weights=True)

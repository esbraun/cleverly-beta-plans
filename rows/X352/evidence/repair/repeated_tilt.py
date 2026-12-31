"""Check the split median against the shown bounds on the review draws."""
import sys,warnings;warnings.simplefilter("ignore");sys.path.insert(0,".")
import numpy as np,pandas as pd
import tests.studies.policy_ratio_interval as S
from scipy.special import expit,logit
from cleverly.estimators import TMLE
from cleverly.sensitivity.missingness import _targeted_tilt,_tilt_targets
from cleverly.sensitivity.missingness import targeted_tilt_estimates
A,B=int(sys.argv[1]),int(sys.argv[2]);R=[]
for i in range(A,B):
    rng=np.random.default_rng([352399,i]);n=2000
    w=rng.binomial(1,.25,n);a=rng.binomial(1,.4,n);pi=np.where((a==1)&(w==1),.01,.9);q=np.where((a==1)&(w==1),.22,.05);d=rng.binomial(1,pi);y=np.where(d,rng.binomial(1,q),np.nan)
    try: f=TMLE(outcome_learner=S._ix(),treatment_learner=S._lr(),missingness_learner=S._ix(),cross_fit=True,n_folds=5,repeats=3,simultaneous=False,random_state=i,estimands=("ey0","ey_obs","par","paf")).fit(pd.DataFrame(dict(Y=y,A=a,W=w,R=d)),delta="R",outcome="Y",treatment="A",covariates=["W"]).single()
    except Exception as ex: R.append((i,None));continue
    t=[_tilt_targets(f)["par"]];g=2.;D={0.:1.,1.:1.}
    parts=[targeted_tilt_estimates(f,r,t,g,D)[0]["par"] for r in f.repeats]
    m=_targeted_tilt(f,t,g,D)["par"]
    mt=lambda aa:np.array([.75,.25])@[(lambda q,p:p*q+(1-p)*expit(logit(q)+g))(*z) for z in (((.05,.9),(.22,.01)) if aa else ((.05,.9),(.05,.9)))]
    tr=.4*mt(1)+.6*mt(0)-mt(0)
    fac=[np.sqrt((p.variance+p._contrast.exact)/(p.variance+p._added)) for p in parts]
    R.append((i,sum(p._withheld_tilt for p in parts),np.median(fac),m._withheld_tilt,m.ci[0]<=tr<=m.ci[1]))
D=pd.DataFrame([r for r in R if r[1] is not None],columns="i splits med shown_wh cov".split())
print(D.groupby("splits").shown_wh.agg(["size","sum"]))
shown=D[~D.shown_wh]
print(len(shown), shown["cov"].mean())
assert len(D)==300 and len(shown)==225 and round(shown["cov"].mean(),3)==.969
assert (D.shown_wh==(D.med>1.1)).all()


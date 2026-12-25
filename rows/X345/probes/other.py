"""Coverage of routes outside TMLE given an arm whose outcome never varies. usage: other.py ROUTE SEED0 REPS
Arm 0's outcome is BASE, plus a gamma(4,250) cost with probability .002 (mean 2 on top); arm 1's is BASE + gamma(2, 2.5) (mean 5).
Only draws whose arm 0 never varies are fitted."""
import sys,warnings,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
import cleverly as c
from cleverly.bases import Linear, Modifiers
from cleverly.data.mediation_data import MediationData
from cleverly.estimators import MediationTMLE, AdaptiveIPTW
from cleverly.longitudinal import LTMLE
from cleverly.inference.influence import supplies_inference
route=sys.argv[1]; s0,R=map(int,sys.argv[2:4]); BASE=100.; qb=(0,3100); n=600
for s in range(s0,s0+R):
    rng=np.random.default_rng(s); W=rng.normal(size=n);V=rng.binomial(1,.5,n);A=rng.binomial(1,.5,n);M=rng.binomial(1,.3+.3*A)
    rare=np.where(rng.random(n)<.002,rng.gamma(4,250,n),0.); Y=BASE+np.where(A==1,rng.gamma(2,2.5,n),rare)
    if np.unique(Y[A==0]).size>1: continue
    d=pd.DataFrame(dict(W=W,V=V,A=A,M=M,Y=Y)); T={}
    try:
        if route=="ltmle":
            r=LTMLE({"a":1,"n":0},reference="n",outcome_learner=Lin(),treatment_learner=Log(),random_state=1,n_folds=2,q_bounds=qb).fit(d.assign(L=rng.normal(size=n)),outcome="Y",treatment=["A"],baseline=["W"],time_varying=[["L"]]); T={"ey_regimen[a]":BASE+5,"ey_regimen[n]":BASE+2,"ate_regimen[a vs n]":3}
        if route=="med":
            r=MediationTMLE(functional="natural",n_folds=2,random_state=0,outcome_learner=Lin(),treatment_learner=Log(),intermediate_learner=Log(),pseudo_learner=Lin(),q_bounds=qb).fit(MediationData.from_design(d,outcome="Y",treatment="A",covariates=["W"],mediators=["M"],confounder=None)); T={"nde":3,"nie":0,"nte":3}
        if route=="atmle":
            m=c.AdaptiveTMLEMethod(form="pooled",models=c.ModelSpec(outcome_learner=Lin(),treatment_learner=Log()),cross_fitting=c.CrossFitting(enabled=False,learner_folds=3)).with_overrides(random_state=7)
            r=c.CausalStudy(d.assign(S=rng.binomial(1,.5,n)),design=c.TrialWithExternalData(outcome="Y",treatment="A",adjustment=("W",),source="S")).identify(c.TrialATE(population="trial")).estimate(method=m); T={"ate":3}
        if route=="score":
            e=c.CausalStudy(d.assign(z=.1*W+V),design=c.PointTreatment(outcome="Y",treatment="A",adjustment=["W","V"])).identify(c.ConditionalContrast(Modifiers(["V"]),model=Linear(["V"])))
            r=e.assess_score("z",computed_from=["W","V"],score_kind="external",outcome_learner=Lin(),treatment_learner=Log(),n_folds=2,q_bounds=qb,random_state=0); T={"calibration[(intercept)]":3,"calibration[z]":0}
    except Exception as x: print(s,"ERR",type(x).__name__,str(x)[:200].replace(",",";"),0,0,0,sep=","); continue
    es=r.estimates if hasattr(r,"estimates") else {k:r[k] for k in r}
    if s==s0 or not T: print(list(es),file=sys.stderr)
    for k,t in T.items():
        e=es[k]; sh=supplies_inference(e.inference); lo,hi=e.ci if sh else (np.nan,np.nan); print(s,k,e.inference,e.support.label,e.psi,e.plugin_std_error,int(sh and lo<=t<=hi),sep=",")

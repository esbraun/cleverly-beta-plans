"""A known rule treating mass c, arm-1 residual SD k times arm 0's: does h-only follower count miss a short interval?"""
import os,sys,warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[k]="1"
warnings.filterwarnings("ignore"); sys.path[:0]=[os.getcwd()]
import numpy as np, pandas as pd
from multiprocessing import Pool
from cleverly.interventions import Rule
from cleverly.inference.influence import arm_variance_share as S
from cleverly.estimators import TMLE
from sklearn.linear_model import LogisticRegression, LinearRegression
from scipy.special import expit
def one(j):
    c,sd,s=j; rng=np.random.default_rng([9,int(c*1000),sd,s]); n=1000
    w1=rng.uniform(-1,1,n); a=rng.binomial(1,expit(.3*w1)); y=.5*w1+a*(.6+w1)+rng.normal(size=n)*np.where(a==1,sd,1)
    f=pd.DataFrame(dict(W1=w1,A=a,Y=y)); t=1-2*c
    r=TMLE(interventions=[Rule(lambda w:(np.asarray(w["W1"])>t).astype(int),name="r",rule_kind="known")],n_folds=5,cv_evaluation=True,targeting_scheme="pooled",g_bounds="auto",
      outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(C=1e6),random_state=s,q_bounds=(-90,90)).fit(f,outcome="Y",treatment="A",covariates=["W1"]).single()
    v=r["ey_regime[r]"]; G=np.linspace(-1,1,40001); tv=np.mean(.5*G+(G>t)*(.6+G))
    gh=np.asarray(r.nuisance.propensity.arm(1.0)); h=np.where(a==1,1/gh,1/(1-gh)); D=w1>t; k1=D&(a==1); k0=~D&(a==0)
    lo,hi=v.interval() if callable(getattr(v,"interval",None)) else (v.psi-1.96*v.std_error,v.psi+1.96*v.std_error)
    return dict(c=c,sd=sd,inf=v.inference,arm=min(S(h[k]) if k.any() else 0 for k in(k1,k0)),pool=S(h[k1|k0]),cov=lo<=tv<=hi,z=abs(v.psi-tv)/v.std_error<1.96,err=v.psi-tv,se=v.std_error)
if __name__=="__main__":
    with Pool(4) as p: d=pd.DataFrame(p.map(one,[(c,sd,s) for c in (.02,.04) for sd in (1,3,10) for s in range(500)],chunksize=25))
    print(d.groupby(["c","sd"]).agg(arm=("arm","median"),pool=("pool","median"),cov=("cov","mean"),normal=("z","mean"),sp=("inf",lambda x:(x=="sparse_arm_plugin").mean())).join(d.groupby(["c","sd"]).apply(lambda g:np.sqrt((g.se**2).mean())/g.err.std()).rename("SE/SD")).to_string())

"""A contrast of a rule that treats few rows with static 0: label count shipped vs the covariate's sign blocks, and coverage."""
import os,sys,warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[k]="1"
warnings.filterwarnings("ignore"); sys.path[:0]=[os.getcwd()]
import numpy as np, pandas as pd
from multiprocessing import Pool
from tests.studies import _learned_rule_law as base
from cleverly.interventions import Rule, Static
from cleverly.inference.influence import arm_variance_share as S
from cleverly.estimators import TMLE
from sklearn.linear_model import LogisticRegression
from scipy.special import expit
def one(j):
    c,s=j; rng=np.random.default_rng([7,int(c*1000),s]); n=1000
    w1=rng.uniform(-1,1,n); g=expit(.3*w1); a=rng.binomial(1,g); q=lambda a,w:expit(-.5+.5*w+a*(.6+w)); y=rng.binomial(1,q(a,w1))
    f=pd.DataFrame(dict(W1=w1,A=a,Y=y)); t=1-2*c   # treat W1>t : mass c
    e=TMLE(interventions=[Rule(lambda w,t=t:(np.asarray(w["W1"])>t).astype(int),name="r",rule_kind="known"),Static(0,name="s0")],
      n_folds=5,cv_evaluation=True,targeting_scheme="pooled",g_bounds="auto",outcome_learner=LogisticRegression(C=1e6),treatment_learner=LogisticRegression(C=1e6),random_state=s)
    r=e.fit(f,outcome="Y",treatment="A",covariates=["W1"]).single()
    name=[k for k in r.estimates if k.startswith("ate_regime")][0]; x=r[name]; v=r["ey_regime[r]"]
    G=np.linspace(-1,1,40001); d=(G>t); sgn=1 if "[r vs" in name else -1
    tr=sgn*np.mean(d*(q(1,G)-q(0,G))); tv=np.mean(np.where(d,q(1,G),q(0,G)))
    gh=np.clip(np.asarray(r.nuisance.propensity.arm(1.0)),.02,.98); w=np.where(a==1,1/gh,1/(1-gh)); D=w1>t
    m=[D&(a==1),D&(a==0)]
    return dict(c=c,lab=x.support.label,inf=x.inference,vlab=v.support.label,cnt=min(S(w[k]) if k.any() else 0 for k in m),z=(x.psi-tr)/x.std_error if x.std_error>0 else np.inf,err=x.psi-tr,se=x.std_error,zv=(v.psi-tv)/v.std_error)
if __name__=="__main__":
    with Pool(4) as p: d=pd.DataFrame(p.map(one,[(c,s) for c in (.01,.02,.04,.08,.2) for s in range(600)],chunksize=25))
    d.to_pickle("/tmp/contrast.pkl"); print(d.inf.value_counts())
    for c,g in d.groupby("c"): print(c,len(g),"count med",g.cnt.median(),"contrast cov",(g.z.abs()<1.96).mean(),"SE/SD",np.sqrt((g.se**2).mean())/g.err.std(),"labels",g.lab.value_counts().to_dict(),"value cov",(g.zv.abs()<1.96).mean(),g.vlab.value_counts().to_dict())
    for lo,hi in ((0,5),(5,10),(10,20),(20,40),(40,999)):
        g=d[(d.cnt>=lo)&(d.cnt<hi)]
        if len(g): print("count",lo,hi,len(g),"cov",round((g.z.abs()<1.96).mean(),3),g.lab.value_counts().to_dict())

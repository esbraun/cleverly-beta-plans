import os, warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ[k]="1"
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.interventions import LearnedRule, Static
BL={"exceptional":lambda w:0*w,"weak":lambda w:.15*w,"tiny":lambda w:.05+0*w,"const":lambda w:.2+0*w,"study":lambda w:.1+w}
def law(n,seed,b="exceptional",shift=0.):
    r=np.random.default_rng([99,seed]); w1=r.uniform(-1,1,n); w2=r.binomial(1,.5,n).astype(float)
    g=expit(shift+.3*w1-.2*w2); a=r.binomial(1,g).astype(float)
    y=r.binomial(1,expit(.2+.5*w1-.3*w2+a*BL[b](w1))).astype(float)
    return pd.DataFrame(dict(W1=w1,W2=w2,A=a,Y=y)),g
def lr(): return LogisticRegression(C=1e6,max_iter=1000)
def fit(d,g=None,rule=None,known=None,seed=0,**k):
    f={x:k.pop(x) for x in ("weights","strata","id","intermediate") if x in k}
    e=TMLE(learned_rule=rule or LearnedRule(),outcome_learner=k.pop("outcome_learner",lr()),treatment_learner=lr(),
        interventions=known,random_state=seed,**{"n_folds":5,**k})
    if g is not None and "weights" in f: f["mechanism_law"]="target"
    if g is not None: f["treatment_probabilities"]=np.column_stack([1-g,g])
    return e.fit(d,outcome="Y",treatment="A",covariates=["W1","W2"],**f).single()
def show(r):
    for n,e in r.estimates.items(): print(f"  {n:60s} {e.psi:.6f} var={e.variance:.4g} {e.inference} {e.support.status if hasattr(e.support,'status') else ''} ci={e.ci if e.supplies_inference else None}")

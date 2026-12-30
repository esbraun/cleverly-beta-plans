import sys,time,warnings
if 'trial' in sys.argv: sys.path.insert(0,'scratch/trial/src')
import numpy as np,pandas as pd
from cleverly import ReplicateDesign
from cleverly.data import CausalData
from cleverly.estimators import TMLE
from sklearn.linear_model import LogisticRegression as LR
warnings.filterwarnings('ignore')
g=np.repeat(np.arange(16),24)
a=np.tile(np.repeat([0,1],12),16)
cols={f'r{i}':(g!=i)*16/15 for i in range(16)}
def fit(y,c=.04,**kw):
    d=pd.DataFrame(dict(W=np.arange(384)%2,A=a,Y=y,w=w,**{k:v*w for k,v in cols.items()}))
    x=CausalData.from_frame(d,outcome='Y',treatment='A',covariates=['W'],
        weights='w',replicates=ReplicateDesign(tuple(cols),'JK1',mse=True))
    r=TMLE(outcome_learner=LR(C=c,tol=1e-10),treatment_learner=LR(),
        random_state=0,cross_fit=False,replicate_variance='refit',
        simultaneous=False,**kw).fit(x).single()
    e=next(iter(r.estimates.values()))
    return e.psi,e.std_error,all(f.converged for f in r.repeats[0].fluctuations.values())
for seed in range(393,397):
    rng=np.random.default_rng(seed)
    w=np.ones(384)
    w[0]=1e-9
    y=rng.binomial(1,.35,384)
    y[a==0]=0
    y[[0,24]]=1
    print(seed,fit(y,1),flush=True)

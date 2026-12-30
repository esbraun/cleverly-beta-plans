import sys,time,warnings
if 'trial' in sys.argv: sys.path.insert(0,'scratch/trial/src')
import numpy as np,pandas as pd
from cleverly import ReplicateDesign
from cleverly.data import CausalData
from cleverly.estimators import TMLE
from sklearn.linear_model import LogisticRegression as LR
warnings.filterwarnings('ignore')
g=np.repeat(np.arange(16),24)
a=np.tile(np.repeat([1,0],12),16)
cols={f'r{i}':(g!=i)*16/15 for i in range(16)}
def fit(y,c=.04,**kw):
    d=pd.DataFrame(dict(W=np.arange(384)%2,A=a,Y=y,w=1.,**cols))
    x=CausalData.from_frame(d,outcome='Y',treatment='A',covariates=['W'],
        weights='w',replicates=ReplicateDesign(tuple(cols),'JK1',mse=True))
    r=TMLE(outcome_learner=LR(C=c),treatment_learner=LR(),
        random_state=0,cross_fit=False,replicate_variance='refit',
        simultaneous=False,**kw).fit(x).single()
    e=next(iter(r.estimates.values()))
    return e.psi,e.std_error,all(f.converged for f in r.repeats[0].fluctuations.values())
limit=dict(step_bound=1e-5,max_iter=1)
y=(np.arange(384)%12<6+2*(1-a)*(2*(g%2)-1)).astype(int)
for rule in ['relative','scaled_var','sample_size']:
    print(rule,fit(y,1,stopping=rule,**limit))

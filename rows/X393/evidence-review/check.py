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
    d=pd.DataFrame(dict(W=np.arange(384)%2,A=a,Y=y,w=1.,**cols))
    x=CausalData.from_frame(d,outcome='Y',treatment='A',covariates=['W'],
        weights='w',replicates=ReplicateDesign(tuple(cols),'JK1',mse=True))
    r=TMLE(outcome_learner=LR(C=c,tol=1e-10),treatment_learner=LR(),
        random_state=0,cross_fit=False,replicate_variance='refit',
        simultaneous=False,**kw).fit(x).single()
    e=next(iter(r.estimates.values()))
    return e.psi,e.std_error,all(f.converged for f in r.repeats[0].fluctuations.values())
limit=dict(step_bound=1e-5,max_iter=1)
y=(np.arange(384)%12<6+2*(1-a)*(2*(g%2)-1)).astype(int)
for rule in ['relative','scaled_var','sample_size']:
    print(rule,fit(y,1,stopping=rule,**limit))
rng=np.random.default_rng(393)
ys=rng.binomial(1,.5,(32,192)).repeat(2,axis=1)
for kw in [{},limit]:
    start=time.process_time()
    z=np.array([fit(y,**kw) for y in ys])
    print('limited',bool(kw),'first',z[0],'converged',sum(z[:,2]),
          'SD,mean SE,RMS SE,sec',np.round([z[:,0].std(ddof=1),z[:,1].mean(),
          np.mean(z[:,1]**2)**.5,(time.process_time()-start)/len(z)],6))
    np.savetxt('scratch/'+sys.argv[1]+str(bool(kw))+'.txt',z)

import sys,warnings
sys.path.insert(0,'scratch/trial/src')
import numpy as np,pandas as pd
from cleverly.longitudinal import LongitudinalData,LTMLE
from cleverly.longitudinal import estimator as mod
from sklearn.linear_model import LogisticRegression
warnings.filterwarnings('ignore')
test=mod.unsettled
for h in [True,False]:
 for seed in range(393,405):
    r=np.random.default_rng(seed)
    n=96
    a=np.arange(n)%2
    y=r.binomial(1,np.where(a,.04,.32))
    z=np.maximum(y,r.binomial(1,np.where(a,.04,.32)))
    d=pd.DataFrame(dict(g=np.arange(n)//12,w=r.normal(size=n),a=a,y=y,z=z))
    data=LongitudinalData.from_frame(d,baseline=['w'],treatment='a' if h else ['a'],
        outcome=['y','z'] if h else 'y',id='g')
    def run(both=True):
        return LTMLE({'zero':[0],**({'one':[1]} if both else {})},n_folds=1,
            outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),
            simultaneous=False,random_state=0,cluster_variance='jackknife',
            **({'survival_model':'hazard'} if h else {})).fit(data)
    seen=[]
    mod.unsettled=lambda x:seen.append(test(x)) or False
    try:
        x=run()
    except ValueError as err:
        print(str(err)[:100]);continue
    print(h,seed,x.converged,len(seen),sum(seen),sum(e.supplies_inference for e in x.estimates.values()),flush=True)
    if any(seen):
        mod.unsettled=test
        trial,alone=run(),run(False)
        for k,e in alone.estimates.items():
            print(k,x[k].std_error,trial[k].inference,e.std_error,flush=True)

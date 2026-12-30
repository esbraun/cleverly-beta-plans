import sys,warnings
sys.path.insert(0,'scratch/trial/src')
import numpy as np,pandas as pd
from cleverly.longitudinal import LongitudinalData,LTMLE
from cleverly.longitudinal import estimator as mod
from sklearn.linear_model import LogisticRegression
warnings.filterwarnings('ignore')
settle,test=mod.settle,mod.unsettled
for seed in range(393,398):
    r=np.random.default_rng(seed)
    n=160
    w=r.normal(size=n)
    a=r.binomial(1,1/(1+np.exp(-w)))
    y=r.binomial(1,.26,n)
    z=np.maximum(y,r.binomial(1,.23,n))
    d=pd.DataFrame(dict(g=np.arange(n)//20,w=w,a=a,y=y,z=z))
    data=LongitudinalData.from_frame(d,baseline=['w'],treatment='a',outcome=['y','z'],id='g')
    def run(step,rule="relative"):
        x=LTMLE({'one':[1]},n_folds=1,outcome_learner=LogisticRegression(),
            treatment_learner=LogisticRegression(),simultaneous=False,random_state=0,
            cluster_variance='jackknife',survival_model='hazard',targeting='one_step',
            step_size=step,stopping=rule).fit(data)
        return x.converged,[(e.psi,e.std_error,e.supplies_inference) for e in x.estimates.values()]
    mod.settle,mod.unsettled=settle,test
    base=run(.001)
    large=run(.05,"scaled_var")
    mod.settle=lambda x:False
    mod.unsettled=lambda x:False
    old=run(.05,"scaled_var")
    print(seed,*(str(int(c))+" "+str(np.round([v[1] for v in es],8))
        for c,es in (old,large,base)),flush=True)

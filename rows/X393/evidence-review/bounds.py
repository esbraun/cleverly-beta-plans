import sys,warnings
sys.path.insert(0,'scratch/trial/src')
import numpy as np,pandas as pd
from cleverly.longitudinal import LongitudinalData,LTMLE
from cleverly.longitudinal import estimator as m
from sklearn.linear_model import LogisticRegression as LR, LinearRegression
warnings.filterwarnings('ignore')
test=m.unsettled
for seed in range(393,405):
    r=np.random.default_rng(seed)
    a=np.arange(96)%2
    d=pd.DataFrame(dict(g=np.arange(96)//12,w=r.normal(size=96),a=a,
        y=r.binomial(1,np.where(a,.05,.32))))
    data=LongitudinalData.from_frame(d,baseline=['w'],treatment=['a'],outcome='y',id='g')
    def run(hook,both=True):
        m.unsettled=hook
        x=LTMLE({'zero':[0],**({'one':[1]} if both else {})},n_folds=1,
            outcome_learner=LinearRegression(),treatment_learner=LR(),node_bounds={1:(.03,1.)},
            simultaneous=False,random_state=0,cluster_variance='jackknife').fit(data)
        e=x['ey_regimen[zero]']
        return x.converged,round(e.std_error,7) if e.supplies_inference else None
    old=run(lambda x:False)
    reasons=set()
    def inspect(x):
        if not test(x): return False
        for f in x.repeats[0].fits.values():
            for s in f.steps:
                if s.fluctuation and not s.fluctuation.converged:
                    reasons.add((f.regimen.label,s.fluctuation.failure))
        return True
    new=run(inspect)
    print(seed,old,new,run(test,False) if old!=new else '-',sorted(reasons),flush=True)

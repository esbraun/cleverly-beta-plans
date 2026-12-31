import warnings
import numpy as np, pandas as pd
from scipy.special import expit
from threadpoolctl import threadpool_info
from cleverly.estimators import CTMLE
from cleverly.learners import ParametricOutcome, ParametricMechanism
def frame(c,s,seed):
    g=np.random.default_rng(seed)
    x=g.normal(size=400)
    a=g.binomial(1,expit(x))
    return pd.DataFrame(dict(X=x,A=a,Y=expit(c+s*x+.02*a)+.03*expit(c)*g.normal(size=400)))
def run(c,s,seed,**kw):
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        try:
            opts=dict(strategy='oat',q_bounds=(0.,1.),outcome_learner=ParametricOutcome(),
                treatment_learner=ParametricMechanism(),cross_fit=False,simultaneous=False,
                estimands=('ey0','ey1','ate'),random_state=0)
            r=CTMLE(**(opts|kw)).fit(frame(c,s,seed),outcome='Y',treatment='A').single()
            e=r['ate']
            out=(e.psi,e.ci,e.inference)
        except Exception as err:
            out=(type(err).__name__,str(err)[:180])
        return out,sorted(set(w.category.__name__ for w in ws))
if __name__=='__main__':
    print([(i.get('architecture'),i['num_threads']) for i in threadpool_info()])
    for c,s in [(0,1),(-4,.1),(-7,.1),(-9,.1)]:
        for seed in range(3): print(c,s,seed,run(c,s,seed))

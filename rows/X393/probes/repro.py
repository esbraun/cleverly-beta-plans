import warnings
from cleverly.data import CausalData
from cleverly.longitudinal import LongitudinalData
from unittest.mock import patch
import numpy as np
import pandas as pd
from cleverly.estimators import TMLE
from cleverly import ReplicateDesign
from cleverly.longitudinal import LTMLE
from sklearn.linear_model import LogisticRegression

def settled(x):
    return x.converged if hasattr(x,'converged') else all(
        f.converged for d in x.repeats for f in d.fluctuations.values())

def run(route,seed=370,J=10,m=10,p=.5,weighted=False,law="",**opts):
    rng=np.random.default_rng(seed)
    n=J*m
    g=np.repeat(np.arange(J),m)
    d=pd.DataFrame(dict(id=g,W=rng.normal(size=n),A=rng.integers(2,size=n),
                        Y=rng.binomial(1,p,n),wt=rng.uniform(.2,3,n) if weighted else 1.))
    if law=='flat':
        d['W']=np.arange(n)%2
        d['A']=(np.arange(n)%m < m//2).astype(int)
        d['Y']=(np.arange(n)%(m//2) < m//4+2*(1-d.A)*(2*(g%2)-1)).astype(int)
    if law=='tilt':
        d['wt']=np.exp(1.6*d.W)
        d['A']=rng.binomial(1,1/(1+np.exp(-d.W)))
        d['Y']=rng.binomial(1,1/(1+np.exp(2-d.W-.4*d.A)))
    long=route=='L'
    cls=LTMLE if long else TMLE
    args=dict(outcome='Y',weights='wt')
    if route=='J':
        opts.update(cluster_variance='jackknife',cross_fit=True,n_folds=2)
        args.update(id='id')
    else:
        names=tuple(f'r{i}' for i in range(J))
        for i,k in enumerate(names): d[k]=d.wt*(g!=i)*J/(J-1)
        args.update(replicates=ReplicateDesign(names,'JK1'))
        opts.update(replicate_variance='refit')
    if long:
        args.update(treatment=['A'],baseline=['W'])
        opts.setdefault('regimens',{'one':[1]})
        opts.setdefault('n_folds',1)
    else:
        args.update(treatment='A',covariates=['W'])
        opts.setdefault('cross_fit',False)
    ref=cls.refit
    children=[]
    def see(*a,**kw):
        x=ref(*a,**kw)
        children.append(x)
        return x
    with warnings.catch_warnings(record=True) as w,patch.object(cls,'refit',see):
        warnings.simplefilter('always')
        x=cls(outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),
              random_state=0,simultaneous=False,**opts).fit((LongitudinalData if long else CausalData).from_frame(d,**args))
    return x if long else x.single(),children,w

if __name__=='__main__':
    for route in 'JRL':
        for steps in [1,2,3,4,5,6,10,20]:
            x,c,w=run(route,J=10 if route=="J" else 16,step_bound=.002 if route=="L" else .1,max_iter=steps)
            e=next(iter(x.estimates.values()))
            print(route,steps,settled(x),[i for i,a in enumerate(c) if not settled(a)],
                  len(c),e.psi,e.std_error,e.ci,e.support.label,(e.jackknife or e.replicate).failures, [str(v.message)[:90] for v in w][:4])

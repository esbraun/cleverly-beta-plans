"""A cell without events: the walk meets the test at the boundary, and separation must still fail it."""
import sys
import numpy as np
TOL=float(sys.argv[1]) if len(sys.argv)>1 else 1e-3
from cleverly.fluctuation._score import StopContext
from cleverly.fluctuation.iterative import InitialFit, solve_fluctuation
from cleverly.fluctuation.submodel import Submodel
from cleverly.utils.bounds import OutcomeFloor
for seed in range(3):
    r=np.random.default_rng([5,seed]);n=300;g=r.integers(0,3,n);y=r.binomial(1,.3,n).astype(float);y[g==2]=0
    H=2*np.eye(3)[g];q=np.full(n,.25)
    for rule in('relative','scaled_var'):
        o=[]
        for it in('last','best'):
            f=solve_fluctuation(y,InitialFit(q,{1.:q}),Submodel(H,{1.:H},tuple('abc'),'x',free_basis=True),np.ones(n),step_bound=.5,max_iter=500,tol=TOL,warn=False,stopping=rule,stop=None if rule=='relative' else StopContext(None,1.),iterate=it,floor=OutcomeFloor(1e-3,1-1e-3))
            o.append((f.converged,f.failure,f.n_iter,f.best_iterate,f.separation is not None,f.rule_ratio))
        print(seed,rule,*o,sep='\n  ')

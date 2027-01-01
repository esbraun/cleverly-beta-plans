"""Stable central differences and the law-0 exchange control."""
import warnings
import numpy as np
import pandas as pd
from scipy.special import expit
from cleverly.estimators import _oat_stack as st
from cleverly.estimators.serialize import loads,dumps
from visible import CTMLE,ParametricOutcome,ParametricMechanism,frame

def fit(df,cv,**opts):
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        r=CTMLE(strategy='oat',outcome_learner=ParametricOutcome(),
            treatment_learner=ParametricMechanism(),cross_fit=cv,n_folds=5,simultaneous=False,
            estimands=('ey0','ey1','ate'),random_state=0,**opts).fit(df,outcome='Y',treatment='A').single()
    stack=st.fitted_stack(r)
    copy=st.fitted_stack(loads(dumps(r)))
    assert stack.theta.tobytes()==copy.theta.tobytes()
    assert copy.targeted_mismatch<=1e-10
    return copy

for c in (-4,-7,-9):
    for cv in (False,True):
        stack=fit(frame(c,.1,0),cv,q_bounds=(0.,1.))
        pr,t=stack.problem,stack.theta
        analytic=st.corrected_curves(pr,t).curves
        grid=[]
        for j in range(2):
            row=[]
            for k in range(pr.n_folds):
                rec=pr.retry[j][k] if pr.retry else None
                if rec is None:
                    sl=pr.slices[pr.gamma_name(j,k)]
                    P=np.polynomial.Polynomial
                    t[sl]=P(t[sl])(P([c,.1])).coef
                    rec=(c,.1,tuple(t[sl]))
                row.append(rec)
            grid.append(tuple(row))
        pr.retry=tuple(grid)
        h=1e-6
        D=np.array([pr.mass@(pr.rows(t+e)-pr.rows(t-e))/(2*h) for e in h*np.eye(len(t))]).T
        cols=[pr.slices[f'psi[{j}]'].start for j in range(2)]
        other=-np.linalg.solve(D,pr.rows(t).T).T[:,cols]
        err=np.max(abs(analytic-other))
        print(c,cv,stack.targeted_mismatch,err)
        assert err<1e-7

rng=np.random.default_rng([117,4000])
x=rng.normal(size=(4000,1))[:,0]
a=rng.binomial(1,expit(x))
result=fit(pd.DataFrame(dict(X0=x,A=a,Y=rng.binomial(1,expit(-4+.1*x+.2*a)).astype(float))),True)
pr,t=result.problem,result.theta
records=[(rec[1],j,k) for j,row in enumerate(pr.retry) for k,rec in enumerate(row) if rec]
s,j,k=min(records)
original=pr.retry
grid=list(map(list,original))
m,_,b=grid[j][k]
expected=pr._arm_state(t,j,k).mechanism
grid[j][k]=(m,max(records)[0],b)
try:
    pr.retry=tuple(map(tuple,grid))
    delta=max(abs(expected-pr._arm_state(t,j,k).mechanism))
    print('wrong scale',delta)
    assert delta>1e-5
finally:
    pr.retry=original
assert np.array_equal(expected,pr._arm_state(t,j,k).mechanism)

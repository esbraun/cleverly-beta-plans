"""M1b: longitudinal twin (refute.py:1960-1970), and the fix: judge the operator per column length."""
import warnings; warnings.simplefilter('ignore')
import numpy as np
from types import SimpleNamespace as N
import importlib; R=importlib.import_module("cleverly.validation.refute")
r=np.random.default_rng(1); n=500; z=r.normal(size=n); w=r.uniform(.5,2,n)
def res(m,s):
    X=np.stack([np.column_stack([np.ones(n),np.full(n,float(k)),m+s*z]) for k in (0,1)],1)
    mod=N(link='identity',terms=('1','always','V'),design=X,weights=np.ones((n,2)),cells=[N(horizon=2)]*2)
    return N(msm_fits=[N(model=mod,cause=None)],data=N(weights=w))
def fixed(m,s,j):
    M=res(m,s).msm_fits[0].model; X=M.design; g=np.einsum('i,ikp,ikq->pq',w,X,X); d=np.sqrt(np.diag(g))
    op=np.linalg.solve(g/np.outer(d,d),np.einsum('i,ikp->pi',w,X)/d[:,None]); return np.max(abs(op[j]))<=1e-9*np.max(abs(op))
for m,s in [(0,1),(310,.5),(2015,3),(20000,1),(0,1e8),(0,1e12),(0,1e-12)]:
    print(m,s,[(t,R._longitudinal_msm_reference(res(m,s),f'msm_regimen[{t}]').exact,bool(fixed(m,s,j))) for j,t in enumerate(('1','always','V'))])

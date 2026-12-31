"""Other solves of the same projection that the plan does not list: validation/_point_generated.py."""
import numpy as np
from cleverly.validation._point_generated import Projection, ContrastProjection
r=np.random.default_rng(1); z=r.normal(size=1200); pop=np.ones(1200)
q=np.column_stack([1/(1+np.exp(-(-.2+.3*z-0*k-.4*k))) for k in (0,1)]); q=np.clip(q*.9+.03*np.cos(3*z)[:,None],.01,.99)
for link in ('identity','logit','log','diff','log_ratio'):
  ref=None
  for m,s in [(0,1),(310,.5),(1950,10),(2015,3),(20000.13,1),(0,1e-12),(0,1e12)]:
    v=m+s*z
    try:
        if link in('diff','log_ratio'):
            P=ContrastProjection(np.column_stack([np.ones(1200),v]),'difference' if link=='diff' else link,1); b=P.coefficients(q[:,1],q[:,0],pop); c=P.covariate_part(q[:,1],q[:,0],pop)*s
        else:
            X=np.stack([np.column_stack([np.ones(1200),np.full(1200,k),v]) for k in (0.,1.)],1); P=Projection(X,np.ones((1200,2)),link,2); b=P.coefficients(q,pop); c=P.covariate_part(q,pop)*s
        x=np.r_[b[-1]*s,c]; ref=x if ref is None else ref
        print(link,m,s,'slope %.1e curve %.1e'%(abs(x[0]-ref[0]),np.max(abs(x[1:]-ref[1:]))))
    except Exception as e: print(link,m,s,type(e).__name__,e)

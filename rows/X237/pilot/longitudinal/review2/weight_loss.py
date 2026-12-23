"""Plan's weighted event count sum(w y) sum(w)/sum(w^2) against the Kish size of the events' own weights, and the exact linearized loss."""
import numpy as np
from scipy.special import expit
rng=np.random.default_rng(3)
def loss(w,p,X):
    # weighted logistic, variance of w*(y-p): meat w^2 v; share absorbed = tr-type sum: 1 - E sum w^2 r^2 / sum w^2 v
    v=p*(1-p); S=np.linalg.inv((X*(w*v)[:,None]).T@X); H=(X@S)@(X*w[:,None]).T   # d p-hat = v_i H_ij e_j
    R=np.eye(len(w))-v[:,None]*H
    return 1-((w**2)@(R**2@v))/((w**2)@v)
n=2000
for name,wE in (("equal",1.),("strata weight 5 where risk is high",5.),("weight 20",20.)):
    for d in (8,):
        hi=rng.random(n)<.05; w=np.where(hi,wE,1.); W=rng.normal(size=(n,d)); p=np.where(hi,.6 if wE>1 else .05,.004 if wE>1 else .05)
        X=np.column_stack([np.ones(n),W]); y=rng.random(n)<p
        plan=(w*p).sum()*w.sum()/(w**2).sum(); own=(w*p).sum()**2/(w**2*p).sum(); K=w.sum()**2/(w**2).sum()
        print(f"{name}: rows Kish {K:.0f}, plain events {p.sum():.0f}, plan E {plan:.0f}, Kish of events {own:.0f}; d/m {d/K:.4f}, d/4E plan {d/4/plan:.4f}, own {d/4/own:.4f}; variance share lost {loss(w,p,X):.4f}")

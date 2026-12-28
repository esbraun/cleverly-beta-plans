"""X356 prototype: a Newton step along the directions the data inform. On the unit-diagonal Hessian, a direction is dropped when its eigenvalue is
below CUT of the largest, or when its score z (in SDs of that score) is at most SKIP."""
import numpy as np, sys
import cleverly.fluctuation.iterative as I
CUT=[1e-10];SKIP=[0.]
def step(hessian,gradient):
    d=np.sqrt(np.clip(np.diag(hessian),0,None));d=np.where(d>0,d,np.inf);R=hessian/np.outer(d,d)
    if not np.all(np.isfinite(R)): return None
    v,U=np.linalg.eigh(R);z=U.T@(gradient/d);k=v>CUT[0]*max(v[-1],1e-300)
    k&=np.abs(z)>SKIP[0]*np.sqrt(np.maximum(v,1e-300))
    s=(U[:,k]@(z[k]/v[k]))/d
    return s if np.all(np.isfinite(s)) else None
shipped=I._solve_step
def install(on=True):
    f=step if on else shipped
    for m in list(sys.modules.values()):
        if getattr(m,"__name__","").startswith("cleverly") and hasattr(m,"_solve_step"): m._solve_step=f

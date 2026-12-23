import sys, warnings; sys.path.insert(0,'/home/user/cleverly-tmle'); warnings.simplefilter("ignore")
import numpy as np
from cleverly.interventions import policy as P
from cleverly.interventions.base import _covariate_frame, lazy_frame
UN="UNNAMED"; TOL=1e-9
def shift_text(policy, dose, frame, upper, tol=TOL):
    if P.is_identity_policy(policy): return "natural course"
    try:
        br=P.policy_branches(policy)
        if len(br)!=1: return UN+"(random)"
        out=np.asarray(br[0][1].assign(dose, frame),float)
    except Exception as e: return UN+f"({type(e).__name__})"
    move=out!=dose
    if not move.any(): return UN+"(moves none)"
    d=(out-dose)[move]; d0=float(np.median(d))
    # relative tolerance: of d, or of the dose's magnitude
    if not np.all(np.abs(d-d0)<=tol*np.maximum(abs(d0),np.abs(dose[move]))): return UN+f"(sizes {d.min()}..{d.max()})"
    size=f"{d0:+.9g}"
    held=~move
    if not held.any(): return "shift "+size
    cap=getattr(policy,'cap',None); pre="shift "+size
    if cap is not None: U=np.full(dose.size,float(cap)); txt=f"{pre} capped at {cap:g}"
    else:
        U=upper(); 
        if U is None: return UN+"(held, no support)"
        txt="band-capped "+pre
    s=np.maximum(1,np.abs(U))*tol
    bad=(move&(dose+d0>U+s))|(held&(dose+d0<U-s))
    return txt if not bad.any() else UN+f"(held {bad.sum()} rows unexplained)"
def point(result, policy, tol=TOL):
    data=result.data; dose=np.asarray(data.treatment,float); rows=P.recorded_dose_rows(data)
    fr=lazy_frame(lambda:_covariate_frame(data))
    def upper():
        s=data.treatment_support
        return None if s is None else np.asarray(s.bounds(fr,data.n)[1],float)
    return shift_text(policy,dose,fr,upper,tol)
def node(result, regimen, t, tol=TOL):
    data=result.data; pol=regimen.plan[t-1]
    rows=np.asarray(data.uncensored_through(t-1)&data.event_free_through(t-1))
    dose=np.asarray(data.treatment,float)[:,t-1]
    fr=lambda:data.policy_frame(t)
    def upper():
        s=data.continuous_supports[t-1] if hasattr(data,'continuous_supports') else None
        return s
    return pol,rows,dose,fr

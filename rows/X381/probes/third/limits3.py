"""Hard inputs: constant and nearly constant scores, scores at the edge of the number range, zero-weight rows."""
import warnings, numpy as np
warnings.simplefilter("ignore")
from tests.unit.test_score_silent_cells import frame, pattern, assess, ec
from cleverly.exceptions import DataError
d=frame(pattern(1200,0.,1.)); B=d.S.to_numpy(); shipped=ec.score_assessment
def cap(d,scale,**k):
    h=[]; ec.score_assessment=lambda *a,**q:h.append((a,q)) or shipped(*a,**q)
    try: assess(d,scale,**k)
    finally: ec.score_assessment=shipped
    return h[0]
eps=2.**-52
S={"constant 1":(np.ones(1200),1),"noise of 1 rounding":(1+eps*B,eps),"noise of 8":(1+8*eps*B,8*eps),"noise of 32":(1+32*eps*B,32*eps),
   "1+1e-8 B":(1+1e-8*B,1e-8),"1+1e-12 B":(1+1e-12*B,1e-12),"ns stamp, hour":(1.7e18+3.6e12*B,3.6e12),"ns stamp, 0.1 ms":(1.7e18+1e5*B,1e5),
   "1e150":(1e150*B,1e150),"1e160":(1e160*B,1e160),"1e300":(1e300*B,1e300),"1e-150":(1e-150*B,1e-150),"1e-300":(1e-300*B,1e-300),"1e-310":(1e-310*B,1e-310)}
for scale in ("difference","log_ratio"):
    (f,D,sc),k=cap(d,scale)
    for name,(s,u) in S.items():
        try:
            with np.errstate(all="ignore"): a=shipped(f,D,{"S":s},**k)
            e,r=a["calibration[S]"],a["risk_difference"]
            print(f"{scale:10} {name:20} slope*unit {e.psi*u:.6f} ({e.plugin_std_error*u:.6f}) {e.inference} {e.support.label} | risk {r.psi:.4g} ({r.plugin_std_error:.4g}) {r.inference} {r.support.label}")
        except Exception as x: print(f"{scale:10} {name:20} {type(x).__name__}: {str(x)[:90]}")
    w=d.assign(wt=np.where(d.index%12==0,0.,1.+d.index%3))
    (f,D,sc),k=cap(w.assign(wt=np.where(w.wt==0,1e-300,w.wt)) if 0 else w,scale,weights="wt") if scale=="difference" else ((None,)*3,None)
    if f is None:
        try: (f,D,sc),k=cap(w,scale,weights="wt")
        except Exception as x: print("zero weight fit",str(x)[:90]); continue
    for v in (0.,.5,1e18):
        try: a=shipped(f,D,{"S":np.where(w.wt==0,v,w.S)},**k); e=a["calibration[S]"]; print(scale,"zero-weight rows hold",v,f"{e.psi:.8f} ({e.plugin_std_error:.8f})",a.span["rank"])
        except Exception as x: print(scale,"zero-weight rows hold",v,type(x).__name__,str(x)[:80])

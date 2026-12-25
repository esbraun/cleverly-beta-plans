import sys; MODE=sys.argv.pop(1)
src=open('proto_mode.py').read().split("C._HazardSelector.position=both")[0]; exec(src)
import numpy as np
r0,t0=fit()
class Pos: pass
rk={}
def position(self,plan,branch,train,terms,move,start,horizon,weights,n_steps):
    r=orig(self,plan,branch,train,terms,move,start,horizon,weights,n_steps)
    q,cv,it=fast(self,plan,branch,train,terms,start,horizon,weights,parts)
    return replace(r,loss=q-r.penalty)   # the rule sees the reduced risk
C._HazardSelector.position=position
r1,t1=fit(); same=True; mr=0
for k in r0.selection:
    a,b_=r0.selection[k],r1.selection[k]
    for f in a.__dataclass_fields__:
        u,v=getattr(a,f),getattr(b_,f)
        if isinstance(u,np.ndarray) and u.dtype.kind=="f": mr=max(mr,float(np.nanmax(np.abs(u-v)/(1e-300+np.abs(u)))) if u.size else 0)
        elif isinstance(u,np.ndarray): same&=bool((u==v).all())
        else: same&=(u==v) if f!="folds" else True
f0,f1=r0.to_frame(),r1.to_frame(); num=f0.select_dtypes("number")
print(json.dumps(dict(args=sys.argv[1:],same_selection=bool(same),max_rel_record=mr,estimates_bitwise=bool(num.equals(f1.select_dtypes("number"))))))

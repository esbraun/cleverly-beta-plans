from base import *
sys.path.append("tmle/tests/unit")
import test_hazard_limit_targets as t
d=t.panel().sample(frac=1,random_state=42).reset_index(drop=True)
orig=P.hz._limit_cells
def repair(x,r,j,h,cells):
    out=orig(x,r,j,h,cells)
    for c in out:
        if id(c.rows) not in P.CELL:
            w=x.weights/x.weights.mean()
            q=x.q[r]
            iv=P.RAWINV[id(x.inverse)][1][:,c.time-1,:]
            P.CELL[id(c.rows)]=(c.rows,P.order_(w,q,iv,np.ones_like(q)),w/len(w))
    return out
for kind in ["ship","new","repair"]:
    mode(kind=="ship")
    P.hz._limit_cells=repair if kind=="repair" else orig
    for x in (P.INFO,P.CELL,P.STATE,P.RAW,P.RAWINV,P.KEEP): x.clear()
    try:
        e=t.risk(t.fit(d,regs={"rule":t.RULE,"control":1},stopping="scaled_var",iterate="best",step_bound=1.))
        print(kind,e.psi,e.inference,e.plugin_std_error,P.INFO)
    except Exception as err: print(kind,type(err).__name__,str(err)[:70])

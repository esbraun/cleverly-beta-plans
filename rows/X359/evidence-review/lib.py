import numpy as np, sys, warnings; warnings.simplefilter("ignore"); sys.path.insert(0,"../evidence"); import measure as M, fixed as F
f,_=M.draw("two","continuous",1000,np.random.default_rng(5))
try: M.fit(f,"continuous","two",guard=("Q","g"),g_bounds=(.3,.7),**M.reduced("cubic")); print("bounds: fitted")
except Exception as e: print("active bound:",type(e).__name__,str(e)[:300])
r=M.fit(f,"continuous","two",guard=()); E=list(r.estimates.values())
o=F.fits(*F.prep(f,"two","continuous"),"cubic",("tmle",))["tmle"]; se=o[1].std(0,ddof=1)/np.sqrt(1000)
print("point lib-proto in SE",[(e.psi-b)/s for e,b,s in zip(E,o[0],se)],"SE lib/proto",[e.plugin_std_error/s for e,s in zip(E,se)])
try: M.fit(f,"continuous","two",guard=(),update_order="benkeser",max_outer=7); print("guard=() with update_order=benkeser, max_outer=7: fits today")
except Exception as e: print(type(e).__name__,e)
r=M.fit(f,"continuous","two",**M.reduced("cubic")); print("extra guard",r.extra["drtmle"].guard)
from cleverly.estimators.reduced import ReducedSet
q=next(iter(r.fluctuations.values())).reduction.reduced
for v in(np.nan,):
    try: ReducedSet(q.qr,q.gr1,np.full_like(q.gr2,v),q.arms,q.g_bounds)
    except Exception as e: print("gr2 absent:",type(e).__name__,e)

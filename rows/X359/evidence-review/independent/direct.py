import sys,warnings
sys.path.append("plans/rows/X359/evidence")
import measure as m
import numpy as np
warnings.filterwarnings("ignore")
f,_=m.draw("two","continuous",1000,np.random.default_rng(359))
cfg=dict(guard=("Q",),**m.reduced("linear"))
r=m.fit(f,"continuous","two",**cfg)
for b in [(.01,.99),(.3,.7)]:
    print(np.sum((f.p1<b[0])|(f.p1>b[1])))
    for direct in [False,True]:
        try:
            if direct:
                d,_=r.estimator.retarget(r.data,r.nuisance,
                    estimands=("cate_projection",),g_bounds=b,g_bounds_conditional=b)
            else:
                d=m.fit(f,"continuous","two",g_bounds=b,**cfg).estimates
            print(direct,[round(float(e.psi),5) for e in d.values()])
        except Exception as exc:
            print(direct,type(exc).__name__,str(exc)[:90])

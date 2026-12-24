# where the longitudinal shortfall sits: by the fewest V=1 followers of a regimen, one node's exact counts
import warnings; warnings.simplefilter("ignore"); import numpy as np, laws as L, proto, sys
rng=np.random.default_rng([5,int(sys.argv[1])]); R=[]
for r in range(450):
    d=L.draw2(rng,1,12,0,0)
    try: f=L.long_fit(d,'lmsm',2,0); q=proto.rule()
    except Exception: continue
    v=d[d.V==1]; c=[int(((v.A1==a)&(v.A2==b)).sum()) for a,b in ((0,0),(1,0),(1,1))]
    e=list(f.estimates.values())[3]; R.append((min(c),e.psi,q[3]["plain"],q[3]["se"],q[3]["d"]))
np.save(f"diag{sys.argv[1]}.npy",np.array(R))

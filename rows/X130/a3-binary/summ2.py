import json, sys, numpy as np
from scipy.stats import norm
R=400
rows=[json.loads(l) for f in sys.argv[1:] for l in open(f)]
def det(b,U,edge=0.2):
    h=1.96*np.sqrt(1/R+U); return norm.cdf((b-h-edge)*np.sqrt(R)), norm.cdf((-b-h-edge)*np.sqrt(R))
for c in sorted(set(r["config"] for r in rows)):
    rs=[r for r in rows if r["config"]==c]
    print(c, "k=",len(rs))
    for p in ("P-mis","P-qg","P-ok","P-ok2","P-ref"):
        b=np.array([r["res"][p]["ate"]["bias"] for r in rs]); U=np.array([r["res"][p]["ate"]["U"] for r in rs])
        up,dn=det(b,U); up0,dn0=det(b,0*U); upx,dnx=det(b,0.78**2*U)
        print(f"  {p:6s} mean {b.mean():+.2f} sd {b.std(ddof=1):.2f} sqrtU {np.sqrt(U).mean():.2f} | U: up {up.mean():.2f} dn {dn.mean():.2f} | 0.78U: up {upx.mean():.2f} dn {dnx.mean():.2f} | noU: up {up0.mean():.2f} dn {dn0.mean():.2f}")

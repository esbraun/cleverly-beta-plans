import json, sys, glob
import numpy as np
from scipy.stats import norm
R = 400
def det(bias, U, widen=True, edge=0.2, z=1.96):
    h = z * np.sqrt(1 / R + (U if widen else 0))
    up = norm.cdf((bias - h - edge) * np.sqrt(R)); dn = norm.cdf((-bias - h - edge) * np.sqrt(R))
    return up, dn
rows = [json.loads(l) for f in sys.argv[1:] for l in open(f)]
est = "ate"
cfgs = sorted(set(r["config"] for r in rows), key=lambda c: [r["config"] for r in rows].index(c))
for est in ("ate", "logrr", "logor", "arm1", "arm0"):
    print("== estimand", est)
    for c in cfgs:
        rs = [r for r in rows if r["config"] == c]
        line = f"{c:12s} k={len(rs):3d} "
        for p in ("P-mis", "P-qg", "P-ok", "P-ok2"):
            b = np.array([r["res"][p][est]["bias"] for r in rs]); U = np.array([r["res"][p][est]["U"] for r in rs])
            up, dn = det(b, U); up0, dn0 = det(b, U, widen=False)
            if p == "P-mis":
                line += f"| {p} mean {b.mean():.2f} sd {b.std(ddof=1):.2f} sqrtU {np.sqrt(U).mean():.2f} det(U) {up.mean():.2f} det(noU) {up0.mean():.2f} wrong {dn.mean():.2f} "
            else:
                line += f"| {p} mean {b.mean():+.2f} sd {b.std(ddof=1):.2f} sqrtU {np.sqrt(U).mean():.2f} FA(U) {(up+dn).mean():.2f} FA(noU) {(up0+dn0).mean():.2f} "
        print(line)
    if est == "ate":
        print("plug-in (outcome-only) bias, P-mis / P-qg / P-ok:")
        for c in cfgs:
            rs = [r for r in rows if r["config"] == c]
            print(f"  {c:12s}", [ (p, round(np.mean([r['res'][p]['ate']['plugin'] for r in rs]),2), round(np.std([r['res'][p]['ate']['plugin'] for r in rs]),2)) for p in ("P-mis","P-qg","P-ok")])

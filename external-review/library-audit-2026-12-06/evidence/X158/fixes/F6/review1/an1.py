import glob, json, sys
from collections import defaultdict
import numpy as np
d = defaultdict(lambda: defaultdict(list))
for f in sorted(glob.glob(sys.argv[1] + "/*.jsonl")):
    for l in open(f):
        r = json.loads(l)
        for x in r["rows"]:
            d[r["cell"]][(x["h"], x["a0"])].append(x)
z=1.959964
for cell, pairs in d.items():
    print(cell)
    for k, xs in pairs.items():
        T=np.array([x["T"] for x in xs]); R=len(xs)
        g=lambda m: np.array([x[m] for x in xs])
        tm,os_,wt=g("tmle"),g("os"),g("wtmle"); tse,ose,wse=g("tmle_se"),g("os_se"),g("wtmle_se")
        cw=np.abs(wt-T)<=z*wse; co=np.abs(os_-T)<=z*ose; cwo=np.abs(wt-T)<=z*ose
        # paired diff MCSE
        dd=co.astype(float)-cw; 
        print(f"  {k} sd w/os {wt.std()/os_.std():.3f} se w/os {wse.mean()/ose.mean():.3f} medSEratio {np.median(wse/ose):.3f} | cov os {co.mean():.3f} w {cw.mean():.3f} w@osSE {cwo.mean():.3f} | os-w {dd.mean():+.3f} (paired mcse {dd.std()/np.sqrt(R):.3f}) | (w-os)/osse mean {np.mean((wt-os_)/ose):+.3f} sd {np.std((wt-os_)/ose):.3f} ; (t-os)/osse mean {np.mean((tm-os_)/ose):+.3f} sd {np.std((tm-os_)/ose):.3f}")

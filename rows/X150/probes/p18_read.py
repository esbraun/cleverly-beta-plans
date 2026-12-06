import json, sys, numpy as np
sys.argv=[sys.argv[0]]+sys.argv[1:]
from _law import *
rng=np.random.default_rng(123); Wt=rng.normal(size=(2_000_000,P))
q1,q0,gt=Q_bin(1,Wt),Q_bin(0,Wt),g_true(Wt); m1,m0=q1.mean(),q0.mean()
truth={"ate":m1-m0,"rr":m1/m0,"or":(m1/(1-m1))/(m0/(1-m0)),"att":((q1-q0)*gt).mean()/gt.mean(),"atc":((q1-q0)*(1-gt)).mean()/(1-gt).mean(),"ey[0]":m0,"ey[1]":m1}
for f in sys.argv[1:]:
    rows=[json.loads(l) for l in open(f)]
    errs=[r for r in rows if "error" in r]
    print(f, "reps",len(rows),"errors",len(errs), errs[:1])
    rows=[r for r in rows if "error" not in r]
    for k,t in truth.items():
        key=[x for x in rows[0] if x==k or x.replace(".0","")==k]
        if not key: continue
        a=np.array([r[key[0]] for r in rows])
        cov=np.mean((a[:,1]<=t)&(t<=a[:,2])); b=a[:,0].mean()-t; mcse=a[:,0].std(ddof=1)/np.sqrt(len(a))
        sdr=a[:,3].mean()/a[:,0].std(ddof=1) if k not in("rr","or") else np.nan
        alarm= cov<0.90 or (abs(b)>4*mcse and abs(b)>0.05)
        print(f"  {k:6s} truth {t:.4f} cov {cov:.3f} bias {b:+.4f} (mcse {mcse:.4f}) se/sd {sdr:.3f} {'ALARM' if alarm else ''}")

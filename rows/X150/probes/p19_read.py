import json, sys, numpy as np
from _law import *
rng=np.random.default_rng(123); Wt=rng.normal(size=(2_000_000,P))
q=[Q_bin(a,Wt) for a in range(3)]; G=g_multi(Wt); gt=g_true(Wt); m=[x.mean() for x in q]
T={"cont":{"ate":1.5,"att":1.5,"atc":1.5},
   "cb":{"ate":m[1]-m[0],"rr":m[1]/m[0],"att":((q[1]-q[0])*gt).mean()/gt.mean()},
   "arm3":{"ate[1.0 vs 0.0]":m[1]-m[0],"ate[2.0 vs 0.0]":m[2]-m[0],"ey[0.0]":m[0],"ey[1.0]":m[1],"ey[2.0]":m[2],"rr[1.0 vs 0.0]":m[1]/m[0],"rr[2.0 vs 0.0]":m[2]/m[0],
           "att[1.0 vs 0.0]":((q[1]-q[0])*G[:,1]).mean()/G[:,1].mean(),"att[2.0 vs 0.0]":((q[2]-q[0])*G[:,2]).mean()/G[:,2].mean()}}
S=sys.argv[1]
for w,truth in T.items():
    rows=[json.loads(l) for l in open(f"{S}/smoke_{w}.jsonl")]
    errs=[r for r in rows if "error" in r]; rows=[r for r in rows if "error" not in r]
    print(w,"reps",len(rows),"errors",len(errs),errs[:1])
    for k,t in truth.items():
        if k not in rows[0]: print("  missing",k,list(rows[0])); continue
        a=np.array([r[k] for r in rows]); cov=np.mean((a[:,1]<=t)&(t<=a[:,2])); b=a[:,0].mean()-t; mcse=a[:,0].std(ddof=1)/np.sqrt(len(a))
        print(f"  {k:16s} truth {t:.4f} cov {cov:.3f} bias {b:+.4f} (mcse {mcse:.4f}) {'ALARM' if cov<0.90 or (abs(b)>4*mcse) else ''}")

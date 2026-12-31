"""Repaired median interval against main's median, ONE split of the same data on main, and the true SE."""
import sys,warnings,json,numpy as np
warnings.filterwarnings("ignore")
from dataclasses import replace
from reproduce import fit,contrast
from trial import oracle
kind,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
for i in range(a,b):
    f,t=fit(i,kind);k,e=contrast(f);P=[r.estimates[k] for r in f.repeats]
    v=np.median([p.variance+p._added+(p.psi-e.psi)**2 for p in P]);z=replace(e,variance=v,skew_interval=True)
    L=lambda q:q[1]-q[0]
    cand=[L(p.ci) for p in P]
    print(json.dumps(dict(i=i,kind=kind,vs_main=L(z.ci)/L(e.ci),vs_one=L(z.ci)/L(P[0].ci),vs_max=L(z.ci)/max(cand),vs_true=L(z.ci)/(2*1.96*oracle(kind,.1)**.5),main_true=L(e.ci)/(2*1.96*oracle(kind,.1)**.5),hit0=int(e.ci[0]<=t<=e.ci[1]),hit=int(z.ci[0]<=t<=z.ci[1]))),flush=True)

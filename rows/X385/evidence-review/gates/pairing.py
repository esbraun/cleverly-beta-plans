"""adaptive-iptw-pairing, left out by the list: flagged draws of the rule and the stochastic regime on law PD, RM and MA."""
import numpy as np
from collections import Counter
from tests.studies import canonical_adaptive_iptw_pairing as m
for s,sc in m.SCENARIOS.items():
    keys=m.STUDY.scenarios[s]; 
    if not any("regime" in k or "[d" in k for k in keys): continue
    c=Counter(); mn=10**9
    N=m.STUDY.replicates if isinstance(m.STUDY.replicates,int) else m.STUDY.replicates[s]
    for j in range(N):
        f=m.draw_scenario(s,m.STUDY.n_of(s),j)[0]; a=f["A"].to_numpy(); y=f["Y"].to_numpy().astype(float); w=f["W1"].to_numpy()>0 if "W1" in f else f["W"].to_numpy()!=0
        ok=np.isfinite(y)
        if "Delta" in f: ok&=f["Delta"].to_numpy()==1
        for b in np.unique(a):
            z=y[ok&(a==w)&(a==b)]; 
            if len(z): mn=min(mn,len(z)); c["flat"]+=np.ptp(z)==0
    print(s,"n",len(f),"draws",N,"flagged",int(c["flat"]),"smallest level",mn,keys[:3],flush=True)

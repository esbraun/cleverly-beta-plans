import os
os.environ.setdefault("OMP_NUM_THREADS","1")
import sys
sys.path.insert(0, "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06/evidence/X158/studies/a1")
import numpy as np
from law import CELLS
import truths as T, driver as D
from cleverly.dose_response import density_breaks
from cleverly.learners.density import bin_edges, default_density_bins
cell=CELLS[sys.argv[1]]; R=int(sys.argv[2]); first=cell.seeds[0]; z=1.959964
acc={}
for r in range(R):
    frame=cell.sample(first+r); n=cell.n; a=frame["A"].to_numpy(); y=frame["Y"].to_numpy(); curve=cell.curve()
    rule=curve.quadrature(density_breaks(bin_edges(a, default_density_bins(n)))); keep=np.flatnonzero(rule.used())
    nodes=rule.nodes[keep]; weights=rule.weights[:,keep]; g0=T.true_density(cell.name, frame)
    g_obs=g0(a); q_obs=D._q(cell,frame,a); q_nodes=D._q(cell,frame,nodes[None,:])
    for p,(h,a0) in enumerate(curve.pairs):
        wt=weights[p]; u=wt!=0; W=wt[u]; w_obs=curve.weight(h,a0,a); w_nodes=curve.weight(h,a0,nodes[u])
        H=D._clever(w_obs,g_obs); qn=q_nodes[:,u]; plug=qn@W
        e=np.mean(H*(y-q_obs))/np.mean(w_obs*H)
        integ=plug+e*(W@w_nodes); psi=integ.mean()
        icS=integ-psi+H*(y-q_obs-e*w_obs); icQ=integ-psi+H*(y-q_obs)
        t=T.truth(cell.name,h,a0)
        for k,se in (("lin_w@Q*",icS.std(ddof=1)),("lin_w@Q",icQ.std(ddof=1))):
            acc.setdefault((h,a0,k),[]).append(abs(psi-t)<=z*se/np.sqrt(n))
for k,v in acc.items(): print(k, round(np.mean(v),3), len(v))

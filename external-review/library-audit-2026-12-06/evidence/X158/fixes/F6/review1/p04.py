import os
os.environ.setdefault("OMP_NUM_THREADS","1")
import sys, json
sys.path.insert(0, "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06/evidence/X158/studies/a1")
import numpy as np
from scipy.special import expit, logit
from law import CELLS
import truths as T, driver as D
from cleverly.dose_response import density_breaks, target_pair
from cleverly.learners.density import bin_edges, default_density_bins
cell=CELLS[sys.argv[1]]; R=int(sys.argv[2]); first=cell.seeds[0]
res=[]
for r in range(R):
    frame=cell.sample(first+r); n=cell.n; a=frame["A"].to_numpy(); y=frame["Y"].to_numpy(); curve=cell.curve()
    rule=curve.quadrature(density_breaks(bin_edges(a, default_density_bins(n)))); keep=np.flatnonzero(rule.used())
    nodes=rule.nodes[keep]; weights=rule.weights[:,keep]; g0=T.true_density(cell.name, frame)
    g_obs=g0(a); g_nodes=g0(nodes[None,:]); q_obs=D._q(cell,frame,a); q_nodes=D._q(cell,frame,nodes[None,:])
    row=[]
    for p,(h,a0) in enumerate(curve.pairs):
        if a0 not in (4.0,4.25): continue
        wt=weights[p]; u=wt!=0; W=wt[u]
        w_obs=curve.weight(h,a0,a); w_nodes=curve.weight(h,a0,nodes[u])
        H=D._clever(w_obs,g_obs); Hn=D._clever(w_nodes[None,:],g_nodes[:,u]); qn=q_nodes[:,u]
        rt=target_pair(y,q_obs,qn,H,Hn,W,np.ones(n)); e=rt.epsilon
        os_=np.mean(qn@W + H*(y-q_obs)); se=np.std(qn@W + H*(y-q_obs),ddof=1)/np.sqrt(n)
        s2o=q_obs*(1-q_obs); s2n=qn*(1-qn)
        t1=e*np.mean((Hn*s2n)@W - H**2*s2o)
        t2=e**2/2*np.mean((Hn**2*s2n*(1-2*qn))@W - H**3*s2o*(1-2*q_obs))
        row.append([np.max(np.abs(e*Hn)), np.mean(np.abs(e*Hn)@np.abs(W)>0.5), (rt.psi-os_)/se])
    res.append(row)
res=np.array(res)
for j in range(res.shape[1]):
    x=res[:,j,:]; print(j, "median max|eps H_node|", np.median(x[:,0]), "q90", np.quantile(x[:,0],0.9), "frac rows w/ node-avg|epsH|>0.5", x[:,1].mean())

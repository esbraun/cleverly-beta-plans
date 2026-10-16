import numpy as np, pandas as pd
d="/home/claude/cleverly-beta-plans/reviews/25a/"
for n in (2000, 8000):
    e=pd.read_csv(f"{d}ic_probe_{n}.csv.gz"); k=pd.read_csv(f"{d}ic_probe_known_{n}.csv.gz")
    m=e.merge(k,on=["seed","name"],suffixes=("_est","_known"))
    for nm,p in m.groupby("name"):
        r=p.se_est/p.se_known; dpsi=p.psi_est-p.psi_known
        print(n, nm, "pairs",len(p),"mean se_est/se_known %.4f (se %.4f)"%(r.mean(), r.std()/np.sqrt(len(r))), "corr psi %.3f"%np.corrcoef(p.psi_est,p.psi_known)[0,1], "sd est/known %.3f"%(p.psi_est.std()/p.psi_known.std()))

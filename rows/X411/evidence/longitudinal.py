"""Longitudinal arm mean, three visits and three levels: does the miss end at 40 clusters? Run from a cleverly-tmle checkout: python longitudinal.py 300"""
import sys,warnings; warnings.filterwarnings("ignore"); sys.path.insert(0,".")
import numpy as np
from joblib import Parallel,delayed
from tests.studies import few_cluster_longitudinal_designs as S, clustered_panel_laws as law
def one(d,j,s):
    D=law.DESIGNS_BY_NAME[d]; f=law.draw(D,j,"equal40",s); r,_=S.fit_draw(D,f,j,"ltmle_in_sample","known")
    A=f[[f"A{i}" for i in range(1,D.nodes+1)]].to_numpy(float); m=np.all(A==0,1)
    y=[c for c in f.columns if c.startswith("Y")][-1]; ev=f.loc[m,y].sum()
    fit=[v for q,v in r.fits.items() if "never" in str(q)][0]
    e=[v for n,v in r.estimates.items() if n.startswith("ey") and "never" in n][0]; t=S.level_truth(D,"never",None,D.nodes)
    return fit.effective_n,ev,m.sum()-ev,e.ci is not None and e.ci[0]<=t<=e.ci[1]
R=int(sys.argv[1])
for j in (39,60,100,200):
    a=np.array(Parallel(4)(delayed(one)("k3_l3_none_end",j,s) for s in range(R)),float); b=np.minimum(a[:,1],a[:,2])
    line=[f"J={j}",f"eff rows {np.median(a[:,0]):.0f}",f"cover {a[:,3].mean():.3f}"]
    for lo,hi in((0,20),(20,40),(40,60),(60,1e9)):
        q=(a[:,0]>=lo)&(a[:,0]<hi)&(b>=10)
        if q.sum()>20: line.append(f"[{lo},{hi:g}) n={q.sum()} {a[q,3].mean():.3f}")
    print(" | ".join(line),flush=True)

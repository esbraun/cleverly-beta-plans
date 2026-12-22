import warnings; warnings.simplefilter("ignore")
import sys; sys.path.insert(0,".")
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[k]="1"
import collections, numpy as np
from cleverly.inference.cluster import _arms_vary_by_cluster as gate
from tests.studies import clustered_in_sample_tmle as s, clustered_few_cluster_properties as p
K=lambda w:w.sum()**2/(w**2).sum()
def width(f,cl,d=3):
    c=np.unique(f[cl],return_inverse=True)[1]; z=np.bincount(c).astype(float); a=f["A"].to_numpy()
    fire=gate([a==0,a==1],c,z); k=K(z)
    if fire: r=d/k; past=r>.02 and not(d<=3 and k>=40-1e-9)
    else: past=(d/len(f)>.02) or (d/k>.20)
    return fire,past,k,(not fire and d/k>.20)
R=int(sys.argv[1])
def run(tag,f,fit,cl):
    c=collections.Counter(); g=[]
    for i in range(R):
        fr=f(i); w=width(fr,cl); e=fit(fr)
        for n,v in e.items(): c[(n if n=="ate" else "arms/ratio",v.support.row,v.support.label,"PAST" if w[1] else "ok","fires" if w[0] else "silent")]+=1
        g.append((w[0],w[1],w[2],w[3]))
    g=np.array(g,float); print(tag,"fires %.2f past %.2f past-by-cap %.2f Kish min %.1f mean %.1f"%(g[:,0].mean(),g[:,1].mean(),g[:,3].mean(),g[:,2].min(),g[:,2].mean()))
    for k,v in sorted(c.items(),key=str): print("     ",k,v)
for law in s.LAWS:
    for J in (40,60,100):
        run(f"{law} J{J}",lambda i:s.draw(law,J,50000+i),lambda fr:s.fit_result(fr).estimates if hasattr(s.fit_result(fr),"estimates") else s.fit_result(fr),"cluster")
for law in ("equal10","unequal_informative"):
    for J in (10,20,30):
        try: run(f"few {law} J{J}",lambda i:p.draw(law,J,50000+i),lambda fr:{"ate":p.fit_estimate("tmle_in_sample",fr,J)},"cluster")
        except Exception as e: print("few",law,J,repr(e)[:200])

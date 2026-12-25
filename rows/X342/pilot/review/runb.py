import sys,time,numpy as np
from joblib import Parallel,delayed
import libb
def show(nm,o,names):
    x=np.array(o,float)
    print(nm,len(o),*("%s cov %.4f ratio %.3f sup %.2f;"%(q,x[:,i,0].mean(),x[:,i,2].mean()/x[:,i,1].std(ddof=1),x[:,i,3].mean()) for i,q in enumerate(names)),flush=True)
P=Parallel(3)
for J,k in ((140,40),(110,41)): show(f"whole {k}/{J}",P(delayed(libb.whole)(J,k,s) for s in range(3000)),("ate","ey1","ey0","rr","or"))
for law,J in (("equal10_arms",60),("equal10_arms",40),("unequal_informative",60),("unequal_crt",60)): show(f"current code {law} {J}",P(delayed(libb.old)(law,J,s) for s in range(3000)),tuple(libb.K.law_truth(law)))

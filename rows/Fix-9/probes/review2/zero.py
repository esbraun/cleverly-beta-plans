import sys; sys.path.insert(0,'/home/user/cleverly-tmle/src'); sys.path.insert(0,'.')
import numpy as np, recon
e=np.arange(7.0)
occ=np.ones(6,bool)
for floor in [0.0,1e-12,1e-6]:
    p=np.array([[0.25,0.25,0.25,0.25-2*floor,floor,floor]])
    v=np.array([0.5,2.5,3.1,3.5,3.9,4.5])
    out=[float(recon.cpoly(p,e,np.array([x]),occ)[0]) for x in v]
    print("floor",floor,"reading",["%.3g"%o for o in out],"truth 0.25 on [0,4)")

import sys; sys.path.insert(0,'/home/user/cleverly-tmle/src'); sys.path.insert(0,'.')
import numpy as np, recon
e=np.arange(7.0); occ=np.ones(6,bool)
x=np.linspace(0,6,600001)[:-1]+5e-6
for floor in [0.0,1e-12]:
    p=np.array([[0.25,0.25,0.25,0.25-2*floor,floor,floor]])
    d=recon.cpoly(np.repeat(p,x.size,0),e,x,occ)
    tot=d.sum()*1e-5
    binm=[d[(x>=k)&(x<k+1)].sum()*1e-5 for k in range(6)]
    print("floor",floor,"integral %.4f"%tot,"bin masses",["%.3g"%b for b in binm], "max at x=%.4f val %.3g"%(x[d.argmax()],d.max()))
    for it in [20,100,1000]:
        s=recon.segment_slopes(p,e,occ,iters=it,limiter="central")
        print("  iters",it,"slopes",np.round(s[0],2))

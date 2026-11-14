import sys; sys.path.insert(0,'.')
import numpy as np, recon
e=np.array([0,.3,.5,1.2,1.4,2.5,2.7,4.]); occ=np.ones(7,bool)
for s,it in [(-1.3,20),(-16,20),(-16,50),(-16,100)]:
    F=lambda x: np.exp(s*x)
    p=np.diff(F(e))/np.diff(F(e)).sum(); p=p[None,:]
    x=np.linspace(1e-6,4-1e-6,20001)
    g=recon.cpoly(np.repeat(p,x.size,0),e,x,occ,iters=it)
    tr=s*np.exp(s*x)/(np.exp(s*4)-1)
    print(s,it,"max rel err %.2e"%np.max(np.abs(g/tr-1)))

import numpy as np
from scipy.optimize import brentq
rng=np.random.default_rng(0); N=4_000_000
looks=np.array([1000,2000,3000,5000,8000])/8000
inc=rng.standard_normal((N,5))*np.sqrt(np.diff(np.r_[0,looks])); W=np.cumsum(inc,1); Z=W/np.sqrt(looks)
for cp in (3.29,3.89):
    early=(Z[:,:4]>=cp).any(1)
    def tot(zfin): return (early|(Z[:,4]>=zfin)).mean()
    print(cp, "total at 2.576:", tot(2.576), " final z for 0.005:", brentq(lambda z: tot(z)-0.005, 2.5,3.0))
# boundary G1 drift 8.49: fail prob fixed vs sequential (futility at looks>=3000 at -3.29)
drift=8.49
Zb=(drift*looks+W)/np.sqrt(looks)
zfin=brentq(lambda z: ((Z[:,:4]>=3.29).any(1)|(Z[:,4]>=z)).mean()-0.005,2.5,3.0)
early=(Zb[:,:4]>=3.29).any(1); fut=(Zb[:,2:4]<=-3.29).any(1)
print("final z",zfin,"boundary fail seq",((~early)&(fut|(Zb[:,4]<zfin))).mean(),"fixed",(Zb[:,4]<2.576).mean())

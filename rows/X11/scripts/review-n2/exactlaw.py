import numpy as np
from scipy.special import expit
w1=np.linspace(-1,1,200001); 
tot={}
for w2 in (0.,1.):
    g1=expit(0.3*w1-0.2*w2); g0=1-g1; d=(0.1+w1>0)
    gd=np.where(d,g1,g0)
    q=lambda a: expit(0.2+0.5*w1-0.3*w2+a*(0.1+w1))
    sig2=np.where(True, g1*q(1)*(1-q(1))+g0*q(0)*(1-q(0)),0)
    for k,v in {"nu2":1/gd,"sup":np.maximum(1/g1,1/g0),"static0":np.where(d,1/g1+1/g0,0),"M":1/g1+1/g0-1,"sig2":sig2}.items():
        tot[k]=tot.get(k,0)+0.5*np.trapezoid(v,w1)/2
print({k:round(v,4) for k,v in tot.items()}, "natural-course nu2_c", round(tot["nu2"]-1,4))

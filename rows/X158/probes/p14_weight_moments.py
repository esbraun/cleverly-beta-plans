import numpy as np
from cleverly.dose_response import equivalent_kernel
from scipy.stats import norm
rng=np.random.default_rng(1); M=400000
def moments(mean, sd, support, h, a0, n):
    x,wq=np.polynomial.legendre.leggauss(400)
    lo,hi=max(a0-h,support[0]),min(a0+h,support[1])
    a=0.5*(hi-lo)*x+0.5*(hi+lo); da=0.5*(hi-lo)*wq
    w=equivalent_kernel(a,a0,h,support)
    # E|H|^k = int |w|^k E_W[g^{1-k}] da
    out=[]
    for k in (1,2,3,4):
        Eg=np.array([np.mean(norm.pdf(ai,mean,sd)**(1-k)) for ai in a])
        out.append(np.sum(np.abs(w)**k*Eg*da))
    m1,m2,m3,m4=out
    kish=n*m1**2/m2
    return round(kish), round(m3/m2**1.5/np.sqrt(n),3), round(m4/m2**2/n,3), round(w.min(),3), round(w.max(),3)
W1=rng.normal(size=M); W2=rng.binomial(1,.4,M)
am=2.5+0.6*W1-0.5*W2
print("alarm law")
for h in (0.8,1.2):
  for n in (1000,2000,4000): print(h,4.0,n,moments(am,1.0,(0.5,4.5),h,4.0,n))
print("alarm interior", moments(am,1.0,(0.5,4.5),0.8,2.5,2000))
W=rng.normal(size=(M,3)); rm=2.5+0.7*np.tanh(W[:,0])+0.4*np.tanh(W[:,1]-W[:,2])
print("registered law")
for h,a0,n in [(0.25,4.5,2000),(0.5,4.75,2000),(1.0,5.0,2000),(0.5,5.0,4000),(0.8,4.75,2000),(1.5,5.0,1000),(0.5,4.75,1000),(0.25,4.75,2000)]:
  print(h,a0,n,moments(rm,1.5,(0,5),h,a0,n))

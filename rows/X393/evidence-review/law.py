import numpy as np
from scipy.special import expit,logit
rng=np.random.default_rng(393)
p=rng.binomial(96,.5,(100000,2))/96
p[:32]=np.random.default_rng(393).binomial(1,.5,(32,16,2,6)).mean((1,3))
m=p.mean(1)
x=p[:,1]-p[:,0]
d=x*.49
for _ in range(6):
    u,v=m+d/2,m-d/2
    k=2/(192*.04)
    d-=(d+k*(logit(u)-logit(v))-x)/(1+k*(1/u/(1-u)+1/v/(1-v))/2)
s=np.sign(x)*np.sqrt(2)*1e-5
z=expit(logit(u)+s)-expit(logit(v)-s)
for a in (x,z):
    print('variance SD mean',np.round([a.var(),a.std(),a.mean()],8))
print('max gap',np.max(abs(z[:32]-np.loadtxt('scratch/mainTrue.txt')[:,0])))
for b in ['False','True']:
    f=np.loadtxt('scratch/main'+b+'.txt')
    t=np.loadtxt('scratch/trial'+b+'.txt')
    print(b,'changed SE',sum(t[:,1]!=f[:,1]),'over 50% up',sum(t[:,1]>1.5*f[:,1]))

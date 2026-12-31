"""Part A of the plan, closed form, development seed 408993: chance that a gate misses although no rule is involved.
Multinomial counts as in oracle.py; R full samples per cell."""
import numpy as np
from scipy.stats import binom
R=60000
V=np.array([[0+1,1,1,1,0],[1,0,1,0,0],[1,-1,1,-1,0],[0,0,1,1,0],[2,2,1,1,0]],float).T   # T2,P2,P2-Q2,T2-T1,RMST
name=["T2","P2","P2-Q2","T2-T1","R","d:T2","d:P2","d:P2-Q2","d:T2-T1","d:R"]; gated=[1,2,3,6,8]
ok=1.
for n in (100,600,2000):
 for h in (.2,.7):
  for s in (.5,.1):
   for dm in (1,3):
    g=np.random.default_rng([408993,n,int(h*10),int(s*10),dm])
    pr=lambda a,b:np.array([a*s,a*(1-s),(1-a-b)*s,(1-a-b)*(1-s),b])
    p,q=pr(h,2*dm/n),pr(.1,.72); hit=np.zeros(10); u=0
    while u<R:
        x=g.multinomial(n,np.r_[p,q,q,p]/4,20000).reshape(-1,4,5); x=x[x[:,[0,3],4].sum(1)==0]; u+=len(x)
        c=x.sum(2); mass=c.reshape(-1,2,2).sum(2)/n; mu=(x@V)/c[:,:,None]; var=(x@(V*V))/c[:,:,None]-mu**2; z=var/c[:,:,None]
        for dif in (0,1):
            m=mu[:,[0,3]] if not dif else np.stack([mu[:,0]*0,mu[:,3]-mu[:,2]],1); L=(mass[:,:,None]*m).sum(1)
            w=(mass[:,:,None]**2*z[:,[0,3]]).sum(1) if not dif else mass[:,1,None]**2*(z[:,3]+z[:,2])
            se=np.sqrt(np.maximum(0,w+(mass[:,:,None]*(m-L[:,None])**2).sum(1)/n)); t=(p if not dif else (p-q)/2)@V
            hit[5*dif:5*dif+5]+=(abs(L-t)<=1.959964*se+1e-15).sum(0)
    cv=hit/u; need=1600 if n==100 else 1800
    miss=[binom.cdf(need-1,2000,cv[i]) for i in gated]; ok*=1-max(miss)
    print(n,h,s,dm,"gated",*[f"{name[i]} {cv[i]:.4f}" for i in gated],"max miss %.4f"%max(miss),flush=True)
print("P(some gate missed by chance), one worst gate per cell: %.4f"%(1-ok))

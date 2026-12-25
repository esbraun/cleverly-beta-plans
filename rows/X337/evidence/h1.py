"""Horizon 1 of cell D: one cause at the first visit is a point fluctuation per arm. True hazard, constant propensity. K multiplies the first-visit hazard."""
import sys,numpy as np
n,K,R,sd=int(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); q=np.random.default_rng(sd)
h=lambda a,w:np.minimum(K*np.exp(-8+1.3*w+.5*a),.5); ex=lambda x:1/(1+np.exp(-x))
def r(E,N): return 5e-4 if E==0 else E/N/(np.sqrt(E)*max(1,np.log(E)))
W=np.clip(np.random.default_rng(1).normal(size=4*10**6),-3,3); T=[h(a,W).mean() for a in (1,0)]; Z=[]; ev=[]
for s in range(R):
    w=np.clip(q.normal(size=n),-3,3); A=q.random(n)<ex(w); Y=q.random(n)<h(A,w); o=[]
    ar=[A,~A]; E=[Y[m].sum() for m in ar]; ev.append(E); fl=min(5e-4,*(r(e,m.sum()) for e,m in zip(E,ar)))
    for f in (5e-4,fl):
        for a,m,e in zip((1,0),ar,E):
            p=np.maximum(h(a,w),f)
            if e==0: o.append(0.); continue
            for _ in range(60):  # re-clip after every step, as the solver does
                x=p[m]; g=e-x.sum()
                if abs(g)<1e-7*e: break
                p=np.maximum(ex(np.log(p/(1-p))+np.clip(g/(x*(1-x)).sum(),-2,2)),f)
            o.append(p.mean())
    Z.append(o)
Z=np.array(Z); print(n,K,R,"events",np.mean(ev,0).round(1),"bias/SD now",[round((Z[:,i].mean()-T[i])/Z[:,i].std(),3) for i in (0,1)],"rule",[round((Z[:,i+2].mean()-T[i])/Z[:,i+2].std(),3) for i in (0,1)])

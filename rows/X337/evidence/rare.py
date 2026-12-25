import sys; from repro import *
w=np.clip(np.random.default_rng(0).normal(size=4*10**6),-3,3)
t=[qfun(1.,w,"rare").mean(),qfun(0.,w,"rare").mean()]; t.append(t[0]-t[1])
kw={} if len(sys.argv)<2 else dict(alpha=1-1e-9)
R=np.array(Parallel(4)(delayed(one)(50000,"rare",1,True,s,**kw) for s in range(16)) if 0 else [one(50000,"rare",1,True,s,**kw)[0] for s in range(16)])
print(kw,t,[f"b/se {(R[:,2*i].mean()-t[i])/R[:,2*i+1].mean():.2f} se {R[:,2*i+1].mean():.3g}" for i in range(3)])

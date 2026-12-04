import numpy as np
rng=np.random.default_rng(0); N=4_000_000; n=2000
lo=5/(np.sqrt(n)*np.log(n)); print("auto bound",round(lo,4))
for name,(a,b,c) in {"L0":(-1,.8,0),"L1":(-1,.8,.8)}.items():
    W=rng.normal(size=(N,2)); pi=1/(1+np.exp(-(a+b*W[:,0]+b*W[:,1]+c*W[:,0]*W[:,1]))); A=rng.random(N)<pi
    s=np.clip(pi,lo,1-lo); print(name,"share clipped",round(np.mean((pi<lo)|(pi>1-lo)),4))
    for h,x in (("W1",W[:,0]),("W2",W[:,1])):
        sd=np.sqrt(0.5*(x[A].var()+x[~A].var()))
        w1=A/s; w0=(~A)/(1-s); m1=(w1*x).sum()/w1.sum(); m0=(w0*x).sum()/w0.sum()
        phi=(w1*(x-m1)/w1.mean()-w0*(x-m0)/w0.mean())/sd
        se=phi.std()/np.sqrt(n)
        print("  ",h,"oracle clipped SMD",round((m1-m0)/sd,4),"se@2000",round(se,4),"bias/se",round((m1-m0)/sd/se,3))

import numpy as np
rng=np.random.default_rng(6)
def deb(ic,cl,J):
    Q=np.bincount(cl,ic**2,minlength=J); R4g=np.bincount(cl,ic**4,minlength=J)
    n=ic.size; kap=n*np.sum(ic**4)/np.sum(ic**2)**2
    return Q.sum()**2/(np.sum(Q**2-R4g)+R4g.sum()/kap), Q.sum()**2/(Q**2).sum()
for J,m in ((9,10),(10,10),(9,20),(20,10)):
  for prop in ("0.5","logit"):
    res=[]
    for r in range(2000):
        cl=np.repeat(np.arange(J),m); n=J*m; W=rng.normal(size=n)
        g=np.full(n,0.5) if prop=="0.5" else np.clip(1/(1+np.exp(-1.2*W)),0.08,0.92)
        A=rng.binomial(1,g); Q1=1/(1+np.exp(-(0.3+0.8*W))); Q0=1/(1+np.exp(-(-0.2+0.8*W)))
        y=rng.binomial(1,np.where(A==1,Q1,Q0)).astype(float)
        ic=np.where(A==1,(y-Q1)/g,-(y-Q0)/(1-g))+Q1-Q0-np.mean(Q1-Q0)
        res.append(deb(ic,cl,J))
    res=np.array(res)
    print(f"J={J} m={m} g={prop}: debiased median {np.median(res[:,0]):.2f} P(round<J) {np.mean(np.round(res[:,0])<J):.2f} P(round<J-1) {np.mean(np.round(res[:,0])<J-1):.2f}| raw plug-in median {np.median(res[:,1]):.2f} P(round<J) {np.mean(np.round(res[:,1])<J):.2f}")

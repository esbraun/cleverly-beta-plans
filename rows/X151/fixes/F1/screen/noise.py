import numpy as np
rng=np.random.default_rng(5)
def counts(ic,cl,J,A,w=None):
    Q=np.bincount(cl,ic**2,minlength=J); R4g=np.bincount(cl,ic**4,minlength=J)
    kish=Q.sum()**2/(Q**2).sum()
    n=ic.size; kap=n*np.sum(ic**4)/np.sum(ic**2)**2
    g2=np.sum(Q**2-R4g)+R4g.sum()/kap
    deb=Q.sum()**2/g2
    arm=min((np.bincount(cl,(A==a).astype(float),minlength=J)) .sum()**2/((np.bincount(cl,(A==a).astype(float),minlength=J))**2).sum() for a in (0,1))
    return kish,deb,arm
for J,m in ((9,4),(9,20),(10,200),(20,2),(40,5),(40,50)):
    res=[]
    for r in range(2000):
        cl=np.repeat(np.arange(J),m); n=J*m
        A=rng.binomial(1,0.5,n); y=rng.binomial(1,0.3+0.2*A).astype(float)
        p=A.mean(); mu1=y[A==1].mean(); mu0=y[A==0].mean()
        ic=np.where(A==1,(y-mu1)/p,-(y-mu0)/(1-p))
        res.append(counts(ic,cl,J,A))
    res=np.array(res)
    print(f"J={J} m={m}: plug-in Kish median {np.median(res[:,0]):.2f} (P<J-0.5 {np.mean(res[:,0]<J-0.5):.2f}); debiased median {np.median(res[:,1]):.2f} (P<J-0.5 {np.mean(res[:,1]<J-0.5):.2f}); arm-mass median {np.median(res[:,2]):.2f} (P<J-0.5 {np.mean(res[:,2]<J-0.5):.2f})")
# few treated clusters, equal sizes
for J,k,m in ((40,4,50),(40,6,50),(100,6,20),(20,10,100)):
    res=[]
    for r in range(1000):
        cl=np.repeat(np.arange(J),m); n=J*m
        Ac=np.zeros(J,int); Ac[rng.permutation(J)[:k]]=1; A=Ac[cl]
        b=rng.normal(0,0.5,J)[cl]
        y=rng.binomial(1,1/(1+np.exp(-(-0.8+0.5*A+b)))).astype(float)
        p=A.mean(); mu1=y[A==1].mean(); mu0=y[A==0].mean()
        ic=np.where(A==1,(y-mu1)/p,-(y-mu0)/(1-p))
        res.append(counts(ic,cl,J,A))
    res=np.array(res)
    print(f"ctreat J={J} k={k}: plug-in {np.median(res[:,0]):.1f} debiased {np.median(res[:,1]):.1f} arm {np.median(res[:,2]):.1f}")

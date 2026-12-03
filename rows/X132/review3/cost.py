import sys,time,numpy as np
def smd(Am,X,w1,w0):
    G=Am; Rr=1-Am
    SG=G@w1; SR=Rr@w0; mG=(G*w1)@X/SG[:,None]; mR=(Rr*w0)@X/SR[:,None]
    N1=G.sum(1); N0=Rr.sum(1)
    m1=G@X/N1[:,None]; m0=Rr@X/N0[:,None]; v1=G@(X*X)/N1[:,None]-m1**2; v0=Rr@(X*X)/N0[:,None]-m0**2
    return (mG-mR)/np.sqrt((v1+v0)/2)
for n,m in [(2000,4),(2000,20),(20000,20),(100000,10)]:
    rng=np.random.default_rng(0); X=rng.normal(size=(n,m)); s=1/(1+np.exp(-X[:,0])); w1=1/s; w0=1/(1-s)
    B=max(2000,int(np.ceil(40*m/0.05))); bb=500
    t=time.time(); nb=0
    for b0 in range(0,min(B,2000),bb):
        As=(rng.random((bb,n))<s).astype(float); smd(As,X,w1,w0); nb+=bb
    el=(time.time()-t)*B/nb
    print(n,m,B,f"{el:.2f}s est; batch mem {bb*n*8/1e9:.2f} GB per array")

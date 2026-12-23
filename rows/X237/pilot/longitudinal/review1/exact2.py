"""exact.py's algebra with designs that grow by node (columns d_t), LTMLE and SDR. SE/SD of the residual part, against 1 - sum d_t(1/m_t - 1/m_{t-1})/(1/m_K)."""
import numpy as np
def maps(X,ds,masks,F,sdr):
    n=len(X);K=len(masks);T=np.eye(n)*masks[-1];IC=np.zeros((n,n));prev=[np.ones(n,bool),*masks[:-1]]
    for t in range(K-1,-1,-1):
        D=np.column_stack([np.ones(n),X[:,:ds[t]]]);m=masks[t];P=np.zeros((n,n));P[:,m]=D@np.linalg.pinv(D[m]);Q=P@T*prev[t][:,None]
        if sdr: g=m.sum()/prev[t].sum();T=Q+(m[:,None]/g)*(T-Q)
        else: IC+=(m[:,None]/F[t])*(T-Q);T=Q
    return T if sdr else IC+T
rng=np.random.default_rng(6);n=1200
for f,ds in (((.5,.5),(6,30)),((.5,.5),(30,60)),((.7,.7,.7),(10,25,40)),((.9,.4),(20,60))):
    for sdr in (0,1):
        o=[];s=[]
        for _ in range(6):
            X=rng.normal(size=(n,max(ds)));m=np.ones(n,bool);masks=[];F=[]
            for q in f:
                idx=np.flatnonzero(m);k=rng.permutation(idx)[:round(q*len(idx))];m=np.zeros(n,bool);m[k]=True;masks.append(m);F.append(m.mean())
            B=maps(X,ds,masks,F,sdr);a=B.mean(0);B=B-a;o.append((np.sum(B**2)/n**2,np.sum(a**2)))
        M=[n]+[x.sum() for x in masks];L=sum(d*(1/M[t+1]-1/M[t]) for t,d in enumerate(ds))
        a,b=np.mean(o,0);print(f,ds,"SDR" if sdr else "LTMLE","SE/SD %.3f"%np.sqrt(a/b),"sum formula %.3f"%(1-L),"bound 1-d_K/m_K %.3f"%(1-ds[-1]/M[-1]))

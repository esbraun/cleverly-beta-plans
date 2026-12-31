"""Check of the ties report: (1) areas on a score with atoms, half-sample SE, equal and unequal weights; (2) a cut near the edge of a tied block:
today's flag, and a flag for an edge within 2 standard errors of the cut. python ties.py"""
import numpy as np; from multiprocessing import Pool
def areas(order_block,G,W):
    "G, W sorted by score, one row per draw (rows x n), W zero for rows not drawn; ties averaged over the mass interval of the block"
    N=W.sum(1,keepdims=True); e=W.cumsum(1)/N; nb=order_block[-1]+1
    last=np.flatnonzero(np.r_[np.diff(order_block),1]); hi=e[:,last]; lo=np.c_[np.zeros(len(W)),hi[:,:-1]]; w=np.where(hi>lo,hi-lo,1)
    F=lambda u:np.where(u>0,-u*np.log(np.where(u>0,u,1)),0.)       # integral of -log u - 1
    ca=np.where(hi>lo,(F(hi)-F(lo))/w,0); cq=np.where(hi>lo,.5-(hi+lo)/2,0)
    M=np.add.reduceat(W*G,np.r_[0,last[:-1]+1],axis=1)/N
    return (M*ca).sum(1),(M*cq).sum(1)
def law(kind,r,n):
    u=r.random(n); s=u.copy()
    if kind=="atoms": s=np.where(u<.1,.1,np.where((u>.4)&(u<.7),.55,u))      # atoms of 10% at the top and 30% inside
    if kind=="small": s=np.where(u<.03,.03,u)
    if kind=="many": s=np.where(r.random(n)<.5,np.round(u*10)/10,u)
    tau=1.5*(s<.12)+.8*(s<.5)*(1-s); w=np.ones(n)
    return s,tau+r.normal(size=n)*(1+(s<.3)),w
def one(z):
    kind,wt,n,i=z; r=np.random.default_rng([414,i,n]); s,g,w=law(kind,r,n)
    if wt: w=r.gamma(2,.5,n)
    o=np.argsort(s,kind="stable"); s,g,w=s[o],g[o],w[o]; b=np.r_[0,np.cumsum(np.diff(s)!=0)]
    est=[x[0] for x in areas(b,g[None],w[None])]; H=np.argsort(r.random((400,n)),axis=1)<n//2
    d=areas(b,np.broadcast_to(g,(400,n)),w*H); return est+[x.std(ddof=1) for x in d]
def edge(z):
    d,n,i=z; r=np.random.default_rng([415,i,n,int(1000*d)]); q=.5; p=q+d; k=r.binomial(n,p); T=lambda f,m:np.minimum(f,q)*.6+np.maximum(q-f,0)*.2     # gain with means .6 and .2
    est=T(k/n,n)/q-(.2+.4*k/n); j=r.hypergeometric(k,n-k,n//2,size=2000)/(n//2); se=(T(j,n)/q-(.2+.4*j)).std(ddof=1)
    t=(min(p,q)*.6+max(q-p,0)*.2)/q-(.2+.4*p); return abs(est-t)<=1.96*se,k==n*q,abs(k/n-q)<=2*np.sqrt(q*(1-q)/n)
if __name__=="__main__":
    with Pool(4) as P:
        for kind in("atoms","small","many"):
            r=np.random.default_rng(1); s,_,_=law(kind,r,2_000_000); tau=1.5*(s<.12)+.8*(s<.5)*(1-s); o=np.argsort(s,kind="stable"); s1=s[o]; b=np.r_[0,np.cumsum(np.diff(s1)!=0)]; t=[x[0] for x in areas(b,tau[o][None],np.ones((1,len(s))))]
            for wt in(0,1):
                for n in(400,1500):
                    R=1500 if n==400 else 600
                    a=np.array(P.map(one,[(kind,wt,n,i) for i in range(R)],chunksize=20)); print(kind,"weights" if wt else "equal",n,"AUTOC, Qini cover",*[round(float(np.mean(abs(a[:,j]-t[j])<=1.96*a[:,2+j])),3) for j in(0,1)],"SE/SD",*[round(float(a[:,2+j].mean()/a[:,j].std()),3) for j in(0,1)],flush=True)
        for n in(500,4000):
            for d in(0,.5,1,2,3,4):
                a=np.array(P.map(edge,[(d*np.sqrt(.25/n),n,i) for i in range(8000)],chunksize=200)); f=a[:,2]==1; print("edge",n,"distance in SE",d,"covers",a[:,0].mean().round(3),"today fires",a[:,1].mean().round(3),"2 SE rule fires",f.mean().round(3),"silent covers",a[~f,0].mean().round(3))

"""Bootstrap on the merits: coverage/width of percentile interval from kept draws vs all draws; the draw's own slope law given the check."""
import warnings; warnings.simplefilter('ignore')
import numpy as np
r=np.random.default_rng(0)
def one(m,n,B=200,b1=.3):
    z=r.normal(size=n); a=r.binomial(1,.5,n); y=.2*a+b1*z+r.normal(size=n); v=m+z
    ix=r.integers(n,size=(B,n)); V=v[ix]; Y=y[ix]; A=a[ix]
    X=np.stack([np.ones_like(V),A,V-m],-1); g=np.einsum('bip,biq->bpq',X,X)/n
    beta=np.linalg.solve(g,(np.einsum('bip,bi->bp',X,Y)/n)[...,None])[...,0][:,2]
    # raw rank decision of the shipped rule: terms 1,a,V over both arms
    m1,m2=V.mean(1),(V*V).mean(1); G=np.zeros((B,3,3)); G[:,0,0]=2;G[:,0,1]=G[:,1,0]=1;G[:,1,1]=1;G[:,0,2]=G[:,2,0]=2*m1;G[:,1,2]=G[:,2,1]=m1;G[:,2,2]=2*m2
    keep=1/np.linalg.cond(G)>=1e-10
    x=np.array([1.,.5,v.mean()]); g0=np.array([[2,1,2*v.mean()],[1,1,v.mean()],[2*v.mean(),v.mean(),2*(v*v).mean()]])
    return (1/np.linalg.cond(g0)>=1e-10,keep,beta,z)
for m in (300,310,315,320):
  for n in (300,1200):
    cov=[];covk=[];wd=[];wk=[];N=0;lost=0; corr=[]
    for _ in range(1500 if n==300 else 500):
        ok,k,b,z=one(m,n)
        if not ok or k.all() : continue
        if k.sum()<100: lost+=1; continue
        N+=1; q=np.quantile(b,[.025,.975]); p=np.quantile(b[k],[.025,.975])
        cov.append(q[0]<=.3<=q[1]); covk.append(p[0]<=.3<=p[1]); wd.append(q[1]-q[0]); wk.append(p[1]-p[0])
    if N: print(m,n,'reports',N,'withheld on main',lost,'coverage all %.3f kept %.3f'%(np.mean(cov),np.mean(covk)),'width all %.4f kept %.4f'%(np.mean(wd),np.mean(wk)),flush=True)
    else: print(m,n,'no affected report; withheld',lost)

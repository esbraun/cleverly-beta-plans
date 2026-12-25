import numpy as np,pilot_dictionary as p
from concurrent.futures import ProcessPoolExecutor
def one(a):
    n,K,d,kind,seed=a;p.rows_needed=lambda _:100*max(1,(n/5000)**.25)
    rng=np.random.default_rng([seed,n,d]);N=n+20000;m=n//K
    if kind=='unif':X=rng.random((N,d))
    elif kind=='corr':X=np.sqrt(.7)*rng.normal(size=(N,1))+np.sqrt(.3)*rng.normal(size=(N,d))
    else: X=np.exp(1.*rng.normal(size=(N,d)))
    s=(X[:,0]-X[:,0].mean())/X[:,0].std();g=1/(1+np.exp(-.7*np.clip(s,-3,3)));A=(rng.random(N)<g)*1.;Y=s+rng.normal(size=N)
    tr=np.arange(N)<n-m;Z=p.dictionary(X,tr,[A,1-A],m,.07,Y)
    if Z is None:return np.nan,np.nan,0
    lo=9;c=0
    for B,e in((A,g),(1-A,1-g)):
        Sh=(Z[tr]*B[tr][:,None]).T@Z[tr]/tr.sum();S=(Z[n:]*e[n:,None]).T@Z[n:]/20000
        L=np.linalg.inv(np.linalg.cholesky(S));w=np.linalg.eigvalsh(L@Sh@L.T);lo=min(lo,w[0]);c=max(c,abs(1-(1/w-1)**2).max())
    return lo,c,Z.shape[1]
if __name__=='__main__':
    with ProcessPoolExecutor(2) as ex:
        for n,K,d,kind,R in((5000,5,200,'unif',16),(5000,2,20,'unif',16),(5000,2,20,'corr',16),(5000,2,20,'logn',16),(1500,5,100,'corr',16),(5000,2,2,'logn',16)):
            o=np.array(list(ex.map(one,[(n,K,d,kind,s) for s in range(R)])));print(n,K,d,kind,'min eig ratio min %.2f median %.2f max factor %.3f k %.1f'%(np.nanmin(o[:,0]),np.nanmedian(o[:,0]),np.nanmax(o[:,1]),o[:,2].mean()),flush=True)

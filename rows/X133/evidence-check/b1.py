import sys, numpy as np, time
from scipy.stats import norm
from concurrent.futures import ProcessPoolExecutor
D=.75
def stat(R,x,c,M):
    """k=1 batch: rows (B,n)"""
    n=R.shape[1]; Sx=x.sum(1,keepdims=True);Sc=c.sum(1,keepdims=True)
    xc=x*c; Sxc=xc.sum(1,keepdims=True);SR=R.sum(1,keepdims=True)
    P=Sx*Sc-Sxc; dP=x*Sc+c*Sx-2*xc
    mid=R*((Sx-x)*(Sc-c)-(Sxc-xc)); T=mid.sum(1,keepdims=True)
    Rx=(R*x).sum(1,keepdims=True);Rc=(R*c).sum(1,keepdims=True);Rxc=(R*xc).sum(1,keepdims=True)
    # ordered distinct (i,j,l): x_i c_j R_l ; terms with index r as i, j or l
    fi=x*((Sc-c)*(SR-R)-(Rc-R*c)); fj=c*((Sx-x)*(SR-R)-(Rx-R*x))
    dT=fi+fj+mid
    M=M[:,None]
    def sc(p,t,m): return 2*M*p/(m*(m-1))-M*M*t/(m*(m-1)*(m-2))
    lo=sc(P-dP,T-dT,n-1); full=sc(P,T,n)[:,0]
    return full,((n-1)/n*((lo-lo.mean(1,keepdims=True))**2).sum(1))**.5
def cell(a):
    name,n,K,reps,seed=a
    rng=np.random.default_rng([seed,n,K,sum(map(ord,name))]); m=n//K; z=norm.isf(.025/K)
    se=np.sqrt(2/n); out=[]; bs=max(1,int(4e6/n)); done=0
    def errs(v):
        # returns (fb,fp) functions of W: constant part, W part
        cs1=2*D*se   # a*b with e=1/2 => CS=ab/2
        if name=='reviewer': r=cs1**.5; return (0,r,0,r)
        if name=='mixed0': return (0,0,0,0) if v else (np.sqrt(K*cs1),0,np.sqrt(K*cs1),0)
        if name=='mixedW': return (0,.8,0,0) if v else (np.sqrt(K*cs1),0,np.sqrt(K*cs1),0)
        if name=='mixedWp': return (0,0,0,.8) if v else (np.sqrt(K*cs1),0,np.sqrt(K*cs1),0)
        if name=='mixedWneg': return (0,.8,0,0) if v else (-np.sqrt(K*cs1),0,np.sqrt(K*cs1),0)
        if name=='allspan': r=cs1**.5; return (r,0,r,0)
        if name=='allspan_p': r=cs1**.5; return (r/5,0,r*5,0)
        if name=='allspan_b': r=cs1**.5; return (r*5,0,r/5,0)
        if name=='null0': return (0,.8,0,0)
    while done<reps:
        W=rng.choice([-1.,1.],size=(bs,K,m)); R=(rng.random((bs,K,m))<.5)*1.
        U=rng.normal(size=(bs,K,m)); tot=np.zeros((bs,3)); ic=0
        ics=np.empty((bs,K,m)); Z0=None
        for v in range(K):
            b0,b1,p0,p1=errs(v); bh=b0+b1*W[:,v]; ph=2+p0+p1*W[:,v]
            x=R[:,v]*(bh-U[:,v]); c=R[:,v]*ph-1
            tr=[u for u in range(K) if u!=v]; M=1/R[:,tr].reshape(bs,-1).mean(1)
            T,s=stat(R[:,v],x,c,M); tot[:,0]+=T/K; tot[:,1]+=s/K
            ics[:,v]=R[:,v]*ph*(U[:,v]-bh)+bh
            if v==K-1: Zl=(T-b0*p0/2)/s
        sh=ics.reshape(bs,-1).std(1,ddof=1)/n**.5
        over=(tot[:,0]-z*tot[:,1])/sh>D; und=(-tot[:,0]-z*tot[:,1])/sh>D
        out.append(np.c_[over,und,abs(Zl)>z,Zl<-z,Zl]); done+=bs
    o=np.concatenate(out); return name,n,K,len(o),o[:,0].mean(),o[:,1].mean(),o[:,2].mean(),o[:,3].mean(),o[:,4].std()
if __name__=='__main__':
    jobs=[(nm,n,K,R,1) for nm in ('reviewer','null0','mixed0','mixedW','mixedWp','mixedWneg','allspan','allspan_p','allspan_b') for K in (2,5) for n,R in ((500,40000),(5000,40000),(50000,8000))]
    # check closed form vs pilot
    import pilot; rng=np.random.default_rng(0);R=(rng.random((1,9))<.5)*1.;x=R*rng.normal(size=9);c=rng.normal(size=(1,9))
    print(stat(R,x,c,np.array([1.7])), [f(q) for f,q in zip((float,np.sqrt),pilot.third_order(np.ones((9,1)),[(1,R[0],x[0],c[0],np.array([[1/1.7]]))]))])
    with ProcessPoolExecutor(2) as p:
        for r in p.map(cell,jobs): print('%-10s n%6d K%d R%6d upper %.4f lower %.4f | last fold |Z|>z %.4f Z<-z %.4f sd(Z) %.2f'%r,flush=True)

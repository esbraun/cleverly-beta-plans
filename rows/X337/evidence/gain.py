"""Cost laws with the true outcome model and a wrong propensity: bias/SE of ey1, ey0 for each floor."""
import sys; from stab import *; from stab import CUR
def cost(r,n,B,shape,zero):
    w=np.clip(r.normal(size=n),-3,3); e=ex(w); A=(r.random(n)<e)*1.
    m=lambda a: np.exp(6.5+1.2*w+.4*a)/B
    Y=m(A)*r.gamma(shape,1/shape,n)
    if zero: Y=Y*(r.random(n)<.5)*2
    return w,A,np.minimum(Y,1),np.c_[m(0.),m(1.)]
def rare(r,n,lo,hi):
    w=(r.random(n)<.7)*1.; A=(r.random(n)<ex(2*w-1))*1.
    q=np.where(w>0,lo,hi); return w,A,(r.random(n)<q)*1.,np.c_[q,q]
w0=np.clip(np.random.default_rng(3).normal(size=10**7),-3,3)
def run(name,mk,T,n,R,wrong):
    acc=[]
    for s in range(R):
        r=np.random.default_rng(s); w,A,Y,Q=mk(r,n); G=np.full(n,.5) if wrong else ex(w)
        H=np.c_[(1-A)/(1-G),A/G]; arms={0.:np.c_[1/(1-G),0*G],1.:np.c_[0*G,1/G]}; o=[]
        CUR[0]=Y
        for nm,fl in FL.items():
            B[:]=fl(Y.mean(),n)
            F=solve_fluctuation(Y,InitialFit(Q[np.arange(n),A.astype(int)],{0.:Q[:,0],1.:Q[:,1]}),Submodel(observed=H,arms=arms,names=("e0","e1"),group="mean"),np.ones(n),alpha=.9995,warn=False)
            for a in (0,1):
                q=F.targeted.arms[float(a)]; ic=H[:,a]*(Y-F.targeted.observed)+q; o+=[q.mean(),ic.std()/np.sqrt(n)]
        acc.append(o)
    Z=np.array(acc).reshape(R,len(FL),2,2)
    print(f"{name:34s} n={n:6d} R={R} "+" | ".join(f"{nm}: "+" ".join(f"{(Z[:,i,a,0].mean()-T[a])/Z[:,i,a,1].mean():7.2f}" for a in (0,1)) for i,nm in enumerate(FL)),flush=True)
if __name__=="__main__":
    n=int(sys.argv[1]); R=int(sys.argv[2])
    for B_ in (3e5,1e6,1e8):
        T=[np.exp(6.5+1.2*w0+.4*a).mean()/B_ for a in (0,1)]
        run(f"cost B={B_:g} noise gamma2",lambda r,n:cost(r,n,B_,2,False),T,n,R,True)
    run("cost B=1e6 low noise gamma50",lambda r,n:cost(r,n,1e6,50,False),[np.exp(6.5+1.2*w0+.4*a).mean()/1e6 for a in (0,1)],n,R,True)
    run("cost B=1e6 half zeros",lambda r,n:cost(r,n,1e6,2,True),[np.exp(6.5+1.2*w0+.4*a).mean()/1e6 for a in (0,1)],n,R,True)
    for lo,hi in ((1e-4,.02),(1e-5,.2)): run(f"binary risks {lo:g}/{hi:g}",lambda r,n:rare(r,n,lo,hi),[.7*lo+.3*hi]*2,n,R,True)

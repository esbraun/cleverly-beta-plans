import numpy as np
from scipy.special import stdtrit
z=1.95996398454
def law(n,k,g,q,r):
    x=np.linspace(-1,1,k)
    return (np.stack([1-g+0*x,g+0*x]),np.stack([.05+.01*x,q*(1+.2*x)]),np.stack([.85-.06*x,r*(1+.35*x)]))
def test(n,k,g,q,r,B=1000):
    G,Q,P=law(n,k,g,q,r)
    rng=np.random.default_rng(3520)
    N=rng.multinomial(n,(G/k).ravel(),B).reshape(B,2,k)
    R=rng.binomial(N,P); Y=rng.binomial(R,Q)
    ok=(R.min((1,2))>0)
    N,R,Y=N[ok],R[ok],Y[ok]
    W=N.sum(1,keepdims=True)
    a=N/W;p=R/N;u=Y/R
    s=lambda x:x.sum((1,2),keepdims=True)
    for gamma in [-3,2,3,4]:
        t=np.exp(gamma)
        f=lambda y:t*y/(1+(t-1)*y)
        m=lambda y,p:p*y+(1-p)*f(y)
        M=m(u,p); h=f(u);K=p+(1-p)*t/(1+(t-1)*u)**2
        L=m(Q,P)
        for paf in [0,1]:
            F=lambda a,b:1-a/b if paf else b-a
            truth=F(L[0].mean(),(G*L).sum()/k)
            base=s(W*M[:,0:1])/n;obs=s(N*M)/n
            d=F(base,obs)-truth
            b=-1/obs if paf else -1
            c=base/obs**2 if paf else 1
            J=np.array([[1],[0]])
            H=b*J/a+c
            D=b*(M[:,0:1]-base)+c*(M-obs)
            v=H*K/p
            A=D+H*(u-h)*(1-p)
            moments=lambda j:s(Y*(A+v*(1-u))**j+(R-Y)*(A-v*u)**j+(N-R)*(D-H*(u-h)*p)**j)
            S=moments(2)
            df=np.minimum(n-1,2*S**2/(moments(4)-S**2/n))
            crit=stdtrit(df,.975)
            acc=(2*z*z+1)*moments(3)/(6*S**1.5)
            mass=W*K*abs(b*J+c*a)
            def reach(order,bad):
                i=np.argsort(order,axis=2)
                sort=lambda x:np.take_along_axis(x,i,axis=2)
                cum=lambda x:sort(x).cumsum(2)
                end=np.ones_like(i,bool);end[:,:,:-1]=np.diff(sort(order),axis=2)>1e-10
                return (cum(mass)*(1-.025**(1/cum(R)))*end*(cum(bad)==0)).max(2,keepdims=True)
            reachmax=np.maximum.reduce([reach(-abs(v),Y),reach(-abs(v),R-Y),reach(u,Y),reach(-u,R-Y)])
            T=s(np.maximum(0,(reachmax/z)**2-(R*u*(1-u)*v**2).sum(2,keepdims=True)))
            se=np.sqrt(S/n/(n-1)+T/n**2)
            miss=lambda d:(d>se*(crit+np.maximum(0,-acc)))|(d< -se*(crit+np.maximum(0,acc)))
            # Second order correction for the curvature within a stratum
            bias=s(N*H*(1-p)*t*(1-t)*u*(1-u)/R/(1+(t-1)*u)**3)/n
            out=[(abs(d)<=z*np.sqrt(S/n/(n-1))).mean(),1-miss(d).mean(),1-(miss(d)&miss(d-bias)).mean(),(T>0).mean()]
            if out[1]<.94 or B>1000:print((n,k,g,q,r),gamma,'paf' if paf else 'par',len(d),np.round(out,4))
if __name__=='__main__':
    for k in [4,8,16,32]:
        for q in [.02,.06,.15]:
            test(3000,k,.3,q,.35)

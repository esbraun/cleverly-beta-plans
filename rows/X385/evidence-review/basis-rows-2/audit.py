from base import *
from collections import Counter
from decimal import Decimal as D,getcontext
getcontext().prec=85
def dec(x):
    return np.array([[D(float(y)) for y in r] for r in x])
def inverse(x):
    n=len(x)
    aug=np.c_[x,dec(np.eye(n))]
    for i in range(n):
        j=max(range(i,n),key=lambda j:abs(aug[j,i]))
        aug[[i,j]]=aug[[j,i]]
        aug[i]/=aug[i,i]
        for j in range(n):
            if j!=i:aug[j]-=aug[i]*aug[j,i]
    return aug[:,n:]
def condition(g):
    # symmetric Jacobi rotations on Gram
    g=g.copy()
    n=len(g)
    for _ in range(100*n*n):
        i,j=max(((i,j) for j in range(n) for i in range(j)),key=lambda p:abs(g[p]))
        if abs(g[i,j])<D('1e-72'):break
        t=(g[j,j]-g[i,i])/(2*g[i,j])
        t=(1 if t>=0 else -1)/(abs(t)+(1+t*t).sqrt())
        c=1/(1+t*t).sqrt()
        s=t*c
        g[[i,j]]=[c*g[i]-s*g[j],s*g[i]+c*g[j]]
        g[:,[i,j]]=np.stack([c*g[:,i]-s*g[:,j],s*g[:,i]+c*g[:,j]],1)
    else:raise ValueError()
    return (g.diagonal().max()/g.diagonal().min()).sqrt()
def normalized(g):
    seen={-1:-1}
    return [seen.setdefault(i,len(seen)-1) for i in g]
def result(a,mod=new,w=None,s=None):
    n=len(a)
    o=np.ones((n,1))
    g,l,u=mod._row_support(a[:,None,:],o[:,0] if w is None else w,o,o if s is None else s[:,None])
    return normalized(g.ravel()),l[:,0],u
def diff(b,k):
    return tuple(int(not np.array_equal(i,j)) for i,j in zip(b,k))
def compare(a,rng):
    b=result(a)
    r=rng.permutation(len(a))
    c=rng.permutation(a.shape[1])
    h,l,u=result(a[r])
    z,m,v=result(a[:,c])
    units=np.resize([1e-6,1e6,1.,.01],a.shape[1])
    return np.array([diff(b,(normalized(np.array(h)[r.argsort()]),l[r.argsort()],u)),diff(b,(z,m[:,c.argsort()],v[c.argsort()])),diff(b,result(a*units))])
def oracle(a):
    x=dec(a)
    x/=abs(x).max(0)
    g=x.T@x
    tol=max(D('1e-9'),D(100)*D(2)**-52*condition(g))
    h=x@inverse(g)
    return abs(h)>tol*abs(h).max(0),tol
def near():
    rng=np.random.default_rng(33)
    for j in range(6,16):
        for i in range(100):
            a=rng.integers(-2,3,(9,4)).astype(float)
            a[:,0]=1
            if i%2:a[:,1:3]=(a[:,1:3]>0)
            a[:,3]=a[:,1]+a[:,3]*10.**-j
            if not abs(a).max(0).all():continue
            a*=([1e-80,1e80,1e-40,1] if i%3 else 1)
            x=a[int(i%4==0):]
            if not abs(x).max(0).all():continue
            try:piv(x/abs(x).max(0))
            except np.linalg.LinAlgError:continue
            yield j,i,x
def ordinary():
    rng=np.random.default_rng(577)
    for i in range(100):
        v=np.repeat([0.,1.],30)
        z=rng.uniform(-1,1,len(v))
        u=v-.3
        h=np.maximum(z,0)**3
        yield 'dummy',np.c_[v,1-v]
        yield 'interaction',np.c_[np.ones(len(v)),u,z,u*z]
        yield 'spline',np.c_[np.ones(len(v)),u,z,u*z,z*z,u*z*z,z**3,u*z**3,h,h*u]
        yield 'close',np.c_[np.ones(len(v)),u,z,u*z,z+10.**(-2-i%6)*rng.normal(size=len(v))]
        yield 'dense',rng.normal(size=(60,5))
def audit():
    rng=np.random.default_rng(5)
    tally=Counter()
    scores=Counter()
    by=Counter()
    errors=Counter()
    for j,i,x in near():
        b,k=result(x,old),result(x)
        change=diff(b,k)
        tally.update({'n':1,'all':any(change),'g':change[0],'l':change[1],'u':change[2]})
        for op,d in zip('rcs',compare(x,rng)):
            if d.any():
                errors[(op,tuple(d.tolist()))]+=1
        if any(change):
            truth,tol=oracle(x)
            m=b[1]!=k[1]
            left=int((truth[m]==b[1][m]).sum())
            right=int(m.sum())-left
            winner='mixed' if min(left,right) else 'old' if left else 'new' if right else 'groups'
            scores.update({'old flags':left,'new flags':right,winner:1,'old exact':np.array_equal(truth,b[1]),'new exact':np.array_equal(truth,k[1])})
            by[(j,winner)]+=1
            print(j,i,change,float(tol),left,right)
    print(tally,scores,by,errors)
    stats=Counter()
    for name,x in ordinary():
        b=result(x)
        stats[name]+=1
        stats['old diff',name]+=any(diff(b,result(x,old)))
        for op,d in zip('rcs',compare(x,rng)):stats[op,name]+=int(d.any())
        if name in ('dummy','interaction','spline'):
            stats['bad groups',name]+=int(b[0]!=[0]*30+[1]*30)
            stats['bad slopes',name]+=int(result(x,s=np.r_[0.,np.ones(59)])[2].any()) if name=='dummy' else 0
    print(stats)
if __name__=='__main__':audit()

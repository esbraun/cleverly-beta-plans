from audit import *
def groups(edges):
    sets=[{i} for i in range(edges.shape[1])]
    for row in edges:
        u=set().union(*(sets[j] for j in np.flatnonzero(row)))
        for j in u:sets[j]=u
    return normalized([min(sets[j]) for j in edges.argmax(1)])
def hpblocks(a,tol):
    x=dec(a)
    x/=abs(x).max(0)
    z=x.copy()
    pivots=[]
    for _ in range(x.shape[1]):
        norms=(z*z).sum(1)
        i=max(np.flatnonzero(norms>=max(norms)*(1-D('1e-9'))),key=lambda i:tuple(x[i]))
        pivots.append(i)
        row=z[i].copy()
        z-=(z@row/norms[i])[:,None]*row
    c=abs(x@inverse(x[pivots]))
    return [groups(c>v*c.max(1)[:,None]) for v in (tol,D('1e-45'))]
def detail():
    scores=Counter()
    for j,i,x in near():
        b,k=result(x,old),result(x)
        if not any(diff(b,k)):continue
        truth,tol=oracle(x)
        byrule,algebra=hpblocks(x,tol)
        print(j,i,'groups',b[0],k[0],byrule,algebra)
        for name,g in [('rule',byrule),('exact',algebra)]:
            if b[0]!=k[0]:scores[name,'groups',b[0]==g,k[0]==g]+=1
            scores[name,'all',b[0]==g and np.array_equal(b[1],truth),k[0]==g and np.array_equal(k[1],truth)]+=1
    print(scores)
def scale():
    t=.56
    v=np.nextafter(t,0.)
    d=7.5e-10
    a=np.array([[t,1,0],[v,1,d],[v,1,-d],[0,0,1],[1,0,0]])
    for s in (1.,1e6,1e-6):
        x=a*[s,1,1]
        u=x/abs(x).max(0)
        print(s,u[0,0],u[1,0],new._basis_rows(u),result(x)[0],hpblocks(x,D('1e-9'))[0])
def refusal():
    mid=types.ModuleType('mid')
    exec(subprocess.check_output(['git','-C','tmle','show','55b7fe9e:src/cleverly/_model_scope.py']),vars(mid))
    rng=np.random.default_rng(33)
    total=0
    for p in range(1,9):
        for n in range(p):
            for how in ('short','weight','mass','dead'):
                a=rng.normal(size=(p+2,p))
                w=m=np.ones(len(a))
                if how=='short':a=a[:n]; w=m=w[:n]
                if how=='weight':w=np.arange(len(a))<n
                if how=='mass':m=np.arange(len(a))<n
                if how=='dead':a[n:]=0
                for mod in (old,mid,new):
                    g,l,u=mod._row_support(a[:,None,:],w,m[:,None],np.ones_like(m[:,None]))
                    assert (g==-1).all() and not l.any() and u.all()
                total+=1
    print('short',total)
    for mod in (old,mid,new):
        for delta in (0,5e-10,2e-9):
            for bad in (0.,np.nan):
                a=np.array([[1.,0],[1,delta],[0,1.]])
                print(mod.__name__,delta,bad,result(a,mod,s=np.array([1,1,bad]))[2])
def grid():
    scores=Counter()
    for i in (1,2,4,8,16,32):
        for j in (1,2,4,8,16,32):
            for k in (1,2,4,8):
                for d in (1e-10,3e-10,7.5e-10,1.1e-9):
                    a=np.repeat([[1.,d],[1,-d],[1,0],[0,1]],[i,j,k,1],axis=0)
                    b,h=result(a,old),result(a)
                    truth=abs(i-j)*D(d) > D(1e-9)*(1+(i+j+abs(i-j))*D(d)**2)
                    scores['read',bool(b[1][-1,0]==truth),bool(h[1][-1,0]==truth)]+=1
                    scores['any']+=any(diff(b,h))
                    scores['groups']+=diff(b,h)[0]
                    scores['loads']+=diff(b,h)[1]
                    if diff(b,h)[1]:
                        l,tol=oracle(a)
                        scores['exact',np.array_equal(l,b[1]),np.array_equal(l,h[1])]+=1
    print(scores)
scale()
refusal()
grid()
detail()

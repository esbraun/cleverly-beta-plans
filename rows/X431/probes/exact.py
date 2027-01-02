from itertools import product
from types import SimpleNamespace
import numpy as np
from scipy.stats import norm
from cleverly.longitudinal import sequential as q
from cleverly.longitudinal.hazard import _held_cells

z = norm.isf(.025)

def reach(u, order, mass, x):
    def cut(c):
        s = order>=c
        m = len(set(u[s & (x>0)]))
        return max(sum(mass[s]),sum(x[s]))*(1-.025**(1/m) if m else 1)
    return max(map(cut,set(order)))

def check(path,h,weighted,cluster,reverse):
    m = len(path)
    n = m+1
    w = np.r_[1.+weighted*np.arange(m),0.]
    w *= n/w.sum()
    u = np.arange(n)//(1+cluster)
    stop = np.r_[path,1]
    if reverse:
        w,u,stop = w[::-1],u[::-1],stop[::-1]
    times = np.arange(1,h+1)
    at = stop[:,None]>=times
    event = stop[:,None]==times
    empty,full,_ = _held_cells(at,event[:,:,None].astype(float),w,np.zeros(n,int),1,None)
    cells = []
    ref = np.zeros((max(u)+1,h))
    for k,t in enumerate(times):
        s = at[:,k] & (w>0)
        y = event[s,k]
        assert empty[k,0,0]==(len(y)>0 and not y.any())
        assert full[k,0]==(len(y)>0 and y.all())
        if not len(y) or y.min()!=y.max():
            continue
        order = w*t
        mass = .5*w*.75**k
        cells.append(q.BoundaryCell(t,s,float(y[0]),order=order,mass=mass))
        x = order*s
        total = np.array([sum(x[u==j]) for j in range(max(u)+1)])
        r = reach(u,order,mass,x)
        if len(set(u[s]))<sum(s):
            r = max(r,reach(np.arange(len(total)),total,total,total))
        ref[:,k] = total*max(.5,r/z/np.linalg.norm(total))
    fit = SimpleNamespace(obs_weights=w,hazard_clever=np.tile(times,(n,1)),
                          hazard_boundary=tuple(cells),hazard_constant_nodes=())
    got = q.boundary_loadings([("arm",fit)],weights=w,cluster=u if cluster else None,alpha=.05)
    if not cells:
        assert got is None
        return 0.
    expected = np.sum(ref.sum(1)**2 if cluster else ref**2)/n**2
    actual = got.bound(np.ones(1))
    assert abs(expected-actual)<1e-11
    return actual

class Folds:
    is_single = False
    def __iter__(self):
        for k in (0,1):
            yield np.where(fold!=k)[0],np.where(fold==k)[0]

fold = np.array([0,0,1,1,0,1])
arm = np.array([0,0,0,1,1,1])
def guard(rows,first):
    try:
        q._check_categorical_fold_support(arm,rows,Folds(),[0.,1.],[0,1],"A",every_level=first)
    except q.LongitudinalError as err:
        assert "training fold 2" in str(err)
        return False
    return True

lost = np.arange(6)!=4
assert guard(~np.zeros(6,bool),True) and not guard(lost,True) and guard(lost,False)
for h in (1,2):
    states = 0
    for m in (2,3,4):
        paths = list(product(range(1,h+2),repeat=m))
        for path in paths:
            for w,c in product((0,1),repeat=2):
                a,b = [check(path,h,w,c,r) for r in (0,1)]
                assert abs(a-b)<1e-11
        # Pair independent arms. Hazard .25, all followers retained until event.
        prob = [np.prod([.75**(t-1)*(.25 if t<=h else 1) for t in p]) for p in paths]
        assert abs(sum(prob)**2-1)<1e-12
        for left,right in product(paths,repeat=2):
            states += 1
            for t in range(1,h+1):
                for p in (left,right):
                    rows = {i for i,v in enumerate(p) if v>=t}
                    hits = {i for i in rows if p[i]==t}
                    union = set()
                    for _ in range(t):
                        union |= rows
                    assert union==rows
                    if rows and hits==rows:
                        assert all(any(v>j for v in p) for j in range(1,t))
    print(h,states)

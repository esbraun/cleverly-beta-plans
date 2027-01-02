# candidate cutoffs on: 900 ordinary designs, weak links in every order/unit
import sys; import os; sys.path[:0]=[os.environ["PROBES"]]
import alt,numpy as np,itertools
from collections import Counter
from multiprocessing import Pool
F={c:alt.make(c) for c in(1e-9,1e-6)}
def norm(g):
    s={}; return [s.setdefault(i,len(s)) for i in g]
def res(f,a):
    o=np.ones((len(a),1)); g,l,u=f(a[:,None,:],o[:,0],o,o); return norm(g.ravel()),l[:,0],u
def same(p,q): return p[0]==q[0] and np.array_equal(p[1],q[1]) and np.array_equal(p[2],q[2])
def ordinary():
    rng=np.random.default_rng(577)
    for i in range(100):
        v=np.repeat([0.,1.],30); z=rng.uniform(-1,1,60); u=v-.3; h=np.maximum(z,0)**3
        yield 'dummy',np.c_[v,1-v]
        yield 'interaction',np.c_[np.ones(60),u,z,u*z]
        yield 'spline',np.c_[np.ones(60),u,z,u*z,z*z,u*z*z,z**3,u*z**3,h,h*u]
        yield 'close',np.c_[np.ones(60),u,z,u*z,z+10.**(-2-i%4)*rng.normal(size=60)]
        yield 'dense',rng.normal(size=(60,5))
        yield 'lognormal',np.c_[np.ones(60),v,np.exp(rng.normal(0,2,60))]
        yield 'one shared slope',np.c_[v,1-v,z]
        k=rng.normal(0,1,60); yield 'kernel',np.exp(-.5*((k[:,None]-np.array([-2,-1,0,1,2]))/.5)**2)
        yield 'year',np.c_[np.ones(60),v,rng.integers(2000,2021,60).astype(float)]
c=Counter(); loss=Counter()
rng=np.random.default_rng(8)
for name,x in ordinary():
    a,b=res(F[1e-9],x),res(F[1e-6],x); c[name,'n']+=1
    c[name,'groups differ']+=a[0]!=b[0]; c[name,'rows read differ']+=not np.array_equal(a[1],b[1]); c[name,'unresolved']+=b[2].any()
    for cut in F:
        r,q=rng.permutation(len(x)),rng.permutation(x.shape[1]); un=np.resize([1e6,.001,-2.],x.shape[1])
        g,l,u=res(F[cut],(x[r][:,q])*un); back=(norm(np.array(g)[r.argsort()]),l[r.argsort()][:,q.argsort()],u[q.argsort()])
        c[name,f'order/unit {cut}']+=not same(back,(a if cut==1e-9 else b))
    h=abs(x@np.linalg.pinv(x.T@x)) if np.linalg.cond(x)<1e6 else abs(np.linalg.pinv(x)).T
    lost=~b[1]; loss[name]=max(loss[name],float((h/h.max(0))[lost].max()) if lost.any() else 0)
for n in dict.fromkeys(k[0] for k in c): print(n,{k[1]:v for k,v in c.items() if k[0]==n and v},'largest true relative weight of an unread row %.1e'%loss[n])
# weak links
for cut in F:
  print('cut',cut)
  for nm,f,d,gap,cnt in (('rare',1,7.5e-10,2,(140,140,275,45,300,300)),('columns',1-1e-10,7.5e-10,2,(140,140,275,45,300,300)),('gap',1,2e-10,.0006,(140,140,275,45,300,300)),('common',1,7.5e-10,2,(150,151,299,299,150,151)),('balanced',1,3e-10,.0007,(1,277,277,46,300,299))):
    x=np.array([[1,0,0,0],[f,d,0,0],[f,-d,0,0],[0,1,0,0],[0,0,1,1],[0,0,1,1-gap]])
    ids=np.repeat(np.arange(6),cnt); seen=Counter()
    for q in itertools.permutations(range(4)):
      for un in (np.ones(4),np.array([-2.,7,1e6,.001])):
        for _ in range(4):
          r=rng.permutation(len(ids)); g,l,u=res(F[cut],x[ids][r][:,q]*un)
          seen[len(set(g)),bool(l[ids[r]==3][:,q.index(0)].any())]+=1
    print(nm,'(groups, reads the row type in question): orders',dict(seen))

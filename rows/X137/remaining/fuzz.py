import numpy as np,sys; sys.path.insert(0,"/tmp/x137")
from cleverly.learners import glm as G
import glmpatch as N
old_fit=G.GLM.fit; r=np.random.default_rng(1); N.B=64
flip={}; mx=0; worst=None; pred=0
for it in range(3000):
    n=int(r.integers(30,400)); p=int(r.integers(2,12)); X=r.normal(size=(n,p))*10.**r.integers(-6,7,size=p)
    e=10.**-r.integers(5,15); kind=r.integers(5)
    if kind==0: X[:,-1]=X[:,0]*(1+0*e)+e*np.linalg.norm(X[:,0])/n**.5*r.normal(size=n)
    if kind==1: X[:,-1]=3.0
    if kind==2: X[:,-1]=X[:,:-1].sum(1)
    if kind==3: X[:,0]=0
    w=r.uniform(.5,2,n)*(r.random(n)<.7) if r.random()<.5 else None
    if kind==4 and w is not None: X[w>0,-1]=1.
    y=r.normal(size=n)
    a=G.GLM(family="gaussian"); old_fit(a,X,y,w); b=G.GLM(family="gaussian"); N.fit(b,X,y,w)
    if not np.array_equal(a.active_,b.active_): flip[(int(kind),float(e) if kind==0 else 0)]=flip.get((int(kind),float(e) if kind==0 else 0),0)+1; continue
    k=(w>0) if w is not None else np.ones(n,bool)
    d=np.max(np.abs(a.predict(X)-b.predict(X))[k]); 
    if d>mx: mx,worst=d,(int(kind),float(e))
print("active flips",flip,"max fitted diff on fit rows",mx,worst)
r=np.random.default_rng(1); q=[];q0=[]
for it in range(3000):
    n=int(r.integers(30,400)); p=int(r.integers(2,12)); X=r.normal(size=(n,p))*10.**r.integers(-6,7,size=p); e=10.**-r.integers(5,11)
    X[:,-1]=X[:,0]+e*np.linalg.norm(X[:,0])/n**.5*r.normal(size=n); y=r.normal(size=n); o=np.ones(n)
    a=G.GLM(family="gaussian"); old_fit(a,X,y); b=G.GLM(family="gaussian"); N.fit(b,X,y); s=r.permutation(n); c=G.GLM(family="gaussian"); old_fit(c,X[s],y[s])
    if a.active_.sum()!=c.active_.sum(): print("old flips under row order",e)
    q.append(np.max(np.abs(a.predict(X)-b.predict(X)))); q0.append(np.max(np.abs(a.predict(X)-c.predict(X))))
print("new-old max/median",max(q),np.median(q),"old-old(row order)",max(q0),np.median(q0))

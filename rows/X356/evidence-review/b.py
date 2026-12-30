import numpy as np, canon as C, inspect
from cleverly.msm import check_projection_rank

def D(X,w=None):
    if w is None:
        w=np.ones(len(X))
    return np.round(X@C.canon(X,w),10)

for n in (600,3000,6000,12000,30000,60000):
    i=np.arange(n)
    for u in (i%3, i*3//n):
        X=np.c_[np.ones(n),u==1,u==2]
        for h in (2,50,150):
            Y=X.copy()
            Y[:,1]+=h
            print(n,h,1/np.linalg.cond(Y.T@Y),
                  abs(D(X)-D(Y)).max(),
                  abs(D(X)-D(X[::-1])[::-1]).max())

n=600
i=np.arange(n)
o=np.ones(n)
v=i%2
u=i%4//2
for X in (np.c_[o,v],np.c_[o,i%3==1,i%3==2],
          np.c_[o,v,u],np.c_[o,i%5-2,v]):
    Y=X.copy()
    Y[:,1]*=-1
    print("flip",abs(D(X)-D(Y)).max())

for delta in (0,1e-6,1e-5,1e-4,.001,.002):
    X=np.c_[o,v,u]
    w=o+delta*(v==u)
    Z=D(X,w)[:,1:]
    M=(w[:,None]*Z).T@(Z*(Z*Z).sum(1)[:,None])/w.sum()
    print(np.linalg.eigvalsh(M),
          abs(D(X,w)-D(X[:,[0,2,1]],w)).max())

X=np.c_[o,v]
w=o.copy()
w[-1]=0
X[-1,1]=80
print(D(X,w)[-1],abs(D(X,w)[:-1]-D(X[:-1])).max())

v=np.random.default_rng(7).normal(size=n)
X=np.c_[o,v,v+3e-5*np.sin(i)]
print(1/np.linalg.cond(X.T@X),
      (D(X)!=D(X[:,[0,2,1]])).sum())

r=np.random.default_rng(8)
v=r.normal(size=n)
y=1+v+.2*r.normal(size=n)
for h in (0,200,310,320,2020):
    X=np.c_[o,v+h]
    G=X.T@X/n
    b=np.linalg.solve(G,X.T@y/n)
    print(h,1/np.linalg.cond(G),b[1],
          (b[1]-np.polyfit(v,y,1)[0])/(.2/np.sqrt(n)),
          (D(X)!=D(np.c_[o,v])).sum())
    try:
        check_projection_rank(G,["1","v"])
    except Exception as e:
        print(str(e)[:120])

# Instrument the prototype's pre-normalization projection.
exec(inspect.getsource(C.canon).replace(
    "P=P/","print(P[:,0],np.linalg.norm(P[:,0])/1e-8);P=P/"))
n=6000
u=np.arange(n)*3//n
o=np.ones(n)
for h in (0,2):
    X=np.c_[o,(u==1)+h,u==2]
    print((X@canon(X,o))[::2000])

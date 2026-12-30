import sys,numpy as np
sys.path.append(__import__("os").path.dirname(__import__("os").path.abspath(__file__))+"/../../evidence/after-X359")
from basis import gs
from sklearn.tree import DecisionTreeRegressor
g=np.repeat([.25,1/3,.5],[200,120,64])
a=np.concatenate([np.arange(n)<40 for n in [200,120,64]])
v=(-1.)**np.arange(len(g))
r=a*v*np.repeat([-7,2,11],[200,120,64])/32
def run(h,i,qr):
    X=np.c_[np.ones(len(v)),v+h][i]
    T=gs(X,np.ones(len(v))) if qr else np.eye(2)
    Z=X@T
    if qr==2: Z=np.round(Z,10)
    D=g[i,None]
    def fit(y):
        j=a[i]
        return DecisionTreeRegressor(
            max_depth=1,min_samples_leaf=40,random_state=0
        ).fit(D[j],y[j]).predict(D)
    U=np.column_stack(
        [fit(z*r[i]) for z in Z.T]
    )@np.linalg.inv(T)
    c=(U[:,1]-h*U[:,0])*(a[i]/g[i]-1)
    d=v[i]*r[i]/g[i]-c
    return np.array([-c.mean(),d.std(ddof=1)/len(v)**.5])
print((v*r/g).sum(),(r/g).sum())
for qr in [0,1,2]:
    R=np.random.default_rng(356)
    p=[R.permutation(len(v)) for _ in range(20)]
    b=np.array([[run(h,i,qr) for h in [0,98.2]] for i in p])
    j=np.abs(np.diff(b[:,:,0],axis=1)).ravel()/b[:,0,1]
    print(qr,(j>1e-6).sum(),j.max().round(4),
          b[j.argmax()].round(6))

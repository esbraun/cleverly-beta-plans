import numpy as np
from scipy.stats import norm
rng=np.random.default_rng(7)
def one(n,p,sq):
    X=rng.normal(size=(n,p)); beta=np.full(p,sq/np.sqrt(p)); y=X@beta+rng.normal(size=n)
    folds=rng.permutation(n)%5; pred=np.empty(n)
    for k in range(5):
        tr=folds!=k; Xt=np.c_[np.ones(tr.sum()),X[tr]]
        b=np.linalg.lstsq(Xt,y[tr],rcond=None)[0]; pred[~tr]=np.c_[np.ones((~tr).sum()),X[~tr]]@b
    D=np.c_[pred,(folds[:,None]==np.arange(5)).astype(float)]
    c=np.linalg.lstsq(D,y,rcond=None)[0]; e=y-D@c
    bread=np.linalg.inv(D.T@D); meat=(D*e[:,None]**2).T@D; V=bread@meat@bread
    return (c[0]-1)/np.sqrt(V[0,0]), c[0]
for n in (155,1000):
    z=np.array([one(n,6,0.95) for _ in range(4000)])
    print(n,"mean slope",z[:,1].mean().round(3),"rej 5%",np.mean(np.abs(z[:,0])>1.96).round(4),"rej at Bonf 0.05/12",np.mean(np.abs(z[:,0])>norm.ppf(1-0.05/24)).round(4))
for n in (155,1000):
    z=np.array([one(n,6,0.95) for _ in range(2000)])
    se=(z[:,1]-1)/z[:,0]
    print(n,"empirical SD of slope",z[:,1].std().round(4),"mean sandwich SE",np.mean(se).round(4))

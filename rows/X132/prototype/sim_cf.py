import numpy as np, sys
from scipy.stats import chi2
from sklearn.linear_model import LogisticRegression
rng=np.random.default_rng(int(sys.argv[4]) if len(sys.argv)>4 else 0)
n=int(sys.argv[1]); p=int(sys.argv[2]); reps=int(sys.argv[3])
J=10
def stat(A,ph,arm):
    s = ph if arm==1 else 1-ph
    a = A if arm==1 else 1-A
    edges=np.quantile(s,np.linspace(0,1,J+1)); 
    b=np.clip(np.searchsorted(edges[1:-1],s,side='left'),0,J-1)
    x=a/s-1; v=(1-s)/s
    m=np.bincount(b,x,J); V=np.bincount(b,v,J)
    return (m**2/V).sum()
rej=np.zeros(2); rejIS=0
for r in range(reps):
    W=rng.normal(size=(n,p))
    beta=np.r_[0.8,-0.6,0.5,0.4,np.zeros(max(0,p-4))][:p]
    pi=1/(1+np.exp(-(-1.0+W@beta)))
    A=(rng.random(n)<pi).astype(float)
    folds=rng.permutation(n)%5
    ph=np.empty(n)
    for k in range(5):
        tr=folds!=k
        m=LogisticRegression(C=np.inf,max_iter=1000).fit(W[tr],A[tr])
        ph[~tr]=m.predict_proba(W[~tr])[:,1]
    phIS=LogisticRegression(C=np.inf,max_iter=1000).fit(W,A).predict_proba(W)[:,1]
    for arm in (0,1):
        rej[arm]+=stat(A,ph,arm)>chi2.ppf(0.95,J)
    rejIS+=stat(A,phIS,1)>chi2.ppf(0.95,J)
print(n,p,"cf arm1,arm0:",rej/reps,"in-sample arm1:",rejIS/reps)

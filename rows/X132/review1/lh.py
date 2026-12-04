import numpy as np, sys
from scipy.stats import chi2
from sklearn.linear_model import LogisticRegression
rng=np.random.default_rng(int(sys.argv[3])); n=int(sys.argv[1]); reps=int(sys.argv[2]); V=10; pnull=int(sys.argv[4])
def groups(s,floor=10,J=10):
    e=np.unique(np.quantile(s,np.linspace(0,1,J+1))[1:-1])
    b=np.searchsorted(e,s,side='left'); _,b=np.unique(b,return_inverse=True); K=b.max()+1
    E1=np.bincount(b,s,K); E0=np.bincount(b,1-s,K); lab=np.empty(K,int); g=0;a1=a0=0
    for k in range(K):
        lab[k]=g; a1+=E1[k]; a0+=E0[k]
        if a1>=floor and a0>=floor: g+=1;a1=a0=0
    if (a1>0 or a0>0) and g>0: lab[lab==g]=g-1
    return lab[b]
def p(a,s):
    g=groups(s); G=g.max()+1; m=np.bincount(g,a/s-1,G); v=np.bincount(g,(1-s)/s,G); return chi2.sf((m*m/v).sum(),G)
r05=r0125=0
for _ in range(reps):
    W=rng.normal(size=(n,2+pnull)); pi=1/(1+np.exp(-(-1+0.8*W[:,0]+0.8*W[:,1]))); A=(rng.random(n)<pi).astype(float)
    folds=rng.permutation(n)%V; ph=np.empty(n)
    for k in range(V):
        tr=folds!=k; ph[~tr]=LogisticRegression(C=np.inf,max_iter=2000).fit(W[tr],A[tr]).predict_proba(W[~tr])[:,1]
    p1,p0=p(A,ph),p(1-A,1-ph)
    r05+=p1<0.05; r0125+=(p1<0.0125) or (p0<0.0125)
print(f"n={n} pnull={pnull} reps={reps}: arm1 at 0.05 {r05/reps:.3f}; any arm at 0.0125 (shipped, m=4) {r0125/reps:.3f}")

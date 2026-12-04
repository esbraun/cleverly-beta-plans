import numpy as np, sys, json
from scipy.stats import chi2, norm
from sklearn.linear_model import LogisticRegression
J=10
def groups(s, floor):
    e=np.quantile(s,np.linspace(0,1,J+1))
    b=np.searchsorted(np.unique(e[1:-1]),s,side='left')  # right-closed bins
    _,b=np.unique(b,return_inverse=True)
    K=b.max()+1
    E1=np.bincount(b,s,K); E0=np.bincount(b,1-s,K)
    lab=np.empty(K,int); g=0; a1=a0=0
    for k in range(K):
        lab[k]=g; a1+=E1[k]; a0+=E0[k]
        if a1>=floor and a0>=floor: g+=1; a1=a0=0
    if a1>0 or a0>0:  # short final group joins the one below
        if g>0: lab[lab==g]=g-1
    return lab[b]
def iw(a,s,floor,swap=False):
    gg=groups(s,floor); G=gg.max()+1
    x=a/(1-s)-1 if swap else a/s-1
    v=(1-s)/s
    m=np.bincount(gg,x,G); V=np.bincount(gg,v,G)
    W=(m**2/V).sum(); return chi2.sf(W,G),G
def hl(a,s,floor):
    gg=groups(s,floor); G=gg.max()+1
    m=np.bincount(gg,a-s,G); V=np.bincount(gg,s*(1-s),G)
    return chi2.sf((m**2/V).sum(),G)
def slope(A,ph,folds):
    lg=np.log(ph/(1-ph)); X=np.column_stack([(folds==k)*1. for k in range(5)]+[lg])
    b=np.zeros(X.shape[1]); b[-1]=1
    for _ in range(50):
        mu=1/(1+np.exp(-X@b)); H=X.T@(X*(mu*(1-mu))[:,None]); g=X.T@(A-mu)
        d=np.linalg.solve(H,g); b+=d
        if np.abs(d).max()<1e-10: break
    mu=1/(1+np.exp(-X@b)); H=X.T@(X*(mu*(1-mu))[:,None]); Hi=np.linalg.inv(H)
    IF=(X*(A-mu)[:,None])@Hi[:,-1]; se=np.sqrt((IF**2).sum())
    return b[-1],se
def run(lawname,n,reps,seed,floor,m=4):
    rng=np.random.default_rng(seed)
    a0,b,c={'correct':(-1.0,0.8,0.0),'detect':(-1.0,0.8,0.8),'detect2':(-1.5,0.8,1.0)}[lawname]
    zc=norm.ppf(1-0.05/(2*m)); lev=0.05/m
    res=dict(or1=0,cf1=0,cf0=0,hl=0,slope=0,mut=0,either=0,G=[])
    for r in range(reps):
        W=rng.normal(size=(n,2)); pi=1/(1+np.exp(-(a0+b*W[:,0]+b*W[:,1]+c*W[:,0]*W[:,1])))
        A=(rng.random(n)<pi)*1.
        folds=rng.permutation(n)%5; ph=np.empty(n)
        for k in range(5):
            tr=folds!=k; ph[~tr]=LogisticRegression(C=np.inf,max_iter=2000).fit(W[tr],A[tr]).predict_proba(W[~tr])[:,1]
        p_or,_=iw(A,pi,floor); res['or1']+=p_or<lev
        p1,G=iw(A,ph,floor); p0,_=iw(1-A,1-ph,floor); res['G'].append(G)
        res['cf1']+=p1<lev; res['cf0']+=p0<lev; res['either']+=(p1<lev) or (p0<lev)
        res['hl']+=hl(A,ph,floor)<lev
        s,se=slope(A,ph,folds); res['slope']+=abs(s-1)>zc*se and s-zc*se>0
        pm,_=iw(A,ph,floor,swap=True); res['mut']+=pm<lev
    out={k:(v/reps if k!='G' else float(np.mean(v))) for k,v in res.items()}
    out.update(law=lawname,n=n,reps=reps,floor=floor); print(json.dumps(out),flush=True)
law=sys.argv[1]; n=int(sys.argv[2]); reps=int(sys.argv[3]); floor=float(sys.argv[4]); seed=int(sys.argv[5])
run(law,n,reps,seed,floor)

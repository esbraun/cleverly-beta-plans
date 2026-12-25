"""Arms with very different risks: pooled rule against the smallest per-column rule. True Q and wrong g (bias/SE), then 1-NN Q and right g (stability)."""
import sys; from stab import *
def rule(y): 
    if y.sum()<=0: return np.inf
    E=y.sum()**2/(y*y).sum(); return y.mean()/(np.sqrt(E)*max(1,np.log(E)))
def fl(Y,A,kind):
    if kind=="now": return (5e-4,1-5e-4)
    if kind=="tiny": return (1e-9,1-1e-9)
    g=[np.ones(len(Y),bool)] if kind=="pooled" else [A==0,A==1]
    return (min([5e-4]+[rule(Y[i]) for i in g]),1-min([5e-4]+[rule(1-Y[i]) for i in g]))
K=("now","pooled","arms","tiny")
def go(p1,p0,n,R,mode):
    Z=[]
    for s in range(R):
        r=np.random.default_rng(s); W=r.normal(size=(n,3)); x=np.clip(W[:,0],-3,3); e=ex(x); A=(r.random(n)<e)*1.
        q=np.c_[np.minimum(p0*np.exp(.9*x-.4),.9),np.minimum(p1*np.exp(.9*x-.4),.9)]; Y=(r.random(n)<q[np.arange(n),A.astype(int)])*1.
        G=np.full(n,.5) if mode=="bias" else np.clip(e,.02,.98); Q=q
        if mode!="bias":
            f=r.permutation(n)%2; Q=np.zeros((n,2))
            for k in (0,1):
                m=KNeighborsClassifier(1).fit(np.c_[3*A,W][f!=k],Y[f!=k])
                for a in (0,1): Q[f==k,a]=m.predict_proba(np.c_[np.full((f==k).sum(),3*a),W[f==k]])[:,-1] if len(m.classes_)>1 else 0
        H=np.c_[(1-A)/(1-G),A/G]; arms={0.:np.c_[1/(1-G),0*G],1.:np.c_[0*G,1/G]}; o=[]
        for k in K:
            B[:]=fl(Y,A,k); F=solve_fluctuation(Y,InitialFit(Q[np.arange(n),A.astype(int)],{0.:Q[:,0],1.:Q[:,1]}),Submodel(observed=H,arms=arms,names=("a","b"),group="mean"),np.ones(n),alpha=.9995,warn=False)
            for a in (1,0): t=F.targeted.arms[float(a)]; o+=[t.mean(),(H[:,a]*(Y-F.targeted.observed)+t).std()/np.sqrt(n)]
        Z.append(o)
    Z=np.array(Z).reshape(R,len(K),2,2); T=[(np.minimum(p*np.exp(.9*np.clip(w0,-3,3)-.4),.9)).mean() for p in (p1,p0)]
    if mode=="bias": print(f"risks {p1:g}/{p0:g} n={n} R={R} bias/SE (low arm, high arm):",{k:tuple(round(float((Z[:,i,a,0].mean()-T[a])/Z[:,i,a,1].mean()),2) for a in (0,1)) for i,k in enumerate(K)},flush=True)
    else: print(f"1-NN risks {p1:g}/{p0:g} n={n} R={R} sd ratio to now (low arm, high arm):",{k:tuple(round(float(Z[:,i,a,0].std()/Z[:,0,a,0].std()),3) for a in (0,1)) for i,k in enumerate(K)},flush=True)
w0=np.random.default_rng(5).normal(size=4*10**6)
p1,p0,n,R,mode=float(sys.argv[1]),float(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
go(p1,p0,n,R,mode)

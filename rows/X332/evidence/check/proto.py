from common import *
def pairs(d,assign,wt=None,cols=("W1","W2"),seed=None):
    "pair rules of the plug-in rule: dict (v,u)-> rule codes at rows of v, learned without u,v"
    X=d[["A",*cols]].to_numpy(float); y=d.Y.to_numpy(); V=int(assign.max())+1; out={}
    X1=X.copy(); X1[:,0]=1; X0=X.copy(); X0[:,0]=0
    for u in range(V):
        for v in range(u+1,V):
            m=(assign!=u)&(assign!=v); f=lr().fit(X[m],y[m],sample_weight=None if wt is None else wt[m])
            b=(f.predict_proba(X1)[:,1]>f.predict_proba(X0)[:,1]).astype(int)
            out[v,u]=b[assign==v]; out[u,v]=b[assign==u]
    return out
def transfer(res,d,g,pr,rows=None,wt=None,index=0):
    nu=res.repeats[index].nuisance; at=np.asarray(nu.folds.assignment); V=int(at.max())+1; n=len(at)
    wt=np.ones(n) if wt is None else wt; rows=np.ones(n,bool) if rows is None else rows
    Q={k:np.asarray(v) for k,v in nu.outcome.arms.items()}; ks=sorted(Q); a=d.A.to_numpy(); y=d.Y.to_numpy()
    D1=(a==1)/g*(y-Q[ks[1]])+Q[ks[1]]; D0=(a==0)/(1-g)*(y-Q[ks[0]])+Q[ks[0]]
    dv=np.asarray(nu.regimes.values)[:,1,0]
    T=np.zeros((V,V)); mass=np.array([wt[(at==v)&rows].sum() for v in range(V)])
    for (v,u),r in pr.items():
        m=at==v; k=rows[m]; w=(wt[m]*k)
        T[v,u]=np.sum(w*(dv[m]-r)*(D1-D0)[m])/max(w.sum(),1e-300)
    return T,mass,np.bincount(at)
def C(T,w): return float(np.sum(np.outer(w,w)*T*T.T))

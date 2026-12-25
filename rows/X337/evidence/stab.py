"""Same nuisances, several floors: does a small floor hurt when learners predict exactly 0 or 1?"""
import sys, warnings, numpy as np
warnings.filterwarnings("ignore")
from joblib import Parallel, delayed
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.linear_model import LogisticRegression
import cleverly.fluctuation.iterative as it
from cleverly.fluctuation.iterative import InitialFit, solve_fluctuation
from cleverly.fluctuation.submodel import Submodel
ex=lambda x:1/(1+np.exp(-x))
FL={"now .0005":lambda m,n:(5e-4,1-5e-4),"1e-9":lambda m,n:(1e-9,1-1e-9),
    "log rule":lambda m,n:ev(1.,True)}
CUR=[None]
def ev(c,lg):
    y=CUR[0]; r=[]
    for v in (y,1-y):
        E=max(v.sum()**2/max((v*v).sum(),1e-300),1.); r.append(min(5e-4,v.mean()*c/np.sqrt(E)/(max(1,np.log(E)) if lg else 1)))
    return r[0],1-r[1]
B=[5e-4,1-5e-4]
it.shrink_probabilities=lambda p,alpha: np.clip(np.asarray(p,float),*B)
def law(kind,W):
    b={"common":-.3,"rare":-4.5}[kind]
    return lambda a: ex(b+.8*W[:,0]+.6*W[:,1]*W[:,0]+.5*a), ex(1.1*W[:,0]-.7*W[:,2])
def mk(nm,s): return {"forest":lambda:RandomForestClassifier(100,min_samples_leaf=1,random_state=s,n_jobs=1),"knn1":lambda:KNeighborsClassifier(1),
  "hgb":lambda:HistGradientBoostingClassifier(random_state=s),"glm":lambda:LogisticRegression(C=1e6)}[nm]()
def one(kind,lr,n,s):
    r=np.random.default_rng(s); W=r.normal(size=(n,4)); q,g=law(kind,W); A=(r.random(n)<g)*1.; Y=(r.random(n)<q(A))*1.
    f=r.permutation(n)%2; Q=np.zeros((n,2)); G=np.zeros(n)
    for k in (0,1):
        t,v=f!=k,f==k; m=mk(lr,s).fit(np.c_[A,W][t],Y[t]); j=list(m.classes_).index(1.)
        for a in (0,1): Q[v,a]=m.predict_proba(np.c_[np.full(v.sum(),a),W[v]])[:,j]
        G[v]=LogisticRegression(C=1e6).fit(W[t],A[t]).predict_proba(W[v])[:,1]
    lo=5/(np.sqrt(n)*np.log(n)); G=np.clip(G,lo,1-lo); H=np.c_[(1-A)/(1-G),A/G]
    arms={0.:np.c_[1/(1-G),0*G],1.:np.c_[0*G,1/G]}
    out=[]
    CUR[0]=Y
    for nm,fl in FL.items():
        B[:]=fl(Y.mean(),n)
        sub=Submodel(observed=H,arms=arms,names=("e0","e1"),group="mean")
        F=solve_fluctuation(Y,InitialFit(Q[np.arange(n),A.astype(int)],{0.:Q[:,0],1.:Q[:,1]}),sub,np.ones(n),alpha=.9995,warn=False)
        q0,q1=F.targeted.arms[0.],F.targeted.arms[1.]; ic=(H[:,1]-H[:,0])*(Y-F.targeted.observed)+q1-q0
        out.append((np.mean(q1-q0),ic.std()/np.sqrt(n),F.converged,np.abs(F.epsilon).max()))
    return out
if __name__=="__main__":
    kind,lr,n,R=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
    W=np.random.default_rng(9).normal(size=(4*10**6,4)); q,_=law(kind,W); T=(q(1.)-q(0.)).mean(); m=q(0.).mean()
    Z=np.array([one(kind,lr,n,s) for s in range(R)])
    print(f"## {kind} {lr} n={n} R={R} risk0={m:.4f} ate={T:.4f}\n"+"\n".join(f"{nm:10s} bias/sd {(Z[:,i,0].mean()-T)/Z[:,0,0].std():6.2f} sd ratio {Z[:,i,0].std()/Z[:,0,0].std():.3f} se/sd {Z[:,i,1].mean()/Z[:,i,0].std():.2f} cover {np.mean(abs(Z[:,i,0]-T)<1.96*Z[:,i,1]):.3f} conv {Z[:,i,2].mean():.2f} max|eps| {np.median(Z[:,i,3]):.2f}" for i,nm in enumerate(FL)),flush=True)

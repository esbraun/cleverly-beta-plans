"""Own implementation of the fold-covariance term, from the plan's formula only."""
import sys, warnings, itertools
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.longitudinal import LTMLE, LearnedRegimen
warnings.filterwarnings("ignore")
def law(n, seed, K, scale, rare):
    r=np.random.default_rng(seed); w=r.normal(size=(n,2)); f={"W1":w[:,0],"W2":w[:,1]}
    alive=np.ones(n,bool); prev=np.zeros(n); l=w[:,0].copy(); s=0
    for k in range(1,K+1):
        if k>1:
            l=.4*l+.3*prev*w[:,1]+r.normal(size=n); f[f"L{k}"]=np.where(alive,l,np.nan)
        a=r.binomial(1,expit((-1.8 if rare else .1)+.7*l-.4*prev)).astype(float)
        f[f"A{k}"]=np.where(alive,a,np.nan)
        c=r.binomial(1,expit(2.1+.4*l-.3*a)).astype(float); f[f"C{k}"]=np.where(alive,c,np.nan)
        alive&=c==1; s=s+a*(.1+.25*l)+.3*l; prev=a
    y=expit(.3*s+r.normal(size=n)*.8)*scale
    f["Y"]=np.where(alive,y,np.nan); return pd.DataFrame(f)
def own(f,K,fold,V,scale,gb,cap=None):
    n=len(f); A=np.nan_to_num(f[[f"A{k}" for k in range(1,K+1)]].to_numpy()); C=np.nan_to_num(f[[f"C{k}" for k in range(1,K+1)]].to_numpy())
    L=[np.nan_to_num(f[["W1","W2",*[f"L{j}" for j in range(2,k+1)]]].to_numpy()) for k in range(1,K+1)]
    risk=[np.ones(n,bool)]
    for k in range(K): risk.append(risk[-1]&(C[:,k]==1))
    Y=np.nan_to_num(f.Y.to_numpy())/scale
    reg=lambda X,y,m: np.clip(LinearRegression().fit(X[m],y[m]).predict(X),0,1)
    def curve(tr):
        V_={p:Y for p in itertools.product((0,1),repeat=K)}; dec={}
        for k in range(K-1,-1,-1):
            nxt={}
            for p in itertools.product((0,1),repeat=k):
                m=tr&risk[k+1]&(A[:,:k]==np.array(p)).all(1)
                q=[reg(L[k],V_[(*p,a)],m&(A[:,k]==a)) for a in (0,1)]
                d=(q[1]>q[0]).astype(int); dec[p]=d; nxt[p]=np.where(d==1,q[1],q[0])
            V_=nxt
        D=np.zeros((n,K),int)
        for i in range(n):
            p=()
            for k in range(K):
                D[i,k]=dec[p][i] if risk[k][i] else 0; p=(*p,D[i,k])
        G=np.ones(n); H=[]; fol=np.ones(n,bool)
        for k in range(K):
            m=tr&risk[k]
            # design: full history in time order, earlier arms included
            cols=[f"W1","W2"]
            for j in range(1,k+1): cols+= [f"A{j}",f"L{j+1}"]
            X=np.nan_to_num(f[cols].to_numpy())
            LR=lambda: LogisticRegression(C=1e6,max_iter=5000,tol=1e-10)
            pa=LR().fit(X[m],A[m,k]).predict_proba(X)[:,1]
            XC=np.column_stack([X,A[:,k]]); pc=LR().fit(XC[m],C[m,k]).predict_proba(XC)[:,1]
            g=np.where(A[:,k]==1,pa,1-pa)*pc
            fol=fol&risk[k+1]&(A[:,k]==D[:,k])
            G=G*(g if cap is None else np.maximum(g,1/cap)); H.append(np.where(fol,1/np.clip(G,*gb),0))
        q=Y; tot=np.zeros(n)
        for k in range(K-1,-1,-1):
            p=reg(L[k],q,tr&(H[k]>0)); tot+=H[k]*(q-p); q=p
        return tot+q
    base=[curve(fold!=v) for v in range(V)]; T=np.zeros((V,V))
    for u in range(V):
        for v in range(u):
            o=curve((fold!=u)&(fold!=v))
            T[u,v]=(base[u]-o)[fold==u].sum()/n; T[v,u]=(base[v]-o)[fold==v].sum()/n
    return sum(T[u,v]*T[v,u] for u in range(V) for v in range(V) if u!=v)*scale**2, T*scale
if __name__=="__main__":
    LR=LogisticRegression(C=1e6,max_iter=5000,tol=1e-10)
    for (n,K,V,scale,rare,gb,trim,seed) in [(700,2,4,1,0,(.01,1),None,1),(701,2,7,10,0,(.15,1),None,2),(1500,2,5,10,1,(.05,1),None,3),(900,2,5,3,0,(.01,1),.9,4),(1501,3,4,10,0,(.05,1),None,5)]:
        f=law(n,seed,K,scale,rare)
        r=LTMLE(LearnedRegimen(),n_folds=V,random_state=seed,outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),treatment_learner=LR,censoring_learner=LR,g_bounds=gb,ratio_trim=trim,q_bounds=(0,scale)).fit(f,outcome="Y",treatment=[f"A{k}" for k in range(1,K+1)],baseline=["W1","W2"],time_varying=[[],*[[f"L{k}"] for k in range(2,K+1)]],censoring=[f"C{k}" for k in range(1,K+1)])
        e=r["ey_regimen[learned regimen]"]; cap=next(iter(r.fits.values())).trim_threshold
        c,T=own(f,K,np.asarray(r.folds.assignment),V,scale,gb,cap)
        print(n,K,V,scale,rare,gb,trim,"pkg",e.folds.covariance,"own",c,"maxT diff",abs(T-e.folds.transfers[0]).max(),"scale T",abs(T).max(),"var ok",np.isclose(e.plugin_std_error**2,e.curve_std_error**2+max(c,0),rtol=1e-6),e.inference,e.support.label,flush=True)

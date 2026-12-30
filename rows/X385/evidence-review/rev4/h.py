"""Shared harness of the review of rev 4. Own laws, shipped fits, both mask rules."""
import sys, warnings; warnings.filterwarnings("ignore")
sys.path.insert(0,__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"../../probes/rev4"))
import numpy as np, pandas as pd
from cleverly.longitudinal import LTMLE, DynamicRegimen
from cleverly.longitudinal import estimator as E
from cleverly.msm import MSM, link_for
from sklearn.linear_model import LinearRegression, LogisticRegression
from support import projection, checks
C={}
orig=E._msm_estimates
def cap(data,fits,**k):
    C["d"],C["m"]=data,fits[0]; return orig(data,fits,**k)
E._msm_estimates=cap
rule=DynamicRegimen("r",(lambda h:1.*(h["W"]>.5),),rule_kind="known")
def fparts(data,m,tol=1e-9):
    """Blocks and loadings in floating point: scaled columns, pivoted QR basis, weights only inside a block."""
    from scipy.linalg import qr
    X=np.asarray(m.model.design,float); n,c,p=X.shape
    w=np.asarray(data.weights,float); h=np.asarray(m.model.weights,float)
    fn=link_for(m.model.link); eta=np.einsum("ijp,p->ij",X,m.projection.beta)
    s=np.broadcast_to(fn.slope(fn.inverse(eta)),(n,c))
    live=(w[:,None]>0)&(h>0)&np.any(X!=0,axis=2)
    A=X[live]/np.abs(X[live]).max(0)
    piv=qr(A.T,pivoting=True,mode="r")[1][:p]
    Bi=np.linalg.inv(A[piv]); K=A@Bi
    tol=max(tol,100*np.finfo(float).eps*np.linalg.cond(A))
    K[np.abs(K)<=tol*np.abs(K).max(1,keepdims=True)]=0
    Bi[np.abs(Bi)<=tol*np.abs(Bi).max(1,keepdims=True)]=0
    lab=np.arange(p)
    for r in np.unique(K!=0,axis=0):
        ix=lab[r]; lab[np.isin(lab,ix)]=ix.min()
    g=np.full((n,c),-1); g[live]=lab[np.argmax(K!=0,axis=1)]
    d=(np.broadcast_to(w[:,None],(n,c))*h*s)[live]
    on=np.zeros((n,c,p),bool); read={}; o=np.zeros((live.sum(),p),bool)
    for b in set(lab):
        cols=lab==b; rows=g[live]==b; read[b]=np.any(Bi[:,cols]!=0,axis=1)
        k=K[rows][:,cols]; q=np.sqrt(d[rows]/d[rows].max())
        R=np.linalg.qr(k*q[:,None],mode="r")
        L=k@np.linalg.solve(R.T@R,Bi[:,cols].T) if cols.sum()>1 else k@Bi[:,cols].T
        o[rows]=np.abs(L)>tol*np.maximum(np.abs(L).max(0),1e-300)
    on[live]=o
    return g,read,on
def flagged(parts,j,y,a):
    for mask in checks(parts,j):
        for k,f in enumerate(C["m"].fits):
            st=f.steps[-1]; sc=st.trained_on&(st.clever!=0)&mask[:,k]
            for b in (0,1):
                v=y[sc&(a==b)]
                if v.size and np.ptp(v)==0: return True
    return False
def fit(df,design,terms,plans=None,link="identity",**kw):
    y=df.Y.to_numpy()
    m=MSM(design=design,terms=terms,link=link,design_kind="known",**kw)
    return LTMLE(plans or {"r":rule},msm=m,n_folds=1,random_state=0,q_bounds=(-1,2000),
        outcome_learner=LinearRegression(),treatment_learner=LogisticRegression()).fit(
        df,outcome="Y",treatment=["A"],baseline=[c for c in df if c not in "AY"],time_varying=[[]])

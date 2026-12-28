"""Cell-mean emulator. A rare level holds m0 rows, visits with hazards h; the estimate is its risk at t=K
plus independent normal noise of sd v (the rest of the estimate, variance known). Which rule covers?"""
import numpy as np, itertools, sys, pandas as pd
from joblib import Parallel, delayed
from scipy.stats import norm
from scipy.optimize import brentq
Q=float(sys.argv[1]);B0=float(sys.argv[2]);Z=norm.ppf(.975); A=.025
H=lambda m: 1-A**(1/np.maximum(m,1))
def joint(M,m):
    """max sum M_j d_j subject to prod (1-d_j)^m_j >= A. vectorised over rows by bisection on the multiplier"""
    act=(M>0)&(m>0); r=np.zeros(M.shape[0]); any_=act.any(1)
    if not any_.any(): return r
    M=M[any_];m=m[any_];act=act[any_]
    # 1-d_j = min(1, L m_j/M_j)
    q=np.where(act,m/np.where(act,M,1),np.inf)
    lo=np.full(len(M),-60.);hi=np.full(len(M),60.)
    for _ in range(80):
        mid=(lo+hi)/2; s=np.minimum(1,np.exp(mid)[:,None]*np.where(act,q,1)); g=np.where(act,m*np.log(np.where(act,s,1)),0).sum(1)
        up=g>=np.log(A); hi=np.where(up,mid,hi); lo=np.where(up,lo,mid)
    s=np.minimum(1,np.exp(hi)[:,None]*np.where(act,q,1)); r[any_]=np.where(act,M*(1-s),0).sum(1); return r
def run(m0,h,v,R,seed):
    rng=np.random.default_rng(seed); K=len(h); n=np.full(R,m0); S=np.ones(R); at=[];ev=[];Sb=[]
    for hk in h:
        d=rng.binomial(n,hk); at.append(n);ev.append(d);Sb.append(S); S=S*(1-d/np.maximum(n,1)); n=n-d
    at,ev,Sb=map(lambda x:np.array(x).T,(at,ev,Sb)); ok=(at>0).all(1); at,ev,Sb,S=at[ok],ev[ok],Sb[ok],S[ok]
    if len(S)<R*.02: return None
    lam=ev/at
    with np.errstate(all="ignore"):
        # curve variance: coefficient at k is S(k-1) prod_{later}(1-lam); residual var lam(1-lam)/m
        co=np.array([Sb[:,k]*np.prod(1-lam[:,k+1:],axis=1) for k in range(K)]).T
    Vic=(co**2*lam*(1-lam)/at).sum(1)
    flag=(ev==0)|(ev==at); M=np.where(flag,Sb,0); T=np.where(flag,co,0)
    p=H(at); pc=np.minimum(p,.5)
    B=M**2*pc*(1-pc)/at
    out={"none":0,"A today":(M**2*p*(1-p)/at).sum(1),"B":B.sum(1),
     "reach quad":np.maximum(B,(p*M/Z)**2).sum(1),"reach joint":np.maximum(B.sum(1),(joint(M,at)/Z)**2),
     "tight quad":np.maximum(T**2*pc*(1-pc)/at,(p*T/Z)**2).sum(1),"tight joint":np.maximum((T**2*pc*(1-pc)/at).sum(1),(joint(T,at)/Z)**2)}
    truth=1-np.prod(1-np.array(h)); err=Q*(1-S-truth)+v*rng.standard_normal(len(S)); Vic=Q*Q*Vic; out={k:Q*Q*a for k,a in out.items()}
    f=flag.any(1); r=dict(m0=m0,h=h,v=v,kept=ok.mean(),flag=f.mean())
    w0=np.sqrt(Vic+v*v)
    for k,a in out.items():
        se=np.sqrt(Vic+a+v*v); tr=Q*truth+(1-Q)*B0; est=tr+err; L=lambda p:np.log(p/(1-p)); ok2=(est>0)&(est<1); c=np.where(ok2,np.abs(L(np.clip(est,1e-9,1-1e-9))-L(tr))<=Z*se/np.maximum(est*(1-est),1e-12),True); c=c[ok2] if False else c; r[k]=c.mean(); r[k+"|f"]=c[f].mean() if f.any() else np.nan; r[k+"|w"]=(se/np.maximum(np.sqrt(((Q*(1-S-truth))**2).mean()+v*v),1e-9)).mean()
    return r
if __name__=="__main__":
    g=[.02,.1,.3,.5,.7,.9]; jobs=[]
    for K in (1,2,3):
        hs=list(itertools.product(g,repeat=K)) if K<3 else [x for x in itertools.product([.05,.3,.6,.9],repeat=3)]
        for h in hs:
            for m0 in (1,2,3,5,10,20):
                for v in (.01,.03): jobs.append((m0,h,v))
    rs=Parallel(4,batch_size=50)(delayed(run)(*j,5000,i) for i,j in enumerate(jobs))
    D=pd.DataFrame([r for r in rs if r]); D.to_pickle("/tmp/x353/emul_logit.pkl"); print(len(D))
    cs=["none","A today","B","reach quad","reach joint","tight quad","tight joint"]
    print(pd.DataFrame({c:dict(min=D[c].min(),u90=(D[c]<.90).sum(),u93=(D[c]<.93).sum(),u94=(D[c]<.94).sum(),medw=D[c+"|w"].median(),p95w=D[c+"|w"].quantile(.95)) for c in cs}).T.round(3).to_string())
    for c in ("reach quad",): print(c); print(D.nsmallest(6,c)[["m0","h","v","kept","flag"]+cs].round(3).to_string())

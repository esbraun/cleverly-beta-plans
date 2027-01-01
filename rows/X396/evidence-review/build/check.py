"""The built addition against a plain loop written from the plan, and coverage. Args: start stop laws"""
import sys,warnings,json; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from scipy.stats import norm
from cleverly.estimators import AdaptiveIPTW
from cleverly.interventions import Static,Rule,Stochastic
from tests.studies import adaptive_iptw_laws as laws
saved=[]; orig=AdaptiveIPTW._assemble
def cap(self,data,nu,solved,*a): saved.append((nu,solved)); return orig(self,data,nu,solved,*a)
AdaptiveIPTW._assemble=cap
Z=norm.isf(.025)
def reach(order,mass,y,val,atol=0.):
    ix=np.argsort(-order,kind="stable"); best=0.
    for k in range(1,len(ix)+1):
        if k<len(ix):
            a,b=order[ix[k-1]],order[ix[k]]
            if (np.isinf(a) and np.isinf(b)) or (np.isfinite(a) and np.isfinite(b) and abs(a-b)<=max(atol,1e-9*max(abs(a),abs(b)))): continue
        s=y[ix[:k]]; s=s[~np.isnan(s)]
        if len(s) and len(set(s))>1: break
        if len(s) and val is not None and s[0]!=val: break
        q=1. if not len(s) else 1-.025**(1/len(s))
        best=max(best,q*mass[ix[:k]].sum())
    return best
def mine(nu,solved,form,w,A,Y,i1,i0,rows):
    """rows: boolean scope."""
    R=nu.regimes; n=len(Y); P=[np.asarray(R.column(c),float) for c in (i1,i0)]; K=P[0].shape[1]
    G=[np.ones((n,K)) for _ in P];Q=[np.zeros((n,K)) for _ in P];L=[np.zeros((n,K)) for _ in P]
    for s in solved:
        if s.spec.owner not in (i1,i0): continue
        j=0 if s.spec.owner==i1 else 1
        g,r=(s.mechanism_initial,s.regression_initial) if form=="one_step" else (s.mechanism,s.regression)
        for i in np.flatnonzero(rows):
            col=int(np.argmax(s.spec.arm_weights[i])); det=R.column(s.spec.owner)[i].max()==1 and s.spec.kind!="regime_arm"
            T=Y[i]*(1. if det else P[j][i,col])
            G[j][i,col]=g[i];Q[j][i,col]=s.regression_initial[i]
            if A[i]==col: L[j][i,col]=(T-r[i])/g[i]
    raw=np.asarray(nu.propensity.values); W=w[rows].sum(); tot=0.
    for a in range(K):
        d=P[0][:,a]-P[1][:,a]; d=np.where(abs(d)<=1e-12*np.maximum(P[0][:,a],P[1][:,a]),0,d)
        for o,sg in ((0,1),(1,-1)):
            m=rows&(w>0)&(sg*d>0)
            if not m.any(): continue
            M=w[m]*abs(d[m]); y=np.where(A[m]==a,Y[m].astype(float),np.nan)
            with np.errstate(divide="ignore"):
                B=max(reach(M/raw[m,a],M,y,None),reach(M/G[o][m,a],M,y,None),reach(-Q[o][m,a],M,y,0,1e-10),reach(Q[o][m,a],M,y,1,1e-10))
            V=((w[m]*(L[0][m,a]-L[1][m,a]))**2).sum()/W**2
            tot+=max(0.,(B/W/Z)**2-V)
    return tot
def st(f,name):
    def p(w): return f(np.asarray(w["S"]).astype(int),np.asarray(w["X"],float))
    return Stochastic(p,name=name,density_kind="known")
def two(u): return np.column_stack([1-u,u])
def sample(law,i,form):
    r=np.random.default_rng([20270101,i,len(law)]); n=1500; S=r.choice(3,n,p=[.85,.1,.05]); X=r.uniform(-1,1,n); kw={}; w=np.ones(n); strata=None
    g=two(np.array([.4,.15,.06])[S]+.03*X); q=np.array([.2,.08,.1])[S]
    pol=[Static(0,name="a"),Rule(lambda w:(np.asarray(w["S"])>0).astype(int),name="b",rule_kind="known")]
    if law=="weights": w=r.choice([0.,1.,7.],n,p=[.1,.6,.3]); kw=dict(weights="w",mechanism_law="target")
    if law=="stoch": pol=[st(lambda s,x:two(.3+.2*x),"a"),st(lambda s,x:two(np.where(s>0,.9,.3+.2*x)),"b")]
    if law=="mixed": pol=[st(lambda s,x:two(np.where(s==2,.5,.05)),"a"),Rule(lambda w:(np.asarray(w["S"])>0).astype(int),name="b",rule_kind="known")]
    if law=="three":
        b=np.array([.1,.06,.05])[S]; c=np.full(n,.2); g=np.column_stack([1-b-c,b,c])
        pol=[st(lambda s,x:np.column_stack([np.full(len(s),.8),.1*(s==0),.2-.1*(s==0)]),"a"),st(lambda s,x:np.column_stack([np.where(s>0,.1,.8),np.where(s>0,.7,.1),np.where(s>0,.2,.1)]),"b")]
    if law=="strata": strata=(X>0).astype(int)
    A=(r.random(n)[:,None]>g.cumsum(1)).sum(1); Y=r.binomial(1,q)
    d=pd.DataFrame(dict(Y=Y,A=A,S=S,X=X,w=w)); cov=["S","X"]
    if strata is not None: d["Z"]=strata; kw["strata"]=["Z"]; cov.append("Z")
    saved.clear()
    f=AdaptiveIPTW(reduced_outcome_learner=laws.DesignBasisGLM(1),form=form,n_folds=5,cross_fit=True,random_state=i,simultaneous=False,interventions=pol).fit(d,outcome="Y",treatment="A",covariates=cov,treatment_probabilities=g,**kw).single()
    return f,w,A,Y,strata
if __name__=="__main__":
    for law in sys.argv[3].split(","):
        for i in range(int(sys.argv[1]),int(sys.argv[2])):
            for form in ("targeted","one_step"):
                f,w,A,Y,Z_=sample(law,i,form); nu,solved=saved[-1]; out=[]
                for k,e in f.estimates.items():
                    if not k.startswith("ate"): continue
                    rows=np.ones(len(Y),bool)
                    if "[Z=" in k: rows=Z_==int(k.split("[Z=")[1][0])
                    c={str(nu.regimes.label(x)):x for x in nu.regimes.codes}; a1,a0=k.split("[")[1].split("]")[0].split(" vs ")
                    t=mine(nu,solved,form,w,A,Y,c[a1],c[a0],rows); ok=abs(t-e._added)<=1e-9*max(t,1e-12)
                    out.append((k,ok,round(float(t**.5),6),round(float(e._added**.5),6),int(e.ci[0]<=0<=e.ci[1]),e.supplies_inference))
                print(law,i,form,out,flush=True)

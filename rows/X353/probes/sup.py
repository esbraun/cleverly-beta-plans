"""Supported hazard fits that read a thin (node, level) cell.
usage: sup.py design reps seed n p1 q1 h1 bounds"""
import sys,os
os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd, json
from joblib import Parallel, delayed
from sklearn.linear_model import LogisticRegression
from cleverly.longitudinal import LTMLE, LongitudinalData, DynamicRegimen
from cleverly.interventions import Stochastic
from cleverly.inference.node_variance import hazard_bound
from scipy import stats
sys.path.insert(0,'/tmp/x353'); import proto
LR=lambda: LogisticRegression(C=1e6,max_iter=2000)
def draw(kind,n,p1,h1,rng,h0=.1,c=.03):
    """a: rare level (1 in 'stay', 2 in 'three'); hazard h1 a visit on it, h0 off it; dropout c"""
    w=rng.binomial(1,.5,n)
    a=rng.binomial(1,p1,n) if kind=="stay" else np.where(rng.random(n)<p1,2,rng.binomial(1,.4,n))
    rare=a==(1 if kind=="stay" else 2)
    d={"W":w.astype(float)}
    alive=np.ones(n,bool); T=np.full(n,3.);E=np.zeros(n,int); done=np.zeros(n,bool)
    cur=a.copy()
    for k in (1,2,3):
        if kind=="stay" and k>1: cur=np.where(rng.random(n)<.1,1-cur,cur)
        C=rng.random(n)>c
        hz=np.where((cur==1) if kind=="stay" else rare,h1,h0)
        y=rng.random(n)<hz
        d[f"A{k}"]=np.where(alive,cur,np.nan); d[f"C{k}"]=np.where(alive,C,np.nan)
        obs=alive&C; d[f"Y{k}"]=np.where(obs,y,np.nan)
        nd=alive&~C; T[nd]=k-0; E[nd]=0; done|=nd
        ev=obs&y; T[ev]=k;E[ev]=1
        alive=obs&~y
    if kind=="stay": return pd.DataFrame(d)
    return d,a,rare
def regs(kind,q1):
    if kind=="stay":
        return {"stay":DynamicRegimen("stay",(Stochastic(lambda h:np.tile([1-q1,q1],(len(h),1)),"q",density_kind="known"),)+tuple(
             Stochastic((lambda k:(lambda h:np.column_stack([1.-h[f"A{k-1}"],1.*h[f"A{k-1}"]])))(k),f"s{k}",density_kind="known") for k in (2,3))),"never":0}
def one(kind,seed,n,p1,q1,h1,gb):
    rng=np.random.default_rng([seed,7]); 
    fr=draw(kind,n,p1,h1,rng)
    s={} if gb is None else dict(g_bounds=gb)
    try:
        r=LTMLE(regs(kind,q1),reference="never",n_folds=1,simultaneous=False,survival_model="hazard",targeting="iterative",random_state=0,outcome_learner=LR(),treatment_learner=LR(),censoring_learner=LR(),**s).fit(fr,treatment=["A1","A2","A3"],outcome=["Y1","Y2","Y3"],censoring=["C1","C2","C3"],baseline=["W"])
    except Exception as x: return [dict(seed=seed,err=type(x).__name__+str(x)[:150])]
    out=[]
    truth={t:q1*(1-(1-h1)**t)+(1-q1)*(1-(1-.1)**t) for t in (1,2,3)}
    for t in (1,2,3):
        k=f"risk_regimen[stay @ t={t}]"; e=r.estimates[k]
        lo,hi=e.ci()if callable(getattr(e,'ci',None)) else e.ci
        nd=[] if e.node is None else [(int(x.node),int(x.units),float(x.value)) for x in e.node.loadings.nodes if x.level==k]
        from cleverly.longitudinal.sequential import boundary_cells,boundary_coefficient
        f=r.fits[f"stay @ t={t}"]; cells=[]
        for c in boundary_cells(f):
            C=np.abs(boundary_coefficient(f,c.time))*c.rows*c.terms
            cells.append((c.time,int((C>0).sum()),C.sum()/n,(C**2).sum()/n**2,proto.MASS[id(c.rows)][1],q1*(1-h1)**(c.time-1) if C.max()>0 and c.rows.sum()<n*.2 else 0))
        out.append(dict(cells=cells,seed=seed,t=t,psi=e.psi,se=e.std_error,node=0. if e.node is None else e.node.node_variance**.5,lo=lo,hi=hi,truth=truth[t],inf=e.inference,label=e.support.label if hasattr(e.support,'label') else str(e.support),why=str(e.support.reason)[:200],nodes=nd,kish=r.fits[f"stay @ t={t}"].effective_n))
    return out
Z=stats.norm.ppf(.975)
def cand(D):
    """standard error of each rule from the stored parts"""
    V=D.se**2-D.node**2; R={}
    def add(f): return np.array([sum(f(*c) for c in v) for v in D.cells])
    H=lambda m: hazard_bound(m,.05) if m else 1.
    R["none"]=V; R["A today"]=D.se**2
    R["B p<=1/2"]=V+add(lambda t,m,a,b,M,T: b*(lambda p:p*(1-p))(min(H(m),.5)))
    R["C reach"]=V+add(lambda t,m,a,b,M,T: max(b*(lambda p:p*(1-p))(min(H(m),.5)),(H(m)*a/Z)**2))
    R["D reach+plug mass"]=V+add(lambda t,m,a,b,M,T: max(b*(lambda p:p*(1-p))(min(H(m),.5)),(H(m)*max(a,M)/Z)**2))
    R["E reach, true mass"]=V+add(lambda t,m,a,b,M,T: max(b*(lambda p:p*(1-p))(min(H(m),.5)),(H(m)*max(a,T)/Z)**2))
    return {k:np.sqrt(v) for k,v in R.items()}
def report(D):
    D=D[D.label=="supported"].reset_index(drop=True)
    D["m"]=[min([c[1] for c in v],default=99) for v in D.cells]
    D["thin"]=pd.cut(D.m,[0,1,2,3,5,20,98,99],labels=["1","2","3","4-5","6-20","21+","none"])
    out={}
    for k,se in cand(D).items():
        cov=(np.abs(D.psi-D.truth)<=Z*se); g=cov.groupby(D.thin,observed=True).mean(); g["all"]=cov.mean(); g["width"]=(se/D.se).mean(); out[k]=g
    T=pd.DataFrame(out).round(3); T["n"]=D.groupby("thin",observed=True).size(); print(D.law.iloc[0] if "law" in D else ""); print(T.to_string())
if __name__=="__main__":
    kind,R,seed,n,p1,q1,h1=sys.argv[1],*map(float,sys.argv[2:8]); gb=None if len(sys.argv)<9 else float(sys.argv[8])
    rows=sum(Parallel(4)(delayed(one)(kind,int(seed*100000+i),int(n),p1,q1,h1,gb) for i in range(int(R))),[])
    D=pd.DataFrame(rows)
    if "err" in D: print(D.err.value_counts().to_string()); D=D[D.err.isna()]
    if "psi" not in D: sys.exit()
    D["law"]=" ".join(sys.argv[1:]); D.to_pickle(f"/tmp/x353/out_{'_'.join(sys.argv[1:])}.pkl"); report(D)

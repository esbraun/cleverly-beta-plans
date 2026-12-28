"""X351 finished change: the review's findings. PYTHONPATH=<library root>; python finished_repro.py newton|solved|hazard (the last is slow: use finished_hazard.py for one case)."""
import os,sys,warnings
for k in("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[k]="1"
import numpy as np
from multiprocessing import Pool
from sklearn.dummy import DummyRegressor
from sklearn.tree import DecisionTreeClassifier
import tests.unit.test_projection_basis as P,tests.unit.test_projection_basis_longitudinal as L
from cleverly.longitudinal import hazard,LTMLE
from cleverly.msm import MSM
from cleverly.fluctuation._score import StopContext
warnings.simplefilter("ignore")
def lfit(d,rule,**kw):
    seen=[];w=hazard.walk_curve
    def spy(*a,**k): s,f=w(*a,**k);seen.append(f);return s,f
    hazard.walk_curve=spy;ol=kw.pop("outcome_learner",None);cls=LTMLE
    class Wrapped:
        def __init__(self,*a,**k): self.m=cls(*a,**{**k,**({} if ol is None else dict(outcome_learner=ol))})
        def fit(self,data,**c): return self.m.fit(data,**{**c,**{n:v for n,v in(("id","id"),("weights","wt")) if v in data}})
    L.LTMLE=Wrapped
    try: r=L.fit(d,**L.HAZARD,**({} if rule=="relative" else dict(stopping=rule)),**kw)
    finally: hazard.walk_curve=w;L.LTMLE=cls
    e=list(r.estimates.values())[-1];f=seen[0];return e.psi,e.plugin_std_error,f.n_iter,f.converged,f.rule_ratio,f.relative_score
def hz(t):
    kind,arg,rule,shift=t
    if kind=="cell":
        wt,alpha,ev=arg;d=L.frame(n=120);c=np.arange(120)<8;d["W"]=c.astype(float)+shift;d["wt"]=np.where(c,wt,1.);d.loc[:7,"A"]=np.arange(8)%2;d.loc[:7,["Y1","Y2"]]=0
        if ev is False: pass
        return t,lfit(d,rule,step_size=.02,alpha=alpha,outcome_learner=DecisionTreeClassifier(random_state=0))
    seed,K,tol=arg;d=L.frame(n=120,seed=seed);d["id"]=np.arange(120)%K
    u=1.
    if shift: d["W"]=50+10*d.W;u=10.
    r=lfit(d,rule,step_size=.01,tol=tol);return t,(r[0]*u,r[1]*u,*r[2:])
def nw(t):
    cols,u,rule,seed=t;d=P.frame(seed=seed)
    if cols==1:
        d["Y"]+=4*d.A;m=MSM(design=lambda a,x:np.full((len(x["V"]),1),a*u),terms=("dose",),link="identity",design_kind="known");kw=dict(outcome_learner=DummyRegressor())
    else: m=MSM(design=lambda a,x:P.design(a,x)*u,terms=("one","a","V","a:V"),link="identity",design_kind="known");kw={}
    r=P.fit(d,msm=m,stopping=rule,**kw);es=list(r.estimates.values());f=r.fluctuations["msm"]
    return t,(np.array([e.psi*u for e in es]),np.array([e.plugin_std_error*u for e in es]),f.converged,f.rule_ratio)
def sv(t):
    kind,K,u,seed,rule=t;z=P.law(kind,seed);B=u*np.eye(3) if u>0 else np.diag([1.,-u,1.]);st=StopContext(None if K is None else np.arange(300)%K,1.)
    a=P.newton(z,B);b=P.newton(z,B,stopping=rule,stop=st);return t,(a.converged,b.converged,b.rule_ratio,b.relative_score_norm)
if __name__=="__main__":
    m=sys.argv[1]
    with Pool(4) as p:
        if m=="hazard":
            J=[("cell",(w,al,0),"scaled_var",s) for w,al in((.001,.9999995),(1.,.9999995),(.001,.9995),(1.,.9995)) for s in(0,1)]+[("cluster",(sd,K,tol),"scaled_var",s) for K,tol in((3,4e-11),(3,1e-10),(4,1e-10)) for sd in range(3) for s in(0,1)]
            for t,r in p.imap(hz,J): print(*t,"| psi %.8f se %.5f steps %d converged %s ratio %.4g raw score %.3g"%r,flush=True)
        if m=="newton":
            J=[(c,u,r,s) for c in(1,4) for r in("scaled_var","sample_size") for s in range(6) for u in(1.,1e-2,1e-3,1e-4,1e-5,1e-6)];R=dict(p.imap(nw,J,4))
            for c in(1,4):
                for r in("scaled_var","sample_size"):
                    for u in(1e-2,1e-3,1e-4,1e-5,1e-6): print(c,"columns",r,"times",u,"largest move %.2e SE"%max(abs((R[c,u,r,s][0]-R[c,1.,r,s][0])/R[c,1.,r,s][1]).max() for s in range(6)),"converged",sum(R[c,u,r,s][2] for s in range(6)),"of 6")
        if m=="solved":
            J=[(k,K,u,s,r) for k in("binary","lone") for K in(None,2,3,10) for u in(1.,.01,1e-4,-1e-2,-1e-4) for r in("scaled_var","sample_size") for s in range(40)];N={}
            for t,o in p.imap(sv,J,16): N.setdefault((*t[:3],t[4]),[]).append(o)
            for k,v in N.items():
                print(*k,"default solved",sum(x[0] for x in v),"declared met",sum(x[1] for x in v),"solved but not met",sum(x[0] and not x[1] for x in v),"largest ratio %.3g"%max(x[2] for x in v))

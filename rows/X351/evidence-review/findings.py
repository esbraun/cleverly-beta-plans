"""X351 check: each finding on its own input and on inputs an ordinary user could bring. PYTHONPATH=../evidence; python findings.py b1|b2|b3|b4. The same PYTHONPATH serves every script here."""
import os,sys,warnings
for k in("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[k]="1"
import numpy as np,pandas as pd
from multiprocessing import Pool
from sklearn.linear_model import LinearRegression
from sklearn.dummy import DummyClassifier
import probe,prototype as P,fix,routes
import cleverly.estimators.targeting as T
from cleverly.estimators import TMLE
from cleverly.msm import MSM
def ver(v): T.solve_one_step=P.shipped if v=="main" else P.solve; P.METRIC="info"; fix.FIX.clear(); fix.FIX.update({"tol","form","rank"} if v=="fix" else ())
def fit(f,**kw):
    k=dict(outcome_learner=LinearRegression(),treatment_learner=DummyClassifier(),cross_fit=False,simultaneous=False,random_state=7,q_bounds=(-10.,25.));k.update(kw)
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        try: r=TMLE(**k).fit(f,outcome="Y",treatment="A",covariates=["V","W"]).single()
        except Exception as x: return type(x).__name__+": "+str(x)[:130]
    e=list(r.estimates.values())[-1];fl=next(iter(r.fluctuations.values()))
    return e.psi,e.plugin_std_error,fl.n_iter,fl.converged,sum("argeting" in str(w.message) for w in ws)
def b1(t):
    v,law,tol,seed,(lo,hi)=t;ver(v)
    if law=="rare":
        f=probe.frame(seed,300,"binary");f["V"]=0.;f.loc[:4,"V"]=1.;f["Y"]+=3*f.V*f.A
    else: f=probe.frame(seed,300,law)
    f["V"]=lo+(hi-lo)*f.V
    r=fit(f,targeting="one_step",tol=tol,**probe.axis("difference"))
    return t,r if isinstance(r,str) else (r[0]*(hi-lo),r[1]*abs(hi-lo),*r[2:])
def b2(t):
    v,b,rule,seed=t;ver(v)
    def d(a,x): return probe.design(a,x)@np.array([[1,0,0,0],[-1,1,0,0],[-1,0,1,0],[1,-1,-1,b]])
    r=fit(probe.frame(seed,300,"binary"),target_weights=True,targeting="one_step",stopping=rule,msm=MSM(design=d,terms=("i","a","v","av"),link="identity",design_kind="known"))
    return t,r if isinstance(r,str) else (r[0]*b,r[1]*b,*r[2:])
def b4(t):
    v,which,b,rule,seed=t;ver(v)
    f=probe.frame(seed,300,"binary");m=b if which=="all" else 1.
    if which=="V": f["V"]*=b
    def d(a,x): return m*probe.design(a,x)
    r=fit(f,cross_fit=True,n_folds=5,targeting_scheme="pooled",stopping=rule,msm=MSM(design=d,terms=("i","a","v","av"),link="identity",design_kind="known"))
    return t,r if isinstance(r,str) else (r[0]*b,r[1]*b,*r[2:])
def b3(t):
    which,b,rule=t;ver("main")
    d=routes.ldesign
    if which=="all": routes.ldesign=lambda *a:b*d(*a); c=(0,1)
    else: c=(0,b)
    r=routes.job(("ltmle",dict(survival_model="hazard",targeting="one_step",**({} if rule=="relative" else dict(stopping=rule))),c))
    routes.ldesign=d
    return (which,b,rule),(*( (r[1]*(b if which=="all" else 1),r[2]*(b if which=="all" else 1),r[3]) if len(r)>2 else r[1:]),)
if __name__=="__main__":
    J={"b1":[(v,l,tol,s,c) for l in("rare","binary","age") for tol in(.005,1e-3,1e-4,1e-6,1e-10) for s in(7,) for v in("main","plan") for c in((0,1),(2,3),(50,60))],
     "b2":[(v,b,r,7) for r in("scaled_var","relative") for v in("main","plan") for b in(1,10,.1)],
     "b3":[(w,b,r) for r in("relative","scaled_var") for w,bs in(("all",(1,1e-3,1e-5,1e-6)),("W",(1,1e-3,1e-4,1e-5,1e-6,1e-8))) for b in bs],
     "b4":[("main",w,b,r,7) for r in("relative","scaled_var") for w in("all","V") for b in(1,1e-3,1e-4,1e-6,1e-8)]}[sys.argv[1]]
    with Pool(4) as p:
        for t,r in p.imap(globals()[sys.argv[1]],J): print(*t,"|",r if isinstance(r,str) else " ".join(f"{x:.8g}" if isinstance(x,float) else str(x) for x in r),flush=True)

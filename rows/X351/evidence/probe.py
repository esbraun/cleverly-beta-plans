"""X351: what a one-step projection reports as the modifier is recoded. Run at cleverly-tmle 581e1a3a: python probe.py"""
import os
os.environ["OMP_NUM_THREADS"]="1"
import sys,time,warnings
from multiprocessing import Pool
import numpy as np,pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LinearRegression
from cleverly.bases import Linear,Modifiers
from cleverly.effect_modification import EffectModification
from cleverly.estimators import TMLE
from cleverly.msm import MSM
def design(a,x):
    one=np.ones(len(x["V"])); return np.column_stack([one,one*float(a),x["V"],float(a)*np.asarray(x["V"])])
def axis(n):
    if n in("difference","log_ratio"): return dict(effect_modification=EffectModification(Linear(["V"]),Modifiers(["V"]),n))
    return dict(msm=MSM(design=design,terms=("i","a","V","a:V"),link=n,design_kind="known"))
def frame(seed,n,kind):
    r=np.random.default_rng(seed)
    v=r.binomial(1,.3,n).astype(float) if kind=="binary" else r.normal(size=n)
    w=r.normal(size=n);a=r.binomial(1,.5,n)
    # the outcome model below leaves out a:V, so targeting has work to do
    return pd.DataFrame(dict(Y=5+.5*w+a*(1+v)+.5*v+r.normal(size=n),A=a,V=v,W=w))
CODE={"binary":((0,1),(1,0),(37.2,41.9),(-1.1,2.3)),"age":((0,1),(50,60),(0,1000),(50000,70000))}
def job(t):
    kind,n,ax,scheme,rule,targeting,seed,(lo,hi)=t
    f=frame(seed,n,kind);f["V"]=lo+(hi-lo)*f["V"]
    s=time.time()
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        try:
            r=TMLE(outcome_learner=LinearRegression(),treatment_learner=DummyClassifier(),n_folds=5,random_state=seed,simultaneous=False,
              targeting=targeting,stopping=rule,q_bounds=(-10.,25.) if ax!="log_ratio" else (0.,20.),
              **({"cross_fit":False} if scheme=="in_sample" else {"targeting_scheme":scheme}),**axis(ax)).fit(f,outcome="Y",treatment="A",covariates=["V","W"]).single()
            e=list(r.estimates.values())[-1];fl=next(iter(r.fluctuations.values()))
            conv=[x.converged for x in (fl.folds or (fl,))] if hasattr(fl,"folds") else [fl.converged]
            if getattr(fl,"projection",None) is not None: conv.append(fl.projection.converged)
            return t,e.psi*(hi-lo),e.plugin_std_error*abs(hi-lo),str(e.inference)+" ci "+",".join(f"{x*(hi-lo):.6f}" for x in sorted(e.confidence_interval() if callable(getattr(e,"confidence_interval",None)) else e.ci)) + " "+str(e.support_status if hasattr(e,"support_status") else ""),all(conv),fl.n_iter,sum("argeting" in str(w.message) for w in ws),time.time()-s
        except Exception as x: return t,type(x).__name__+str(x)[:150]
if __name__=="__main__":
    jobs=[(k,n,ax,sc,ru,ta,0,c) for k,n in(("binary",300),("age",1000)) for ax in("difference","identity","log_ratio","log") for sc in("pooled","in_sample","fold") for ru,ta in(("relative","iterative"),("scaled_var","iterative"),("relative","one_step"),("scaled_var","one_step")) for c in CODE[k]]
    if len(sys.argv)>1: jobs=[j for j in jobs if j[0]==sys.argv[1] and j[2] in sys.argv[2].split(",")]
    with Pool(4) as p:
        for r in p.imap(job,jobs,1):
            t=r[0]
            print(*t[:6],t[7],*(r[1:] if len(r)==2 else (f"{r[1]:+.5f} se {r[2]:.4f}",r[3],"conv" if r[4] else "NOTconv",r[5],f"warn{r[6]}",f"{r[7]:.1f}s")),flush=True)

"""Other solvers that read a user-coded projection: step_bound on TMLE; LTMLE working models."""
import os,sys,warnings
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np,pandas as pd
from multiprocessing import Pool
from sklearn.linear_model import LinearRegression,LogisticRegression
from sklearn.dummy import DummyClassifier,DummyRegressor
import probe
from cleverly.estimators import TMLE
from cleverly.longitudinal import LTMLE
from cleverly.msm import MSM
def ldata(seed,n,lo,hi,surv):
    r=np.random.default_rng(seed);w=r.normal(size=n);a=r.binomial(1,.5,n)
    h=lambda t:1/(1+np.exp(-(-1.6+.3*t+a*(-.4+.6*w)+.3*w)))
    y1=r.binomial(1,h(0));y2=np.where(y1==1,1,r.binomial(1,h(1)))
    d=pd.DataFrame(dict(W=lo+(hi-lo)*w,A=a,Y1=y1,Y2=y2,C1=1,C2=1)); return d
def ldesign(label,horizon,x):
    w=np.asarray(x["W"],float);a=float(str(label)=="treat")
    return np.column_stack([np.ones_like(w),np.full_like(w,a),w,a*w])
def job(t):
    route,kw,c=t;lo,hi=c;warned=0
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        try:
            if route.startswith("tmle"):
                f=probe.frame(0,1000,"age");f["V"]=lo+(hi-lo)*f["V"]
                r=TMLE(outcome_learner=LinearRegression(),treatment_learner=DummyClassifier(),random_state=0,simultaneous=False,q_bounds=(-10.,25.),**kw,**probe.axis("difference" if route=="tmle em" else "identity")).fit(f,outcome="Y",treatment="A",covariates=["V","W"]).single()
            else:
                f=ldata(0,1500,lo,hi,True)
                r=LTMLE({"treat":1,"control":0},n_folds=1,msm=MSM(design=ldesign,terms=("i","a","W","a:W"),design_kind="known",link="logit"),
                  outcome_learner=DummyClassifier(),treatment_learner=DummyClassifier(),censoring_learner=DummyClassifier(),**({} if "survival_model" in kw else dict(pseudo_learner=DummyRegressor())),**kw).fit(f,**FIT)
            es=r.estimates; k=[x for x in es][-1];e=es[k]
            return t,e.psi*(hi-lo),e.plugin_std_error*(hi-lo),[type(w.message).__name__+":"+str(w.message)[:110] for w in ws][:2]
        except Exception as x: return t,type(x).__name__+": "+str(x)[:300]
FIT=dict(treatment="A",outcome=["Y1","Y2"],baseline=["W"],censoring=["C1","C2"],time_varying=[[],[]])
if __name__=="__main__":
    C=((0,1),(50,60),(0,1000)); J=[]
    for ro in(() if "l" in sys.argv else ("tmle em","tmle msm")):
        for kw in(dict(step_bound=.05,max_iter=500),dict(step_bound=.05,max_iter=500,step_search=False,iterate="best"),dict(step_bound=.05,max_iter=500,stopping="scaled_var"),dict(stopping="scaled_var"),dict(iterate="best")): J+=[(ro,kw,c) for c in C]
    for kw in(dict(),dict(step_bound=.05,max_iter=500),dict(stopping="scaled_var"),dict(step_bound=.05,max_iter=500,stopping="scaled_var"),dict(survival_model="hazard",targeting="one_step"),dict(survival_model="hazard",targeting="one_step",stopping="scaled_var"),dict(survival_model="hazard",targeting="one_step",stopping="sample_size")): J+=[("ltmle",kw,c) for c in C]
    with Pool(4) as p:
        for r in p.imap(job,J):
            print(r[0][0],r[0][1],r[0][2],*(r[1:] if len(r)==2 else (f"{r[1]:.6f} se {r[2]:.4f} warn {r[3]}",)),flush=True)

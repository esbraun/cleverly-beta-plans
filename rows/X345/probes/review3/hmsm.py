import warnings,numpy as np,pandas as pd,sys
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression as Log, LinearRegression as Lin
from cleverly.longitudinal import LTMLE
from cleverly.msm import MSM
def des(label,horizon,frame):
    return np.column_stack([np.ones(len(frame)),np.full(len(frame),float(label=="always")),np.full(len(frame),float(horizon))])
n=600
for model in ("iterated_mean","hazard"):
  for s in range(4):
    rng=np.random.default_rng(s);W=rng.normal(size=n);A=rng.binomial(1,.5,n)
    T=np.full(n,4);E=np.zeros(n,int);risk=np.ones(n,bool)
    for t in range(1,5):
        h=np.where((A==0)&(t==2),0,.08)   # node 2 level 0 no event
        e=risk&(rng.random(n)<h);T[e]=t;E[e]=1;risk&=~e
    d={"W":W,"A":A}
    for t in range(1,5): d[f"Y{t}"]=((T<=t)&(E==1)).astype(int)
    d=pd.DataFrame(d)
    try:
        kw=dict(survival_model=model,targeting="one_step") if model=="hazard" else dict(pseudo_learner=Lin())
        r=LTMLE({"always":1,"never":0},msm=MSM(design=des,terms=("(intercept)","trt","t"),design_kind="known"),outcome_learner=Log(),treatment_learner=Log(),pseudo_learner=Lin(),random_state=1,n_folds=1,**kw).fit(d,outcome=["Y1","Y2","Y3","Y4"],treatment=["A"],baseline=["W"]) if False else None
        for tv in ([[],[],[],[]],):
            for t in range(1,5): d[f"A{t}"]=np.where((T<t),np.nan,A)
            r=LTMLE({"always":1,"never":0},msm=MSM(design=des,terms=("(intercept)","trt","t"),design_kind="known"),outcome_learner=Log(),treatment_learner=Log(),random_state=1,n_folds=1,**kw).fit(d,outcome=["Y1","Y2","Y3","Y4"],treatment=["A1","A2","A3","A4"],baseline=["W"],time_varying=tv)
        print(model,s,{k:(round(e.psi,3),e.inference) for k,e in r.estimates.items()})
    except Exception as x: print(model,s,type(x).__name__,str(x)[:300])

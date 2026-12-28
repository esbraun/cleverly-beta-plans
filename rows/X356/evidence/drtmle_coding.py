import warnings,sys,numpy as np
import probe
from multiprocessing import Pool
from sklearn.linear_model import LinearRegression,LogisticRegression
from cleverly.estimators import DRTMLE
from cleverly.effect_modification import EffectModification
from cleverly.bases import Linear,Modifiers
def f1(a):
    kw,(lo,hi)=a; f=probe.frame(0,600,"age");f["V"]=lo+(hi-lo)*f["V"]
    with warnings.catch_warnings(record=True) as ws:
        warnings.simplefilter("always")
        try:
            r=DRTMLE(outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(C=np.inf),cross_fit=False,simultaneous=False,q_bounds=(-10.,25.),random_state=0,effect_modification=EffectModification(Linear(["V"]),Modifiers(["V"]),"difference"),**kw).fit(f,outcome="Y",treatment="A",covariates=["V","W"]).single()
            e=list(r.estimates.values())[-1];return a,round(e.psi*(hi-lo),7),[str(w.message)[:90] for w in ws][:1]
        except Exception as x: return a,type(x).__name__+str(x)[:200]
if __name__=="__main__":
    with Pool(4) as p:
        for r in p.imap(f1,[(k,c) for k in({},dict(step_bound=.05,max_iter=300),dict(stopping="scaled_var"),dict(iterate="best")) for c in((0,1),(50,60),(0,1000))]): print(*r)

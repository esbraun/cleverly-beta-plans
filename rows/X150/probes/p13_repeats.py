"""CV-TMLE repeats: reported estimate and variance follow the median rule (exact)."""
import warnings, numpy as np
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE, RiskRatio
from _law import *
LR=lambda: LogisticRegression(max_iter=2000)
df=draw(1500,31)
st=CausalStudy(df,design=PointTreatment(outcome="Y",treatment="A",adjustment=COV))
res=[]
for est,nm,log in [(ATE(reference=0),"ate",False),(RiskRatio(reference=0),"rr",True)]:
  for R in [3,4]:
    r=st.identify(est).estimate(outcome_learner=LR(),treatment_learner=LR(),random_state=5,repeats=R)
    reps=r.repeats
    print(type(reps), len(reps) if hasattr(reps,'__len__') else reps)
    ps=[]; vs=[]
    for d in reps:
        p=d.psi[nm]; di=d.inference[nm]
        if nm=="rr" and len(ps)==0: print("   DrawInference", di)
        if log: ps.append(np.log(p)); vs.append(di.se**2)  # DrawInference.se is on the inference (log) scale
        else: ps.append(p); vs.append(di.se**2)
    ps=np.array(ps); med=np.median(ps)
    rep=r[nm]
    got=np.log(rep.psi) if log else rep.psi
    ok=abs(got-med)<1e-12; res.append(ok); print(f"{'PASS' if ok else 'FAIL'} {nm} R={R} median of draws: got {got:.10g} want {med:.10g}; draws {ps}")
    if True:
        v=np.median(np.array(vs)+(ps-med)**2)
        got=rep.std_error**2  # std_error of a ratio is the log-scale SE (summary note)
        ok=abs(got-v)<1e-12*max(1,v); res.append(ok); print(f"{'PASS' if ok else 'FAIL'} {nm} R={R} split-adjusted var: got {got:.10g} want {v:.10g}")
print("ALL PASS" if all(res) else "FAIL")

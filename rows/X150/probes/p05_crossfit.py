"""C2/T1 exact: CV-TMLE schemes with oracle nuisances against hand computation; fold plan checks."""
import numpy as np, warnings
warnings.filterwarnings("ignore")
from scipy.optimize import root
from cleverly import CausalStudy, PointTreatment, ATE
from cleverly.estimators import TMLE
from _law import *
df=draw(3000,4,"binary")
W=df[list(COV)].to_numpy(); A=df.A.to_numpy(); Y=df.Y.to_numpy(); n=len(Y)
g=g_true(W); Q1,Q0=Q_bin(1,W),Q_bin(0,W); QA=np.where(A==1,Q1,Q0)
def hand(idx, w=None):
    w=np.ones(len(idx)) if w is None else w
    H=np.column_stack([A[idx]/g[idx],(1-A[idx])/(1-g[idx])])
    e=root(lambda e: H.T@(w*(Y[idx]-expit(logit(QA[idx])+H@e)))/len(idx),np.zeros(2),tol=1e-14).x
    return e
res=[]
def chk(name,got,want,tol=1e-8):
    ok=abs(got-want)<=tol*max(1,abs(want)); res.append(ok); print(f"{'PASS' if ok else 'FAIL'} {name}: got {got:.12g} want {want:.12g}")
def est(**kw):
    t=TMLE(outcome_learner=OracleQ(),treatment_learner=OracleG(),random_state=5,estimands=("ate","ey"),**kw)
    return t.fit(df,outcome="Y",treatment="A",covariates=list(COV)).single()
# pooled
r=est(cross_fit=True,n_folds=5)
sp=r.split_plan; print(type(sp), [a for a in dir(sp) if not a.startswith('_')][:30])
fr=r.to_frame().set_index("estimand"); print(fr[["psi","std_err","support"]])
e=hand(np.arange(n)); q1=expit(logit(Q1)+e[0]/g); q0=expit(logit(Q0)+e[1]/(1-g))
chk("pooled CV-TMLE ate == in-sample hand (oracle)", fr.loc["ate","psi"], q1.mean()-q0.mean())
# folds
folds=None
for attr in ("folds","fold_ids","assignments","fold_of"):
    if hasattr(sp,attr): folds=getattr(sp,attr); print("attr",attr,type(folds)); break
print(sp)
fa=np.asarray(sp.assignments[0]); print("assign shape",fa.shape, np.unique(fa,return_counts=True))
ok=fa.shape==(n,) and set(np.unique(fa))==set(range(5)); res.append(ok); print("PASS" if ok else "FAIL","folds disjoint and cover")
# fold targeting: one fluctuation per fold, plug-in averaged over all rows?
r2=est(cross_fit=True,n_folds=5,targeting_scheme="fold"); f2=r2.to_frame().set_index("estimand")
q1=np.empty(n); q0=np.empty(n)
for v in range(5):
    idx=np.where(fa==v)[0]; e=hand(idx); q1[idx]=expit(logit(Q1[idx])+e[0]/g[idx]); q0[idx]=expit(logit(Q0[idx])+e[1]/(1-g[idx]))
r2fa=np.asarray(r2.split_plan.assignments[0]); print("same plan", (r2fa==fa).all())
chk("fold-targeted ate == mean of per-fold-targeted plug-in", f2.loc["ate","psi"], q1.mean()-q0.mean())
alt=np.mean([ (q1[fa==v]-q0[fa==v]).mean() for v in range(5)])
print("  (fold-average alternative)", alt)
# fold evaluation
r3=est(cross_fit=True,n_folds=5,cv_evaluation=True); f3=r3.to_frame().set_index("estimand")
print(f3[["psi","std_err"]])
print("  cv_eval ate", f3.loc["ate","psi"])
# repeats
r4=est(cross_fit=True,n_folds=5,repeats=3,simultaneous=False); f4=r4.to_frame().set_index("estimand"); print(f4[["psi","std_err","support"]])
chk("repeats with oracle == single (oracle invariant to folds)", f4.loc["ate","psi"], fr.loc["ate","psi"])
print("ALL PASS" if all(res) else f"{res.count(False)} FAIL")

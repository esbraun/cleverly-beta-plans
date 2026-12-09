"""More exact checks: one_step vs iterative on ATT/ATC/RR and weighted fits; fold-evaluated and
fold-targeted ATT with oracle nuisances against hand formulas; in-sample scaled_var label."""
import warnings, numpy as np
warnings.filterwarnings("ignore")
from scipy.optimize import root
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE, ATT, ATC, RiskRatio, TMLEMethod, Targeting, CrossFitting
from _law import *
res=[]
def chk(name,got,want,tol):
    ok=abs(got-want)<=tol*max(1,abs(want)); res.append(ok); print(f"{'PASS' if ok else 'FAIL'} {name}: got {got:.12g} want {want:.12g}")
LR=lambda: LogisticRegression(max_iter=1000)
df=draw(2000,71); wts=np.random.default_rng(1).uniform(0.3,2.5,len(df)); dfw=df.copy(); dfw["wt"]=wts
for d,dk,tag in [(df,{},"unweighted"),(dfw,{"weights":"wt"},"weighted")]:
    st=CausalStudy(d,design=PointTreatment(outcome="Y",treatment="A",adjustment=COV,**dk))
    for est in [ATT(reference=0),ATC(reference=0),RiskRatio(reference=0)]:
        a=st.identify(est).estimate(outcome_learner=LR(),treatment_learner=LR(),random_state=3).to_frame().psi.iloc[0]
        b=st.identify(est).estimate(outcome_learner=LR(),treatment_learner=LR(),random_state=3,method=TMLEMethod(targeting=Targeting(algorithm="one_step"))).to_frame().psi.iloc[0]
        chk(f"one_step vs iterative {tag} {type(est).__name__}",b,a,1e-6)
# fold-evaluated ATT with oracle: average over folds of fold plug-ins (1/V), pooled fluctuation
W=df[list(COV)].to_numpy(); A=df.A.to_numpy(); Y=df.Y.to_numpy(); g=g_true(W); Q1,Q0=Q_bin(1,W),Q_bin(0,W)
st=CausalStudy(df,design=PointTreatment(outcome="Y",treatment="A",adjustment=COV))
r=st.identify(ATT(reference=0)).estimate(outcome_learner=OracleQ(),treatment_learner=OracleG(),random_state=3,method=TMLEMethod(cross_fitting=CrossFitting(n_folds=5,fold_evaluation=True)))
f=r.fluctuations["att"]; t1,t0=f.targeted.arms[1.0],f.targeted.arms[0.0]
fa=np.asarray(r.split_plan.assignments[0])
fold_avg=np.mean([((t1-t0)[(fa==v)&(A==1)]).mean() for v in range(5)])
pooled=((t1-t0)[A==1]).mean()
print("   fold-eval ATT reported",r.to_frame().psi.iloc[0],"fold-average of fold plug-ins",fold_avg,"pooled plug-in",pooled)
chk("fold-evaluated ATT = 1/V average of fold plug-ins", r.to_frame().psi.iloc[0], fold_avg, 1e-9)
# in-sample scaled_var label
r=st.identify(ATE(reference=0)).estimate(outcome_learner=LR(),treatment_learner=LR(),random_state=3,cross_fit=False,method=TMLEMethod(targeting=Targeting(stopping="scaled_var")))
print("   in-sample scaled_var label:",r.to_frame().support.iloc[0], r["ate"].support.reason[:80])
print("ALL PASS" if all(res) else f"{res.count(False)} FAIL")

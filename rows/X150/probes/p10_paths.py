"""C2 path agreement and option identities."""
import warnings, numpy as np, pandas as pd, tempfile, os
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression, LinearRegression
import cleverly
from cleverly import CausalStudy, PointTreatment, ATE, CounterfactualMean, TMLEMethod, Targeting, Runtime, CrossFitting
from cleverly.estimators import TMLE
from _law import *
LR=lambda: LogisticRegression(max_iter=2000)
df=draw(2000,11)
st=CausalStudy(df,design=PointTreatment(outcome="Y",treatment="A",adjustment=COV))
eff=st.identify(ATE(reference=0))
res=[]
def chk(name,a,b,tol=0.0):
    d=np.max(np.abs(np.asarray(a,float)-np.asarray(b,float)))
    ok=d<=tol; res.append(ok); print(f"{'PASS' if ok else 'FAIL'} {name}: maxdiff {d:.3g} (tol {tol})")
def fr(r): f=r.to_frame(); return f[["psi","std_err","ci_lower","ci_upper"]].to_numpy()
r0=eff.estimate(outcome_learner=LR(),treatment_learner=LR(),random_state=3)
r0b=eff.estimate(outcome_learner=LR(),treatment_learner=LR(),random_state=3)
chk("random_state repeat bit-for-bit",fr(r0),fr(r0b))
rj=eff.estimate(outcome_learner=LR(),treatment_learner=LR(),random_state=3,n_jobs=4)
chk("n_jobs=4 vs 1",fr(r0),fr(rj))
rk=eff.estimate(outcome_learner=LR(),treatment_learner=LR(),random_state=3,keep_learners=True)
chk("keep_learners True vs False",fr(r0),fr(rk))
for mm in [50_000_000, 5_000_000, 1_000_000]:
    try:
        rm=eff.estimate(outcome_learner=LR(),treatment_learner=LR(),random_state=3,max_memory_bytes=mm)
        chk(f"max_memory_bytes={mm} vs none",fr(r0),fr(rm))
    except Exception as e: print(f"     max_memory_bytes={mm}: {type(e).__name__}: {str(e)[:200]}")
# direct class vs study
rd=TMLE(outcome_learner=LR(),treatment_learner=LR(),random_state=3,estimands=("ate",)).fit(df,outcome="Y",treatment="A",covariates=list(COV)).single()
chk("direct TMLE vs study",fr(r0),fr(rd))
# summary/to_frame/attributes agree
e=r0["ate"]; f=r0.to_frame().iloc[0]
chk("attr vs to_frame", [e.psi,e.std_error,e.ci[0],e.ci[1]],[f.psi,f.std_err,f.ci_lower,f.ci_upper])
# save/load
with tempfile.TemporaryDirectory() as t:
    p=os.path.join(t,"r.clv"); r0.save(p); rl=cleverly.load(p); chk("save/load round trip",fr(r0),fr(rl))
    print("   saved bytes",os.path.getsize(p))
# one_step vs iterative
for est in [ATE(reference=0),CounterfactualMean()]:
    a=st.identify(est).estimate(outcome_learner=LR(),treatment_learner=LR(),random_state=3)
    b=st.identify(est).estimate(outcome_learner=LR(),treatment_learner=LR(),random_state=3,method=TMLEMethod(targeting=Targeting(algorithm="one_step")))
    chk(f"one_step vs iterative {type(est).__name__}",fr(a)[:,0],fr(b)[:,0],1e-6)
    c=st.identify(est).estimate(outcome_learner=LR(),treatment_learner=LR(),random_state=3,method=TMLEMethod(targeting=Targeting(target_weights=True)))
    chk(f"target_weights vs clever covariate {type(est).__name__}",fr(a)[:,0],fr(c)[:,0],1e-6)
# continuous: linear vs logistic fluctuation
cd=draw(2000,12,"continuous"); cst=CausalStudy(cd,design=PointTreatment(outcome="Y",treatment="A",adjustment=COV))
qb=(cd.Y.min()-1,cd.Y.max()+1)
a=cst.identify(ATE(reference=0)).estimate(outcome_learner=LinearRegression(),treatment_learner=LR(),random_state=3,q_bounds=qb)
b=cst.identify(ATE(reference=0)).estimate(outcome_learner=LinearRegression(),treatment_learner=LR(),random_state=3,q_bounds=qb,method=TMLEMethod(targeting=Targeting(fluctuation="linear",q_bounds=qb)))
print("   logistic vs linear fluctuation ate:",fr(a)[0,0],fr(b)[0,0])
# row permutation with explicit folds
perm=np.random.default_rng(0).permutation(len(df)); dp=df.iloc[perm]
fa=np.asarray(r0.split_plan.assignments[0])
from cleverly.learners.crossfit import SplitPlan
import inspect; print("   from_folds sig",inspect.signature(SplitPlan.from_folds))
print("ALL PASS" if all(res) else f"{res.count(False)} FAIL")

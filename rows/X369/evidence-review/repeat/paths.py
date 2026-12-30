from pathlib import Path
s=Path("plans/rows/X369/probes/routes.py").read_text()
exec(s.split('attempt("beside')[0])
from cleverly import CausalStudy, LongitudinalTreatment, RegimeContrast
from cleverly.longitudinal import Repeated
from joblib import parallel_config
def values(r):
    return next(iter(r.estimates.values())).jackknife.covariance.leave_one_out
r=fit(two)
show("serial",r)
try:
    calls.clear()
    study=CausalStudy(d,design=LongitudinalTreatment(outcome="Y",treatment=("A1","A2"),baseline=("W",),cluster="id"))
    t=study.estimate(RegimeContrast({p.label:p for p in two},reference="q"),outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(),cross_fit=True,n_folds=4,q_bounds=(-9.,9.),random_state=0,simultaneous=False,cluster_variance="jackknife")
    show("study",t); print("study equal",np.array_equal(values(r),values(t)))
except Exception as e: print("study",type(e),str(e)[:400])
with parallel_config(backend="threading"):
    t=fit(two,n_jobs=2)
    print("threads equal",np.array_equal(values(r),values(t)))
t=fit(two,fk=dict(weights="w",weights_type="sampling"))
print("weighted",values(t).shape)
def pick(frame):
    calls.append(1)
    return to(int(frame.W.mean()>0))
node=FittedPolicy("pick",fit=pick,target="fold_average")
rep=d.assign(Z=rng.normal(size=n))
attempt("repeated",[DynamicRegimen("q",(keep,node))],rep,fk=dict(outcome=Repeated(["Z","Y"])))
c=rng.integers(0,6,n)
e=d.assign(R1=(c==1)*1,R2=np.isin(c,[1,2])*1,D1=(c==3)*1,D2=np.isin(c,[3,4])*1)
for outcome in (["R1","R2"],dict(R=["R1","R2"],D=["D1","D2"])):
    attempt("held baseline",[DynamicRegimen("q",(node,))],e,fk=dict(treatment="A1",outcome=outcome),outcome_learner=LogisticRegression(),competing_learner=LogisticRegression(),q_bounds=None)
try: fit(two,d.iloc[:70])
except Exception as err: print("singleton",len(calls),str(err)[:140])

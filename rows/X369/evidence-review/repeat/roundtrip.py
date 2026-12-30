import numpy as np,pandas as pd,warnings
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.interventions import FittedPolicy,ModifiedPolicy,JointPolicy
from cleverly.longitudinal import LTMLE,DynamicRegimen
from cleverly.estimators.serialize import load
warnings.simplefilter("ignore")
rng=np.random.default_rng(8)
d=pd.DataFrame(dict(A=np.tile([0,1,0,1],60),B=np.tile([0,0,1,1],60),
                    W=rng.normal(size=240),Y=rng.normal(size=240),id=np.arange(240)//20))
calls=[]
def one(a,h):return np.ones(len(a))
def zero(a,h):return np.zeros(len(a))
def left(f):
    k=int(f.Y.mean()>0)
    calls.append(k)
    return JointPolicy("q",{"A":ModifiedPolicy("m",apply=one if k else zero,policy_kind="known")},policy_kind="known")
def right(f):
    return JointPolicy("r",{"B":ModifiedPolicy("b",apply=zero,policy_kind="known")},policy_kind="known")
def rule(name,fn):return DynamicRegimen(name,(FittedPolicy(name,fit=fn,target="fold_average"),))
r=LTMLE([rule("left",left),rule("right",right)],outcome_learner=LinearRegression(),
        treatment_learner=LogisticRegression(),n_folds=3,q_bounds=(-8.,8.),
        random_state=0,simultaneous=False,cluster_variance="jackknife"
        ).fit(d,outcome="Y",baseline=["W"],treatment=[["A","B"]],id="id")
print(len(calls),calls[:3],[(k,round(e.std_error,6)) for k,e in r.estimates.items()],flush=True)
from cleverly.estimators.serialize import dumps,loads
s=loads(dumps(r))
print(np.array_equal(r.covariance(),s.covariance()),getattr(s.estimator,"_held_policies",None))
names=list(s.estimates)[:2]
print(round(s.contrast(lambda x:x[1]-x[0],names,gradient=lambda x:np.array([-1.,1.])).std_error,6))
calls.clear()
from cleverly.longitudinal import regimen as R
old=R.fit_policy
def count(node,frame,k):
    calls.append(k)
    return old(node,frame,k)
R.fit_policy=count
z=s.estimator.refit(s.data,random_state=0)
print(calls,np.array_equal(z.covariance(),s.covariance()))
print(len(calls))


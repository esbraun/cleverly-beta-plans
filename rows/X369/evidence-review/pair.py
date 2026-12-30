import numpy as np, pandas as pd, warnings
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.interventions import FittedPolicy, ModifiedPolicy
from cleverly.longitudinal import LTMLE, DynamicRegimen
warnings.simplefilter("ignore")
def arm(k):
    return ModifiedPolicy(str(k),apply=lambda a,h: np.full(len(a),float(k)),policy_kind="known")
def best(f):
    k=int(f.Y[f.A==1].mean()>f.Y[f.A==0].mean())
    calls.append(k)
    return arm(k)
def policy(fn):
    return FittedPolicy("p",fit=fn,target="fold_average")
def run(*rules,V=5):
    calls.clear()
    r=LTMLE([DynamicRegimen(str(i),(p,)) for i,p in enumerate(rules)],
        outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),
        n_folds=V,q_bounds=(-10.,10.),random_state=0,simultaneous=False,
        cluster_variance="jackknife").fit(d,outcome="Y",baseline=["W"],treatment=["A"],id="id")
    e=next(iter(r.estimates.values()))
    c=e.jackknife.covariance
    print(len(calls),calls[:V],round(e.psi,6),round(e.std_error,6),e.reference_df,
          e.inference,len(c.failures))
    return np.r_[e.psi,e.std_error,e.influence_curve,c.leave_one_out.ravel(),c.matrix.ravel()]
calls=[]
rng=np.random.default_rng(369)
d=pd.DataFrame(dict(W=np.tile([-1,1],40),id=np.repeat(np.arange(20),4),A=np.tile([0,0,1,1],20),Y=rng.normal(size=40).repeat(2)))
for i,p in enumerate([arm(1),policy(lambda f:arm(1)),policy(best)]):
    x=run(p)
    open("scratch/"+str(i)+".bin","wb").write(x.tobytes())
saved=calls[:5]
from itertools import cycle
it=cycle(saved)
run(policy(lambda f:arm(next(it))))

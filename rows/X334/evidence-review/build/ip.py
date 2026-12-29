from ident import *
from cleverly.longitudinal import IPSI
from cleverly.interventions import Incremental
f=data(5,False,False,True)
import inspect
R=IPSI([Incremental(1.0),Incremental(3.0)],outcome_learner=lr,treatment_learner=lr,censoring_learner=lr,pseudo_learner=LinearRegression(),n_folds=1,simultaneous=False,random_state=0).fit(f,outcome="Y",treatment=("A","B"),baseline=("W",),time_varying=((),("L",)),censoring=("C1","C2"))
M=R.repeats[0].mechanism
for k,e in R.estimates.items():
    r=e._record
    if r is None: print(k,e.interval_scale,e._added,e.support.reason[:60]); continue
    for j in(0,1):
        g=M.treatment_observed[j];d=3. if "3" in k else 1.
        o=g*np.array([1,d]);o/=o.sum(1,keepdims=True);act=r.population.nodes[j].active
        print(k,j,abs(o-r.chances[j])[act].max(),r.orders[j][2])
    n=len(f);W=f.W.to_numpy()
    H=np.ones(n);t=np.zeros(n)
    for j,nd in enumerate(r.population.nodes):
        H=H*np.where(nd.active,r.chances[j][np.arange(n),nd.taken]/nd.bounded[np.arange(n),nd.taken],1);t+=np.where(nd.active,H*r.residuals[j],0)
    # remainder depends on observed (W,A,L,B,C) history only through known functions: check it does not depend on Y
    rem=e.influence_curve-t; key=f[["W","A","L","B","C1","C2"]].fillna(-1).apply(tuple,axis=1)
    print("  Y-dependence left",pd.Series(rem).groupby(key.to_numpy()).agg(np.ptp).max())

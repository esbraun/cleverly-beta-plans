import warnings,numpy as np,pandas as pd
from sklearn.linear_model import LinearRegression,LogisticRegression
from cleverly import ReplicateDesign
from cleverly.learners.crossfit import Folds
from cleverly.longitudinal import LTMLE,LongitudinalData
warnings.simplefilter("ignore")
import cleverly.longitudinal.estimator as E
old, ref = E._separated, LTMLE.refit
def mark(self,*a,**kw):
    E._separated = lambda f: old(f) or any(
        s.fluctuation.failure=="bound_excludes_data" for s in f.steps)
    try: return ref(self,*a,**kw)
    finally: E._separated = old
i=np.arange(144)
f,g=[Folds(np.random.default_rng(k).permutation(np.arange(12)%2).repeat(12),2)
     for k in (1,2)]
for seed in range(393,397):
    r=np.random.default_rng(seed)
    d=pd.DataFrame(dict(a=i%2,w=r.normal(size=len(i)),wt=1.,
        y=r.binomial(1,np.where(i%2,.16,.32))))
    names=tuple("r"+str(k) for k in range(12))
    for k,n in enumerate(names): d[n]=(i//12!=k)*12/11
    data=LongitudinalData.from_frame(d,baseline=["w"],treatment=["a"],
        outcome="y",weights="wt",replicates=ReplicateDesign(names,"JK1",mse=True))
    m=LTMLE({"one":[1]},n_folds=1,random_state=0,
        outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),
        node_bounds={1:(.14,1.)},replicate_variance="refit")
    for fn,folds in [(mark,(Folds.single(len(i)),)),(ref,(f,g)),(mark,(f,g)),(mark,(g,f))]:
        LTMLE.refit=fn
        x=m.refit(data,frozen_folds=folds)
        e=next(iter(x.estimates.values()))
        print(seed,len(x.repeats),round(e.psi,6),e.replicate.failed_replicates or round(e.std_error,6))

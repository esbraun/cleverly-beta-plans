import warnings, numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ReplicateDesign
from cleverly.longitudinal import LTMLE, LongitudinalData
import cleverly.longitudinal.estimator as E
warnings.simplefilter("ignore")
old, ref = E._separated, LTMLE.refit
def mark(self,*a,**kw):
    E._separated = lambda f: old(f) or any(
        s.fluctuation.failure=="bound_excludes_data" for s in f.steps)
    try: return ref(self,*a,**kw)
    finally: E._separated = old
for seed in range(393,401):
    r=np.random.default_rng(seed)
    i=np.arange(144)
    d=pd.DataFrame(dict(w=r.normal(size=144),a=i%3,wt=1.))
    d["y"]=r.binomial(1,np.choose(d.a,[.32,.05,.44]))
    names=tuple("r"+str(k) for k in range(12))
    for k,n in enumerate(names): d[n]=(i//12!=k)*12/11
    data=LongitudinalData.from_frame(d,baseline=["w"],treatment=["a"],
        outcome="y",weights="wt",replicates=ReplicateDesign(names,"JK1",mse=True))
    for method in (ref,mark):
        LTMLE.refit=method
        x=LTMLE({"z":[0],"u":[1],"v":[2]},n_folds=1,random_state=0,
            outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),
            node_bounds={1:(.03,1.)},replicate_variance="refit",band_reference="t").fit(data)
        e=x.estimates["ey_regimen[z]"]
        print(seed,[a.inference for a in x.estimates.values()],len([a for a in x.estimates.values() if a.supplies_inference]),
              round(e.std_error,6),x.simultaneous and round(x.simultaneous.critical_value,5))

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
for seed in range(393,441):
    r=np.random.default_rng(seed)
    i=np.arange(144)
    d=pd.DataFrame(dict(w=r.normal(size=144),a=i%2,wt=1.))
    d["y"]=r.binomial(1,np.where(d.a,.07,.32))
    if d.y[1::2].iloc[:36].sum()>=2 or d.y[1::2].sum()<4: continue
    names=tuple("r"+str(k) for k in range(12))
    for k,n in enumerate(names): d[n]=(i//12!=k)*12/11
    d["extra"]=2.*(i<72)
    def fit(fn,pad):
        LTMLE.refit=fn
        rw=ReplicateDesign(names+("extra",)*pad,"other",scale=11/12,
            rscales=(1.,)*12+(0.,)*pad,degf=11,mse=True)
        data=LongitudinalData.from_frame(d,baseline=["w"],treatment=["a"],
            outcome="y",weights="wt",replicates=rw)
        x=LTMLE({"one":[1]},n_folds=1,random_state=0,
            outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),
            node_bounds={1:(.03,1.)},replicate_variance="refit").fit(data)
        e=next(iter(x.estimates.values()))
        return round(e.std_error,7) if e.supplies_inference else e.replicate.failed_replicates
    print(seed,fit(ref,1),fit(mark,1),fit(mark,0))

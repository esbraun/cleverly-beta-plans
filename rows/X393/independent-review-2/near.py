import numpy as np, pandas as pd, warnings
from cleverly.longitudinal import LongitudinalData,LTMLE
from sklearn.linear_model import LogisticRegression
warnings.simplefilter("ignore")
ref=LTMLE.refit
def see(self,*a,**kw):
    x=ref(self,*a,**kw)
    h=next(iter(x.fits.values())).hazard
    flags.append((h.failure,h.bound_excludes_data))
    return x
LTMLE.refit=see
for s in range(393,413):
    r=np.random.default_rng(s)
    i=np.arange(240)
    a=i%2
    w=r.normal(size=len(i))
    y=r.binomial(1,np.where(a,.08,.32))
    d=LongitudinalData.from_frame(pd.DataFrame(dict(w=w,g=i//30,a=a,y=y,z=np.maximum(y,r.binomial(1,.2,len(i))))),
        baseline=["w"],treatment="a",outcome=["y","z"],id="g")
    for b in ({1:(.06,1.)},None):
        flags=[]
        x=LTMLE({"one":[1]},horizons=[1],n_folds=1,random_state=0,
            treatment_learner=LogisticRegression(),outcome_learner=LogisticRegression(),
            survival_model="hazard",cluster_variance="jackknife",node_bounds=b).fit(d)
        e=next(iter(x.estimates.values()))
        print(s,sum(y[a==1]),x.converged,len(flags),sum(bool(v) for _,v in flags),
              sum(bool(f) for f,_ in flags),round(e.psi,5),round(e.std_error,5),
              round(e.ci[1],5))

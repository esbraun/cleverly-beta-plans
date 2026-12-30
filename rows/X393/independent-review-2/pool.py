import warnings,numpy as np,pandas as pd
from sklearn.linear_model import LinearRegression,LogisticRegression
from cleverly.longitudinal import LTMLE
import cleverly.longitudinal.estimator as E
warnings.simplefilter("ignore")
old=E._project_fits
def spy(fits):
    out,m=old(fits)
    f,g=out.values()
    def bad(z):
        return any(s.fluctuation and s.fluctuation.failure=="bound_excludes_data"
                   for s in z.steps)
    cases.append((bad(f),bad(g),bool(m)))
    if m and bad(g) and not bad(f):
        hits.append([round(v.psi_scaled,5) for v in fits.values()]+[round(f.psi_scaled,5)])
    return out,m
E._project_fits=spy
for seed in range(393,425):
    r=np.random.default_rng(seed)
    i=np.arange(96)
    w=r.normal(size=len(i))
    y=r.binomial(1,.30,len(i))
    z=np.maximum(y,r.binomial(1,.06,len(i)))
    d=pd.DataFrame(dict(g=i//12,w=w,a=i%2,y=y,z=z))
    hits=[]
    cases=[]
    x=LTMLE({"one":[1]},n_folds=1,random_state=0,isotonic=True,horizons=[1,2],
        treatment_learner=LogisticRegression(),outcome_learner=LinearRegression(),
        node_bounds={1:(0.,.36)},cluster_variance="jackknife").fit(
        d,baseline=["w"],treatment="a",outcome=["y","z"],id="g")
    if hits:
        print(seed,hits[0],cases[0],sum(a for a,b,m in cases[1:]),
              sum(a or (m and b) for a,b,m in cases[1:]),len(cases),
              next(iter(x.estimates.values())).supplies_inference)

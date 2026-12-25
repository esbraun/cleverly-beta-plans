"""Do real learners give the same fit (in outcome units) when only the declared range widens?"""
import sys; from repro import *
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LassoCV, LinearRegression
L={"ols":LinearRegression(),"hgb":HistGradientBoostingRegressor(random_state=0),"forest":RandomForestRegressor(40,random_state=0,n_jobs=1),"lassocv":LassoCV(cv=3)}
if sys.argv[1]=="default": L={"default":None}
else: L={k:v for k,v in L.items() if k in sys.argv[1].split(",")}
d=draw(3000,"cost",4)
for nm,l in L.items():
    for B_ in (3e5,1e6,1e8,1e10):
        k={} if l is None else dict(outcome_learner=l)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r=TMLE(treatment_learner=G(False),n_folds=2,random_state=1,q_bounds=(0,B_),alpha=1-1e-11,fluctuation="linear",**k).fit(d,outcome="Y",treatment="A",covariates=["W"]).single()
        print(nm,f"{B_:g}",[round(r[k].psi if hasattr(r[k],"psi") else r[k].estimate,3) for k in("ey1","ey0")],flush=True)

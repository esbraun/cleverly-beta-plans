"""Coverage of the plain limits under learners that the column count does or does not read."""
import sys, warnings, time; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import *
from sklearn.pipeline import make_pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import *
from sklearn.model_selection import GridSearchCV
from sklearn.ensemble import *
from cleverly.estimators import TMLE
from cleverly.sensitivity import omitted_variable as ov
from cleverly.validation._interpretation import fit_configuration
from tests.studies import ovb_limit_plain as s
def lr(C=np.inf): return LogisticRegression(C=C,max_iter=3000)
def P(): return PolynomialFeatures(2,include_bias=False)
def ct(m): return make_pipeline(ColumnTransformer([("s",StandardScaler(),slice(0,1))],remainder="passthrough"),P(),m)
def learners(kind,fam):
    o=(lambda:LinearRegression()) if fam=="gaussian" else lr
    if kind=="main": return o(),lr()
    if kind=="poly_ct": return ct(o()),ct(lr())
    if kind=="poly_ct_g": return o(),ct(lr())
    if kind=="poly_ct_g_l2": return o(),ct(lr(1.0))
    if kind=="poly_grid_g": return o(),GridSearchCV(make_pipeline(P(),LogisticRegression(max_iter=3000)),{"logisticregression__C":[.01,.1,1]},scoring="neg_log_loss",cv=3)
    if kind=="forest":
        F=RandomForestRegressor if fam=="gaussian" else RandomForestClassifier
        return F(100,min_samples_leaf=20,random_state=0),RandomForestClassifier(100,min_samples_leaf=20,random_state=0)
    if kind=="forest_g": return o(),RandomForestClassifier(100,min_samples_leaf=20,random_state=0)
    if kind=="boost":
        H=HistGradientBoostingRegressor if fam=="gaussian" else HistGradientBoostingClassifier
        k=dict(max_iter=100,learning_rate=.05,max_leaf_nodes=7,random_state=0); return H(**k),HistGradientBoostingClassifier(**k)
if __name__=="__main__":
    cell,kind,n,reps,seed=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]); limit=float(sys.argv[6]) if len(sys.argv)>6 else 400
    spec=s.CELLS[cell]; T=s.truth(cell); rows=[]; t=time.time()
    for r in range(reps):
        fr=s.draw(cell,n,10**6*seed+r); q,g=learners(kind,spec.family); o={"q_bounds":s.Q_BOUNDS} if spec.family=="gaussian" else {}
        f=TMLE(outcome_learner=q,treatment_learner=g,estimands=("ate","atc","ey1"),simultaneous=False,random_state=r,cross_fit=True,n_folds=spec.folds,**o).fit(fr,outcome="Y",treatment="A").single()
        for e in ("ate","atc","ey1"):
            psi,sc=T[e]; own=f[e].psi; c=f[e].ci
            for st in ("default","measured"):
                try: b=s.package_limit(f,e,st,.95); lo,up=b.ci_lower,b.ci_upper
                except Exception as x: rows.append(dict(e=e,st=st,ref=1)); continue
                S=s.strength_of(st)
                rows.append(dict(e=e,st=st,ref=0,lic=b.limit_reading.licensed,sup=f[e].support.label=="supported",lo=lo<=psi-S*sc,up=up>=psi+S*sc,own=c[0]<=psi<=c[1],bl=b.lower-(psi-S*sc),bu=b.upper-(psi+S*sc),se=(b.lower-lo)/1.645,d=fit_configuration(f,e).fitted_columns))
        if time.time()-t>limit: break
    d=pd.DataFrame(rows); d.to_csv(f"data/nc_{cell}_{kind}_{n}_{seed}.csv",index=False); g=d[d.ref==0]
    print(cell,kind,n,"draws",r+1,f"{time.time()-t:.0f}s refused",round(d.ref.mean(),4),"columns read",g.d.iloc[0] if len(g) else None)
    a=g.groupby(["st","e"]).agg(lic=("lic","mean"),sup=("sup","mean"),lower=("lo","mean"),upper=("up","mean"),estimate=("own","mean"),biasl=("bl","mean"),biasu=("bu","mean"),se=("se","mean")); a["bl/se"]=a.biasl/a.se; a["bu/se"]=a.biasu/a.se
    print(a.drop(columns=["biasl","biasu"]).round(3).to_string(),flush=True)

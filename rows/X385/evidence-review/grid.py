import warnings, numpy as np, pandas as pd, proto
from cleverly.longitudinal import LTMLE, DynamicRegimen
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
warnings.filterwarnings("ignore")
T,n=6,900
z=[]
for s in range(130):
    g=np.random.default_rng(s+8110)
    w=g.random(n)
    a=g.integers(2,size=n)
    t=g.geometric(.04,n)
    names=['Y'+str(j) for j in range(1,T+1)]
    f=pd.DataFrame(dict(W=w,A=a))
    for j,k in enumerate(names,1): f[k]=np.where(t<j,np.nan,1.*(t==j))
    rule=DynamicRegimen("r",(lambda h: 1.*(h["W"]>.95),),rule_kind="known")
    r=LTMLE({"r":rule},survival_model="hazard",outcome_learner=Log(),treatment_learner=Log(),
        n_folds=1,random_state=0).fit(f,outcome=names,treatment="A",baseline=["W"],time_varying=[[]]*T)
    flat={fit.horizon for fit in r.fits.values() if proto.constant_levels(r.data,fit)}
    e=next(e for k,e in r.estimates.items() if "t=6" in k)
    m=r.rmst("r",T)
    def hit(e,x): return e.plugin_interval[0]<=x<=e.plugin_interval[1]
    z.append([T in flat, T in flat and ((a==1)&(w>.95)&(t<T)).any(),
        e.supplies_inference, hit(e,1-.96**T),bool(flat-{T}),m.supplies_inference,
        hit(m,sum(.96**j for j in range(T)))])
print(np.sum(z,axis=0))

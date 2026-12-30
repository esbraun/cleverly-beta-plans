import warnings, numpy as np, pandas as pd, proto
from cleverly.longitudinal import LTMLE, DynamicRegimen
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
warnings.filterwarnings("ignore")
n=700
g=np.random.default_rng(141)
w=g.random(n)
a=g.integers(2,size=n)
on=(a==1)&(w>.7)
f=pd.DataFrame(dict(W=w,A=a,Y1=np.zeros(n),Y2=np.where(on,0.,g.binomial(1,.25,n))))
rule=DynamicRegimen("r",(lambda h:1.*(h["W"]>.7),),rule_kind="known")
for i in range(2):
    if i: proto.install()
    r=LTMLE({"r":rule},n_folds=1,random_state=0,survival_model="hazard",
        outcome_learner=Log(),treatment_learner=Log()).fit(
        f,outcome=["Y1","Y2"],treatment="A",baseline=["W"],time_varying=[[],[]])
    for k,x in r.fits.items():
        flat=proto.constant_levels(r.data,x)
        whole=not np.ptp(f["Y"+str(x.horizon)])
        print(i,k,proto.E.constant_nodes(x),flat,list(r.estimates.values())[x.horizon-1].supplies_inference,bool(flat and not whole))

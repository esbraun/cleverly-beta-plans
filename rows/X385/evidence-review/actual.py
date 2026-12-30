import warnings, numpy as np, pandas as pd, proto
from cleverly.longitudinal import LTMLE, DynamicRegimen
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
warnings.filterwarnings("ignore")
from ceiling import report
for q,p,o,n in [(.1,.05,.2,400),(.02,.1,.2,1000),(.02,.005,.4,1000)]:
    z=[]
    for s in range(51800,52600):
        g=np.random.default_rng(s)
        w=g.random(n)
        a=g.binomial(1,.4,n)
        on=(a==1)&(w>1-q)
        y=g.binomial(1,np.where(on,p,o))
        if not on.any() or np.ptp(y[on]): continue
        rule=DynamicRegimen("rule",(lambda h:1.*(h["W"]>1-q),),rule_kind="known")
        r=LTMLE({"never":0,"rule":rule},reference="never",outcome_learner=Lin(),
            treatment_learner=Log(),n_folds=1,random_state=0).fit(
            pd.DataFrame(dict(W=w,A=a,Y=y)),outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]])
        for k,(sh,flat) in report(r).items():
            if "rule" not in k: continue
            e=r.estimates[k]
            t=q*(p-o)+(0 if "vs" in k else o)
            lo,hi=e.ci
            z.append(["vs" in k,abs(e.psi-t)<=1.96*e.plugin_std_error,lo<=t<=hi,sh<=.05])
    d=np.array(z)
    for v in (False,True):
        x=d[d[:,0]==v]
        print(q,p,v,len(x),x[:,1:].sum(0),x[x[:,3],2].sum())

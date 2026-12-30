import warnings, numpy as np, pandas as pd, proto
from cleverly.longitudinal import LTMLE, DynamicRegimen
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
warnings.filterwarnings("ignore")
J,n=8,320
id=np.arange(n)%J
rule=DynamicRegimen("r",(lambda h: (h["W"]>.8)*1.,),rule_kind="known")
z=[]
for s in range(8800,8940):
    g=np.random.default_rng(s)
    a=g.integers(2,size=n)
    w=g.random(n)
    hot=(w>.8)&(a==1)
    y=np.where(hot,10*g.binomial(1,.05,n),g.normal(1,1,n))
    f=pd.DataFrame(dict(A=a,W=w,Y=y,id=id))
    u=np.unique(id[hot&(y>0)]).size
    def fit(v):
        return LTMLE({"r":rule},n_folds=1,random_state=0,q_bounds=(-6,15),
            cluster_variance=v,outcome_learner=Lin(),treatment_learner=Log()).fit(
            f,outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]],id="id").estimate
    row=[min(u,2)]
    for v in ("jackknife","influence_curve"):
        e=fit(v)
        lo,hi=e.plugin_interval
        row.extend((e.supplies_inference,lo<=.9<=hi))
    z.append(row)
z=np.array(z)
for i in range(3):
    t=z[z[:,0]==i]
    print(i,len(t),t[:,1:].sum(0))

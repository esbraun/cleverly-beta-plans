import warnings, numpy as np, pandas as pd, proto
from cleverly.longitudinal import LTMLE, DynamicRegimen
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
warnings.filterwarnings("ignore")
from cleverly.interventions import Shift
n=400
for order in (0,1):
    z=[]
    for s in range(300):
        g=np.random.default_rng(32100+s)
        a,b=g.integers(2,size=(2,n))
        y=np.where(b,1000*g.binomial(1,.01,n),g.gamma(2,2.5,n))
        if np.ptp(y[b==1]): continue
        f=pd.DataFrame(dict(W=g.normal(size=n),A=a,B=b,Y=y))
        plan=(1,Shift(0.,cap=None))[::1-2*order]
        r=LTMLE({"r":DynamicRegimen("r",plan)},outcome_learner=Lin(),
            treatment_learner=Log(),n_folds=1,q_bounds=(-1,3000),random_state=0).fit(
            f,outcome="Y",treatment=list("AB")[::1-2*order],baseline=["W"],time_varying=[[],[]])
        flat=proto.constant_levels(r.data,next(iter(r.fits.values())))
        e=r.estimate
        z.append([e.supplies_inference,any(t==1+order for t,v in flat),
                  bool(flat),e.plugin_interval[0]<=7.5<=e.plugin_interval[1]])
    print(order,len(z),np.sum(z,axis=0))

import warnings, numpy as np, pandas as pd, proto
from cleverly.longitudinal import LTMLE, DynamicRegimen
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
warnings.filterwarnings("ignore")
from cleverly.learners import GLM
from cleverly.longitudinal import SequentialGComputation
from cleverly.interventions import Stochastic
a,w=np.repeat([[0,0],[0,1],[1,0],[1,1]],[150,50,50,150],axis=0).T
p=Stochastic(lambda h:np.tile([.75,.25],(len(h["W"]),1)),"s",density_kind="known")
z=[]
for s in range(3200,3800):
    g=np.random.default_rng(s)
    y=np.where(a*w,1000*g.binomial(1,.01,400),g.uniform(9,11,400))
    if np.ptp(y[a*w==1]): continue
    def fit(y):
        return SequentialGComputation({"s":DynamicRegimen("s",(p,))},outcome_learner=GLM(family="gaussian"),q_bounds=(-100,2000),random_state=0).fit(
            pd.DataFrame(dict(A=a,W=w,Y=y)),outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]])
    r=fit(y)
    f=next(iter(r.fits.values()))
    if not z:
        print([round(fit(y+.1*(a==1)*(w==j)).estimate.psi-r.estimate.psi,7) for j in (0,1)])
    e=r.estimate
    z.append([e.supplies_inference,bool(proto.constant_levels(r.data,f)),np.ptp(y[(a==1)&(1-4*(a-(.25+.5*w))/3!=0)])==0,
              e.plugin_interval[0]<=10<=e.plugin_interval[1],e.psi,e.plugin_std_error])
print(len(z),np.mean(z,axis=0).round(4))

# known stochastic regimen close to the observed mechanism; the treated level holds few rows and little weight
import warnings,numpy as np,pandas as pd,sys
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
from cleverly.longitudinal import LTMLE,DynamicRegimen
from cleverly.interventions import Stochastic
from cleverly.inference.influence import supplies_inference
n=600;pa=.005;q=.01;p1,p0=.4,.2
def rule(h): return np.tile([1-q,q],(n,1))
res=[]
for s in range(int(sys.argv[1])):
    rng=np.random.default_rng(s);W=rng.normal(size=n);A=rng.binomial(1,pa,n);Y=rng.binomial(1,np.where(A==1,p1,p0));m=A.sum()
    if m==0 or m>5 or np.unique(Y[A==1]).size>1: continue
    d=pd.DataFrame(dict(W=W,A=A,Y=Y,g0=1-pa,g1=pa))
    r=LTMLE({"r":DynamicRegimen("r",(Stochastic(rule,"r",density_kind="known"),))},outcome_learner=Lin(),treatment_learner=Log(),random_state=1,n_folds=1).fit(d[["W","A","Y"]],outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]])
    e=r.estimates["ey_regimen[r]"];sh=supplies_inference(e.inference);lo,hi=e.ci if sh else (np.nan,)*2;res.append((sh,lo<=q*p1+(1-q)*p0<=hi,m))
print("constant treated level of 1 to 5 rows:",len(res),"shown today",sum(x[0] for x in res),"covered today",sum(x[1] for x in res),"units",{int(k):sum(x[2]==k for x in res) for k in range(1,6)})

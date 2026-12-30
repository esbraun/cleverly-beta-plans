import warnings, numpy as np, pandas as pd, proto
from cleverly.longitudinal import LTMLE, DynamicRegimen
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
warnings.filterwarnings("ignore")
from tests.unit.test_replicate_weights_longitudinal import _brr_frame
from cleverly.longitudinal import LongitudinalData
f,design=_brr_frame(per=50,seed=124)
f["W"]=1.*(f.st==0)
f["Y"]=np.where(f.st==0,f.psu,f.w)
rule=DynamicRegimen("r",(lambda h:h["W"],),rule_kind="known")
d=LongitudinalData.from_frame(f,baseline=["W"],time_varying=[[]],outcome="Y",treatment=["a1"],weights="wt",replicates=design)
print(np.ptp(f.Y[(f.a1==1)&(f.W==1)]),sum(np.ptp(f.Y[(f.a1==1)&(f.W==1)&(f[k]>0)])==0 for k in design.columns))
for v in ["linearized","refit"]:
    r=LTMLE({"r":rule},replicate_variance=v,n_folds=1,outcome_learner=Lin(),treatment_learner=Log(),random_state=1,q_bounds=(-10,10)).fit(d)
    print(v,r.estimate.supplies_inference,r.estimate.psi,r.estimate.plugin_std_error)

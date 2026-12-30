import warnings, numpy as np, pandas as pd, proto
from cleverly.longitudinal import LTMLE, DynamicRegimen
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
warnings.filterwarnings("ignore")
n=900
g=np.random.default_rng(786)
w=g.random(n)
a=g.integers(3,size=n)
y=np.where(a==1,0.,g.normal(size=n))
def rule(j):
    return DynamicRegimen("r"+str(j),(lambda h:np.where(h["W"]>.8,1,j),),rule_kind="known")
def fit():
    r=LTMLE({"r0":rule(0),"r2":rule(2)},reference="r0",n_folds=1,random_state=0,
        outcome_learner=Lin(),treatment_learner=Log(),q_bounds=(-8,8)).fit(
        pd.DataFrame(dict(A=a,Y=y,W=w)),outcome="Y",treatment=["A"],baseline=["W"],time_varying=[[]])
    h,b=[x.steps[0].clever for x in r.fits.values()]
    print(np.abs((h-b)[a==1]).max(),[(k,e.supplies_inference,round(e.plugin_std_error,4)) for k,e in r.estimates.items()])
fit()
proto.install()
fit()

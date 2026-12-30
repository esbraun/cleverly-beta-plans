import warnings,numpy as np,pandas as pd
from cleverly.longitudinal import LTMLE,DynamicRegimen
import cleverly.longitudinal.estimator as E
import cleverly.longitudinal.sequential as S
from cleverly.estimators.serialize import dumps,loads
from sklearn.linear_model import LinearRegression
warnings.filterwarnings("ignore")
g=np.random.default_rng(382)
n=500
w=g.binomial(1,.2,n)
a=g.binomial(1,.5,n)
f=pd.DataFrame(dict(W=w,A=a,Y=np.where(w,0,g.binomial(1,.3,n))))
rule=DynamicRegimen("mix",(lambda h:h["W"],),rule_kind="known")
fast=E.run_index_bootstrap
used=[]
def run(*args,**kw):
 used.append(True)
 return fast(*args,**kw)
E.run_index_bootstrap=run
def fit():
 return LTMLE({"mix":rule},outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),random_state=0,n_folds=1,n_bootstrap=30,n_jobs=1).fit(f,outcome="Y",treatment=["A"],baseline=["W"],treatment_probabilities=np.full((n,1),.5))
import cleverly.longitudinal.frequency as F
from cleverly.exceptions import DataError
try:fit()
except DataError as err:print(err)
orig=F.distinct_rows
def safe(data):
 try:return orig(data)
 except DataError as err:
  if "need at least 10" not in str(err):raise
  return data,np.arange(data.n)
F.distinct_rows=safe
base=fit()
def cells(fit):
 t=fit.steps[0]
 return (S.BoundaryCell(1,(t.clever!=0)&(a==1),0.),)
S.boundary_cells=cells
r=fit()
loaded=loads(dumps(r))
for x in [base,r,loaded]:
 e=x.estimate
 print(e.psi,e.plugin_std_error,e.bootstrap.boundary_node,x.bootstrap.n_failed)
print(len(used),np.array_equal(base.bootstrap.draws[r.estimate.name],r.bootstrap.draws[r.estimate.name]))

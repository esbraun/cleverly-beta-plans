import numpy as np,pandas as pd
from tests.unit.test_boundary_node_variance import _fit,_frame
from tests.unit.test_boundary_node_mass import LTMLE,CellMeans,logistic,LinearRegression,DynamicRegimen,drawn,share_of,quiet
data={}
def add(tag,r):
    for k,a in r.estimates.items():
        data[tag+k]=[float(x).hex() for x in [a.psi,a.variance,*(a.ci if a.supplies_inference else [])]]
rng=np.random.default_rng(36)
n=5000
w=np.arange(n)%2
a=rng.binomial(1,.5,n)
y=rng.binomial(1,.2,n)
b=rng.binomial(1,np.where(w,.01,.5))
df=pd.DataFrame(dict(W=w,A1=a,Y1=y,A2=np.where(y,np.nan,b),Y2=y))
plan=DynamicRegimen('plan',(drawn(lambda h: share_of(.5,h),'half'),drawn(lambda h: share_of(.99,h),'almost')))
for opt in ({},{'ratio_trim':.9},{'g_bounds':(.25,1.)}):
    r=quiet(lambda:LTMLE({'plan':plan},outcome_learner=logistic(),treatment_learner=CellMeans(),pseudo_learner=LinearRegression(),n_folds=1,random_state=0,simultaneous=False,**opt).fit(df,treatment=['A1','A2'],outcome=['Y1','Y2'],baseline=['W']))
    add(str(opt),r)
    for k,e in r.estimates.items():
        if e.node:
            print(opt,k,sum(w*b*(1-y)),e.psi,e.inference,e.ci if e.supplies_inference else '-',e.node.loadings.nodes)

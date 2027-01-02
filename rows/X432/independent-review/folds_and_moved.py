import warnings
import numpy as np
from sklearn.linear_model import LogisticRegression, LinearRegression
from tests.unit.test_policy_weight_range import _excluded_doses
from cleverly.estimators import TMLE
from cleverly.interventions import Shift, Scale
from cleverly.longitudinal import LTMLE, SDR
from cleverly.learners.crossfit import Folds
warnings.simplefilter("ignore")
lr=LogisticRegression(C=np.inf,max_iter=5000,tol=1e-11)
L=np.r_[np.arange(400)%5,np.repeat([0,1,2],[30,5,5])]
TMLE._folds=lambda self,d,seed=None: Folds(L[:d.n],5)
SDR._folds=LTMLE._folds=lambda self,d,seed=None: Folds(L[:d.n],5)
kw=dict(outcome_learner=lr,treatment_learner=lr,random_state=1,simultaneous=False,n_folds=5)
up,down,sc,nat=Shift(.3,cap=None),Shift(-.3,cap=None),Scale(1.1,cap=None),Shift(0.,cap=None)
x,z=_excluded_doses()
t=x.copy(); q=t.A.quantile([.03,.97]).to_numpy(); t.loc[(t.A<q[0])|(t.A>q[1]),"wt"]=0
def cmp(f,a,b,n):
    u,v=f(a),f(b); print(n,max(abs(u.estimates[k].psi-v.estimates[k].psi)/u.estimates[k].std_error for k in u.estimates))
P=lambda d:TMLE(policies=[up,down],**kw).fit(d,outcome="Y",treatment="A",covariates=["W"],treatment_kind="continuous",weights="wt").single()
def pan(C): return lambda d:C({"s":nat,"u":up,"d":down},reference="s",pseudo_learner=LinearRegression(),**kw).fit(d,outcome="Y",treatment=["A","B"],baseline=["W"],time_varying=[[],[]],continuous_treatment=["A","B"],weights="wt")
cmp(P,x,z,"point far folds"); cmp(pan(LTMLE),x,z,"ltmle far folds"); cmp(pan(SDR),x,z,"sdr far folds")
# trimming by weight: move the excluded rows' doses far away; nothing may change (their own folds fixed)
t2=t.copy(); m=t2.wt==0; t2.loc[m,"A"]=np.linspace(-9,14,m.sum()); t2.loc[m,"Y"]=1-t2.Y[m]
cmp(P,t,t2,"point moved"); cmp(pan(LTMLE),t,t2,"ltmle moved"); cmp(pan(SDR),t,t2,"sdr moved")

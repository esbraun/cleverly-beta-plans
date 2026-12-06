import numpy as np, warnings
from scipy.optimize import root
from cleverly import CausalStudy, PointTreatment, ATE, CounterfactualMean, RiskRatio, OddsRatio, ATT, ATC
from _law import *
df=draw(2000,1,"binary")
W=df[list(COV)].to_numpy(); A=df.A.to_numpy(); Y=df.Y.to_numpy()
st=CausalStudy(df,design=PointTreatment(outcome="Y",treatment="A",adjustment=COV))
def fit(est,**kw):
    return st.identify(est).estimate(outcome_learner=OracleQ(),treatment_learner=OracleG(),random_state=3,**kw)
r=fit(ATE(reference=0),cross_fit=False)
print(r.summary())
fr=r.to_frame(); print(fr[["estimand","psi","std_err","ci_lower","ci_upper","support","interval_scale"]])
# hand TMLE: two-column logistic fluctuation H=(A/g, (1-A)/(1-g)), Q at observed A
g=g_true(W)
lo,hi=None,None
print("g range",g.min(),g.max())
Q1,Q0=Q_bin(1,W),Q_bin(0,W); QA=np.where(A==1,Q1,Q0)
H=np.column_stack([A/g,(1-A)/(1-g)])
def score(eps):
    q=expit(logit(QA)+H@eps); return H.T@(Y-q)/len(Y)
eps=root(score,np.zeros(2),tol=1e-14).x
q1=expit(logit(Q1)+eps[0]/g); q0=expit(logit(Q0)+eps[1]/(1-g))
print("hand psi1",q1.mean(),"psi0",q0.mean(),"ate",q1.mean()-q0.mean())
est=r.estimates
for k,v in est.items(): print(k, v.psi)

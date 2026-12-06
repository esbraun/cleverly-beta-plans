"""T1 exact, multi-arm (3 arms) with oracle nuisances, in-sample and pooled cross-fit."""
import warnings, numpy as np
warnings.filterwarnings("ignore")
from scipy.optimize import root
from cleverly import CausalStudy, PointTreatment, ATE, CounterfactualMean, RiskRatio, OddsRatio, ATT, ATC
from _law import *
df=draw(4000,21,"binary",arms=3)
W=df[list(COV)].to_numpy(); A=df.A.to_numpy(); Y=df.Y.to_numpy(); n=len(Y)
G=g_multi(W); print("arm shares",np.bincount(A)/n, "g min",G.min())
Qa=[Q_bin(a,W) for a in range(3)]; QA=np.choose(A,Qa)
H=np.column_stack([(A==a)/G[:,a] for a in range(3)])
e=root(lambda e: H.T@(Y-expit(logit(QA)+H@e))/n,np.zeros(3),tol=1e-14).x
m=[expit(logit(Qa[a])+e[a]/G[:,a]).mean() for a in range(3)]
print("hand means",m)
st=CausalStudy(df,design=PointTreatment(outcome="Y",treatment="A",adjustment=COV))
res=[]
for cf in [False,True]:
  for est in [CounterfactualMean(),ATE(reference=0),ATE(reference=2),RiskRatio(reference=1),OddsRatio(reference=0),ATT(reference=0),ATC(reference=0)]:
    try:
        r=st.identify(est).estimate(outcome_learner=OracleQ(arms=3),treatment_learner=OracleG(arms=3),random_state=3,cross_fit=cf)
        f=r.to_frame()
        print(cf,type(est).__name__, [(x,round(p,6),round(l,4),round(u,4),s) for x,p,l,u,s in f[["estimand","psi","ci_lower","ci_upper","support"]].values])
        for x,p,l,u in f[["estimand","psi","ci_lower","ci_upper"]].values:
            if not (l<=p<=u): print("   CI does not contain psi!",x)
    except Exception as ex: print(cf,type(est).__name__,"ERR",type(ex).__name__,str(ex)[:250])
print("hand ate vs 0:",m[1]-m[0],m[2]-m[0]," ref2:",m[0]-m[2],m[1]-m[2]," rr ref1:",m[0]/m[1],m[2]/m[1])
o=lambda p:p/(1-p); print("hand or ref0",o(m[1])/o(m[0]),o(m[2])/o(m[0]))

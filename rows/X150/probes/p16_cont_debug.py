import warnings, numpy as np
warnings.filterwarnings("ignore")
from cleverly import CausalStudy, PointTreatment, ATE
from _law import *
dc=draw(3000,42,"continuous"); Wc=dc[list(COV)].to_numpy(); Ac=dc.A.to_numpy(); Yc=dc.Y.to_numpy()
a,b=Yc.min()-2,Yc.max()+2
st=CausalStudy(dc,design=PointTreatment(outcome="Y",treatment="A",adjustment=COV))
for kw in [dict(q_bounds=(a,b)),dict()]:
    r=st.identify(ATE(reference=0)).estimate(outcome_learner=OracleQReg(),treatment_learner=OracleG(),random_state=3,cross_fit=False,**kw)
    N=r.nuisances[0]; o=N.outcome
    print(kw, "psi",r.to_frame().psi.iloc[0])
    print("  initial arms[1][:3]",o.arms[1.0][:3], "Q_cont(1)",Q_cont(1,Wc)[:3])
    f=r.fluctuations["mean"]; print("  eps",f.epsilon,"targeted arms[1][:3]",f.targeted.arms[1.0][:3], "q_bounds cfg", getattr(r.config,'q_bounds',None))

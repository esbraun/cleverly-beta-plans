import numpy as np
from cleverly import CausalStudy, PointTreatment, ATT
from _law import *
df=draw(2000,1,"binary")
st=CausalStudy(df,design=PointTreatment(outcome="Y",treatment="A",adjustment=COV))
r=st.identify(ATT(reference=0)).estimate(outcome_learner=OracleQ(),treatment_learner=OracleG(),random_state=3,cross_fit=False)
print(type(r.nuisances), [a for a in dir(r.nuisances) if not a.startswith('_')])
print(type(r.fluctuations), r.fluctuations if not hasattr(r.fluctuations,'__len__') or len(str(r.fluctuations))<2000 else str(r.fluctuations)[:2000])
print(r.to_frame()[["estimand","psi","std_err"]])

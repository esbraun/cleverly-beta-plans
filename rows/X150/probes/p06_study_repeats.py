import warnings;warnings.filterwarnings('ignore')
from _law import *
from cleverly import CausalStudy, PointTreatment, ATE, CounterfactualMean, TMLEMethod, CrossFitting
df=draw(1000,1)
st=CausalStudy(df,design=PointTreatment(outcome="Y",treatment="A",adjustment=COV))
for est in [ATE(reference=0), CounterfactualMean()]:
    for how in ["kw","method"]:
        try:
            if how=="kw":
                r=st.identify(est).estimate(outcome_learner=OracleQ(),treatment_learner=OracleG(),repeats=3,random_state=1)
            else:
                r=st.identify(est).estimate(method=TMLEMethod(cross_fitting=CrossFitting(repeats=3)),outcome_learner=OracleQ(),treatment_learner=OracleG(),random_state=1)
            print(type(est).__name__,how,"ok",r.to_frame()[["estimand","psi","support"]].values.tolist())
        except Exception as e: print(type(est).__name__,how,type(e).__name__,str(e)[:300])

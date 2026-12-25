import sys; sys.path.insert(0,"/tmp/x336")
from law import *
from cleverly.learners import GLM
G=dict(outcome_learner=GLM(family="binomial"),treatment_learner=GLM(family="binomial"))
f=frame(1,k=300)
for t,rep,cl,ex in (("linearized",1,None,{}),("refit",1,None,dict(replicate_variance="refit")),("clustered",None,1,dict(cross_fit=True)),("jackknife",None,1,dict(cluster_variance="jackknife",cross_fit=True))):
    e=assess(f,rep,cl,**(G|ex))["calibration[S]"]; print(t,repr(float(e.variance)),e.reference_df,None if e.replicate is None else e.replicate.route,e.jackknife)

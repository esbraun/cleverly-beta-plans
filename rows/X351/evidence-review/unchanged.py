"""Default projection fits byte for byte, shipped against prototype with all fixes; and the iterative solver at a loose tol."""
import findings as F,probe,numpy as np
from cleverly.estimators import TMLE
import warnings
def raw(v,**k):
    F.ver(v);z=TMLE(outcome_learner=F.LinearRegression(),treatment_learner=F.DummyClassifier(),n_folds=5,random_state=7,simultaneous=False,targeting_scheme="pooled",q_bounds=(-10.,25.),**k).fit(probe.frame(7,300,"binary"),outcome="Y",treatment="A",covariates=["V","W"]).single()
    f=next(iter(z.fluctuations.values()));return [np.asarray(a).tobytes() for a in [f.score,f.epsilon,f.targeted.observed,f.trace]+[a for e in z.estimates.values() for a in(e.psi,e.plugin_std_error,e.ci)]]
print("default projection equal",raw("main",**probe.axis("difference"))==raw("fix",**probe.axis("difference")))
print("one-step arm means equal",raw("main",targeting="one_step")==raw("fix",targeting="one_step"))
for tol in(1e-10,.005):
    for lo,hi in((0,1),(1,0),(37.2,41.9)):
        f=probe.frame(7,300,"binary");f["V"]=lo+(hi-lo)*f.V;F.ver("main");x=F.fit(f,tol=tol,**probe.axis("difference"));print("Newton",tol,lo,x[0]*(hi-lo))

from tests.unit.test_replicate_weights import _point_frame,_data,_jk1_design
from cleverly.learners import GLM
from cleverly.estimators import TMLE
from cleverly.estimators.serialize import loads,dumps
import warnings
warnings.simplefilter("ignore")
for method in ("linearized","refit"):
    frame=_point_frame(J=40,per=12,seed=5)
    data=_data(frame,replicates=_jk1_design(40))
    f=TMLE(outcome_learner=GLM(family="binomial"),treatment_learner=GLM(family="binomial"),
        cross_fit=False,random_state=0,replicate_variance=method,estimands=["par","paf"],simultaneous=False).fit(data).single()
    for k in ("par","paf"):
        x=f[k]
        assert x._contrast.grouped and x.replicate is not None
        assert x.plugin_interval==loads(dumps(f))[k].plugin_interval
        print(method,k,x.inference,x._added,x.stamped_df,x.plugin_interval)

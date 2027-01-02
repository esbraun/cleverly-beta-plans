import warnings,runpy
import numpy as np
from cleverly.longitudinal.estimator import longitudinal_truncation_curve
globals().update({k:v for k,v in runpy.run_path("tmle/tests/unit/test_longitudinal_mixed_clusters.py").items() if not k.startswith("__")})
warnings.simplefilter("ignore")
d=panel()
x=d.assign(A=np.where(d.g<8,2*(d.g%2),1),B=d.index%3)
r=fit((GAP,GAP),frame=x,options={"n_folds":5,"repeats":3})
print("gap2 supported folds",[(s.estimates[KEY].effective_clusters,s.estimates[KEY].reference_df) for s in r._repeats])
print("reloaded",loads(dumps(r)).estimates[KEY].reference_df,"refit",r.estimator.refit(r.data).estimates[KEY].reference_df,"replay",len(longitudinal_truncation_curve(r,[.05,.1])))
for plan in [(1,Q),(Q,Q),(1,Incremental(2.))]:
    r=fit(plan,cls=IPSI if isinstance(plan[1],Incremental) else LTMLE,treatment_probabilities=np.column_stack([np.full(len(d),1/3),1/(1+np.exp(.4-.8*d.L))]))
    print("known",r.estimates[KEY].effective_clusters)
r=LTMLE({"p":DynamicRegimen("p",(lambda h:np.ones(len(h)),Q),rule_kind="known")},random_state=44426271,n_folds=1,simultaneous=False,treatment_learner=GLM(),outcome_learner=GLM(),pseudo_learner=GLM()).fit(d,**ROLES)
check(r.estimates[KEY],8)
print("rule",r.estimates[KEY].effective_clusters)

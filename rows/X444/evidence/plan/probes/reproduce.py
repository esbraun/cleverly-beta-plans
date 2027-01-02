"""Run from the lean checkout's parent with its source and tests on PYTHONPATH."""
import warnings
import numpy as np
from tests.unit.test_gformula_policy_tilt import (
    panel, drawn, share_of, Incremental, DynamicRegimen, GLM, LTMLE, ParametricGFormula,
)
from cleverly.longitudinal import IPSI
seed = 44426271
d = panel().sample(frac=1, random_state=seed).reset_index(drop=True)
i = np.arange(len(d))
d["g"] = np.where(d.A == 1, i % 8, 8 + i % 16)
print(len(d), d.g.nunique(), d[d.A == 1].g.nunique())
q = drawn(lambda h: share_of(.25,h),"quarter")
t = Incremental(2.)
plans = {k:DynamicRegimen(k,v) for k,v in dict(ft=(1,t),fp=(1,q),tt=(t,t)).items()}
g = np.column_stack([np.full(len(d),1/3),(1+d.L)/3])
for cls in (ParametricGFormula,IPSI,LTMLE):
    args = dict(n_draws=20) if cls is ParametricGFormula else dict(n_folds=1,pseudo_learner=GLM())
    with warnings.catch_warnings(record=True) as w:
        r = cls(plans,random_state=seed,simultaneous=False,treatment_learner=GLM(),
                outcome_learner=GLM(),**args).fit(d,outcome="Y",treatment=["A","B"],
                baseline=["W"],time_varying=[[],["L"]],id="g",
                **(dict(treatment_probabilities=g) if cls is LTMLE else {}))
    print(cls.__name__,[x.category.__name__ for x in w])
    for k in plans:
        e = r.estimates[f"ey_regimen[{k}]"]
        print(k,e.psi,e.std_error,e.reference_df,e.ci,e.inference,e.supplies_inference,str(e.support)[:100])

import sys; sys.path.insert(0,'/tmp/claude-0/a3')
from common import *
from dataclasses import replace
from cleverly.datasets import make_binary_outcome
from cleverly.estimators import TMLE
from sklearn.linear_model import LogisticRegression
from tests.unit._direct_effect_support import column_only, level_only, cde_frame, fit_cde
from tests.conftest import fast_tmle, IN_SAMPLE
frame,_ = make_binary_outcome(n=400, seed=17)
res = TMLE(outcome_learner=LogisticRegression(max_iter=1000), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, simultaneous=False, random_state=0).fit(frame, outcome="Y", treatment="A").single()
for name, edit in (("column_only", column_only), ("level_only", level_only)):
    r = edit(res)
    check("205 "+name+" via result.sensitivity.evalue()", lambda r=r: r.sensitivity.evalue(), "CapabilityError","invalid_declaration","without both its column and its fitted")
# control: real intermediate= fit has both and does not refuse
cf = fit_cde(cde_frame())
lv = list(cf.keys())[0] if hasattr(cf,'keys') else None
print("   control: intermediate= fit names both; evalue ok:", type(cf[lv].sensitivity.evalue()).__name__ if lv is not None else None)

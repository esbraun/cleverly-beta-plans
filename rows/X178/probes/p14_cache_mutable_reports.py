"""X178 probe 14 (findings review 1): the cache hands back its stored report object, so a caller who mutates it changes later answers (X178-F7)."""
import warnings; warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_linear_ate
frame, _ = make_linear_ate(n=1000, seed=1)
st = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2","W3","W4")))
r = st.identify(ATE()).estimate(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=0)
for op in ("influence","nuisance_models","support"):
    a = getattr(r.diagnostics, op)()
    print(op, {k: type(v).__name__ for k,v in vars(a).items()} if hasattr(a,'__dict__') else [ (s, type(getattr(a,s)).__name__) for s in a.__slots__])
n = r.diagnostics.nuisance_models()
s = r.diagnostics.support()
print(s.truncated, s.effective_sample_size)
k = next(iter(s.truncated)); s.truncated[k] = 0.42
k2 = next(iter(s.effective_sample_size)); s.effective_sample_size[k2]['ratio'] = 1.0
s2 = r.diagnostics.support(); print("second call:", s2.truncated, s2.effective_sample_size)
for op in ("influence", "nuisance_models", "support", "score_equations"):
    print(op, "same object on a cache hit:", getattr(r.diagnostics, op)() is getattr(r.diagnostics, op)())
# reach into a validate() not yet cached: an ESS ratio of 0.5 shows in the overlap row
k3 = next(iter(s.effective_sample_size)); s.effective_sample_size[k3]['ratio'] = 0.5
print("validate after edit:", r.validate()["support"].detail[:110])
# a type-changing edit, on a fresh validate (clear only the validate entry)
for key in [k for k in r.assessment_cache if k.startswith("validate")]: del r.assessment_cache[key]
s.effective_sample_size[k3]['ratio'] = "x"
try:
    r.validate(); print("string edit: no error")
except Exception as e:
    print("string edit: validate() raises", type(e).__name__, str(e)[:80])

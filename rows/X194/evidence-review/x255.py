"""Which targeting groups the Riesz method refuses at construction, and whether they ever fitted."""
import warnings; warnings.simplefilter("ignore")
from cleverly import *
from cleverly.riesz import DirectRiesz, AnalyticRepresenter
from cleverly.datasets import make_binary_outcome
from sklearn.linear_model import LogisticRegression
f = make_binary_outcome(n=200, seed=1); f = getattr(f, "frame", f); f = f[0] if isinstance(f, tuple) else f
e = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"))).identify(ATE())
class Sub(RieszTargeting): pass
for t in (Targeting(), Targeting(max_iter=23), None, {"max_iter": 23}, RieszTargeting(), RieszTargeting(max_iter=23), Sub()):
    for rep in (DirectRiesz(), AnalyticRepresenter()):
        try: m = RieszTMLEMethod(targeting=t, representer=rep, models=ModelSpec(outcome_learner=LogisticRegression(), **({"treatment_learner": LogisticRegression()} if isinstance(rep, AnalyticRepresenter) else {}))); built = "built"
        except Exception as x: print(type(t).__name__, type(rep).__name__, "constructor", type(x).__name__, str(x)[:90]); continue
        try: r = e.estimate(method=m); print(type(t).__name__, type(rep).__name__, "built; fits")
        except Exception as x: print(type(t).__name__, type(rep).__name__, "built;", type(x).__name__, str(x)[:80])

"""X159 p07: planned_fits against counted learner fits for the DR-TMLE projection (C4, C6).

The fuzzer (n = 600, L0) read planned 3170 against 1010 fitted for method="drtmle" on a
ConditionalContrast, while the same method on the ATE reads 3170 against 2870.
"""
import os, sys, warnings
warnings.simplefilter("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cleverly import ATE, CausalStudy, ConditionalContrast, PointTreatment
from cleverly.bases import Linear, Modifiers
from _law import make
from _count import CALLS, CountingLogit, CountingOLS

frame, _ = make(600, seed=1, binary=True)
st = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("x1", "x2", "x3")))
for name, est, extra in (("ATE", ATE(), {}), ("cate Linear(x1)", ConditionalContrast(Modifiers(["x1"]), model=Linear(["x1"])), {}),
                         ("cate in sample", ConditionalContrast(Modifiers(["x1"]), model=Linear(["x1"])), {"cross_fit": False})):
    eff = st.identify(est)
    kw = dict(outcome_learner=CountingLogit(max_iter=1000), treatment_learner=CountingLogit(max_iter=1000), random_state=0, **extra)
    from cleverly.methods import DRTMLEMethod
    m = DRTMLEMethod(reduced_outcome_learner=CountingOLS(), reduced_mechanism_residual_learner=CountingOLS())
    plan = eff.planned_fits(m, **kw)
    CALLS["n"] = 0
    eff.estimate(m, **kw)
    total = getattr(plan, "total", plan)
    print(f"| {name} | {total} | {CALLS['n']} |")

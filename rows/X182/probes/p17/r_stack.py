import sys; sys.path.insert(0,'/tmp/claude-0/a3')
from common import *
import numpy as np, pandas as pd
from cleverly import CrossFitting, TMLEMethod, SplitPlan, Inference
from cleverly.learners import random_partition
from cleverly.estimators import TMLE, CTMLE, DRTMLE
from tests import discrete_law_mar as law
from tests.unit._natural_course_support import NeverFit, never_fit_learners, stacked_tmle
from tests.unit import test_arm_indexed_stacked_mar as am
from tests.unit import test_natural_course_crossfit as nc

print("=== 494: declaration check (CrossFitting / TMLEMethod construction)")
check("494 n_folds=1", lambda: CrossFitting(enabled=True, n_folds=1, stratify_by="none"), "MethodConfigurationError","invalid_declaration","n_folds=1")
check("494 repeats<1", lambda: CrossFitting(repeats=0), "MethodConfigurationError","invalid_declaration")
check("494 stratify_by=treatment", lambda: CrossFitting(stratify_by="treatment"), "MethodConfigurationError","implementation_gap")
check("494 split_plan not a SplitPlan", lambda: CrossFitting(split_plan="x"), "MethodConfigurationError","invalid_declaration")
plan = SplitPlan.from_folds([random_partition(60, 3, seed=0)])
check("494 plan + n_bootstrap (TMLEMethod)", lambda: TMLEMethod(cross_fitting=CrossFitting(split_plan=plan), inference=Inference(n_bootstrap=5)), "MethodConfigurationError","invalid_declaration")
check("494 repeats>1 with cross-fitting off", lambda: CrossFitting(enabled=False, repeats=2), "MethodConfigurationError","invalid_declaration")
# engine raises ValueError with same reason
try:
    stacked_tmle(n_folds=1, **never_fit_learners())
    print("engine n_folds=1 at construction: no error")
except Exception as e: print("   engine n_folds=1:", type(e).__name__, "| is ValueError:", isinstance(e, ValueError), "| refusal attr:", getattr(e,'refusal',None) and e.refusal.reason)
try:
    stacked_tmle(stratify_folds="treatment", **never_fit_learners())
except Exception as e: print("   engine stratify_folds=treatment:", type(e).__name__, "| ValueError:", isinstance(e, ValueError), "| reason:", getattr(e,'refusal',None) and e.refusal.reason)

print("=== 495 (natural course) composition check, at fit start before any learner")
def nc_fit(**kw):
    NeverFit.calls = 0
    nc._fit(**never_fit_learners(), **kw)
def nc_check(label, kw, cls, code, pat=None):
    r = check(label, lambda: nc_fit(**kw), cls, code, pat); print("     NeverFit.calls =", NeverFit.calls); return r
nc_check("495 targeting_scheme=fold", dict(targeting_scheme="fold"), "CapabilityError","implementation_gap")
nc_check("495 cv_evaluation=True", dict(cv_evaluation=True), "CapabilityError","implementation_gap")
# intermediate
NeverFit.calls=0
check("495 intermediate=", lambda: stacked_tmle(**never_fit_learners()).fit(law.frame().assign(Z=(np.arange(law.N)%2).astype(float)), outcome="Y", treatment="A", covariates=("W",), delta="Delta", intermediate="Z"), "CapabilityError", "implementation_gap", "intermediate= is not implemented")
print("     NeverFit.calls =", NeverFit.calls)
fr = law.frame()
for label, build in (
  ("CTMLE oat shared", lambda: CTMLE(strategy="oat", oat_design="shared", estimands=("ey_obs",), cross_fit=False, **never_fit_learners())),
  ("DRTMLE guarded", lambda: DRTMLE(estimands=("ey_obs",), cross_fit=False, **never_fit_learners())),
  ("DRTMLE guard=()", lambda: DRTMLE(estimands=("ey_obs",), guard=(), cross_fit=False, **never_fit_learners()))):
    NeverFit.calls=0
    check("495 "+label, lambda b=build: b().fit(fr, outcome="Y", treatment="A", covariates=("W",), delta="Delta"), "CapabilityError","implementation_gap")
    print("     NeverFit.calls =", NeverFit.calls)
# invalid_declaration by requirement: continuous outcome w/o q_bounds (stacked)
cf = law.frame()
cf2 = cf.assign(Y=cf["Y"]*1.7)
NeverFit.calls=0
check("495 continuous outcome without q_bounds (stacked)", lambda: stacked_tmle(**never_fit_learners(), q_bounds=None).fit(cf2, outcome="Y", treatment="A", covariates=("W",), delta="Delta"), "CapabilityError","invalid_declaration")
print("     NeverFit.calls =", NeverFit.calls)

print("=== 496 response support (natural course)")
def preflight(case):
    pass
folds = nc._preflight_folds(); last = nc.PREFLIGHT_FOLDS-1
for rare in ("response","nonresponse"):
    rare_rows = folds.test_index(last)[: (4 if rare=="response" else 2)]
    frame = nc._response_frame(rare, rare_rows)
    if rare=="response": frame.loc[rare_rows,"Y"]=[0.0,1.0,0.0,1.0]
    NeverFit.calls=0
    check("496 complement lacks "+rare, lambda frame=frame: nc._fit(frame, n_folds=nc.PREFLIGHT_FOLDS, **never_fit_learners()), "DataError","invalid_declaration","training complement")
    print("     NeverFit.calls =", NeverFit.calls)
NeverFit.calls=0
check("496 sample has 1 nonrespondent", lambda: nc._fit(nc._response_frame("nonresponse", np.array([0])), n_folds=nc.PREFLIGHT_FOLDS, **never_fit_learners()), "DataError","invalid_declaration","1 nonrespondent")
print("     NeverFit.calls =", NeverFit.calls)

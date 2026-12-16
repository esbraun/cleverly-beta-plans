"""Where the classifier density ratio's memory goes on X143's C12 point MTP fit (9y pilot).

usage (from external-review/library-audit-2026-12-06, PYTHONPATH=<src>:$PWD:<X143 part5 dir>):
  python ratio_breakdown.py <n> [mtp|vec]
Logs, per classifier fit, the traced memory just before the learner fit (the stacked design is
live) and the traced peak since the previous mark, in designs (8 n p bytes).
"""
import sys, time, tracemalloc, warnings
warnings.simplefilter("ignore")
import cleverly
import p5_law
import cleverly.learners.density_ratio as dr
from cleverly.interventions import Shift, Support
from harness import data
from harness.learners import l0

n = int(sys.argv[1])
kind = sys.argv[2] if len(sys.argv) > 2 else "mtp"
if kind == "vec":  # X143 diag_fitmem.py's C12d law
    import numpy as np
    from cleverly.interventions import JointPolicy
    frame, truth = data.make("point", n=n, p=100, outcome="binary", treatment="binary")
    D = data.design_bytes(frame, truth)
    rng = np.random.default_rng(11)
    frame = frame.rename(columns={truth.design["treatment"]: "F"}); frame["F"] = frame["F"].astype(float)
    frame["D"] = p5_law.dose_mean(frame) + 0.5 * frame["F"] + np.clip(rng.standard_normal(len(frame)), -4.0, 4.0)
    declared = dict(truth.design)
    declared.update(treatment=["F", "D"], continuous_treatment=["D"], treatment_support={"D": Support(p5_law.lower, p5_law.upper)})
    declared.pop("treatment_kind", None)
    target = cleverly.ModifiedTreatmentPolicyEffect(policies=(
        JointPolicy("half", components={"D": Shift(0.5, cap=None)}, policy_kind="known"),
        JointPolicy("one", components={"D": Shift(1.0, cap=None)}, policy_kind="known")))
else:
    frame, truth = data.make("point", n=n, p=100, outcome="binary", treatment="continuous")
    D = data.design_bytes(frame, truth)
    declared = dict(truth.design); declared["treatment_support"] = Support(p5_law.lower, p5_law.upper)
    target = cleverly.ModifiedTreatmentPolicyEffect(policies=(Shift(0.5, cap=None, name="half"), Shift(1.0, cap=None, name="one")))
study = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**declared))
log = []
real = dr.fit_learner
real_cr = dr.classifier_ratio
def cr(*a, **k):
    cur, pk = tracemalloc.get_traced_memory(); tracemalloc.reset_peak()
    log.append(("enter classifier_ratio", None, round((cur - base) / D, 2), round((pk - base) / D, 2)))
    out = real_cr(*a, **k)
    cur, pk = tracemalloc.get_traced_memory(); tracemalloc.reset_peak()
    log.append(("leave classifier_ratio", None, round((cur - base) / D, 2), round((pk - base) / D, 2)))
    return out
for mod in list(sys.modules.values()):
    if getattr(mod, "classifier_ratio", None) is real_cr and mod is not dr:
        mod.classifier_ratio = cr
dr.classifier_ratio = cr
def fit(model, design, *a, **k):
    cur, pk = tracemalloc.get_traced_memory(); tracemalloc.reset_peak()
    log.append(("before classifier fit", design.shape, round((cur - base) / D, 2), round((pk - base) / D, 2)))
    out = real(model, design, *a, **k)
    cur, pk = tracemalloc.get_traced_memory(); tracemalloc.reset_peak()
    log.append(("after classifier fit", None, round((cur - base) / D, 2), round((pk - base) / D, 2)))
    return out
dr.fit_learner = fit
tracemalloc.start(); base = tracemalloc.get_traced_memory()[0]; t = time.time()
study.estimate(target, outcome_learner=l0("classification"), treatment_learner=l0("classification"), random_state=0)
cur, pk = tracemalloc.get_traced_memory()
for row in log: print(row)
print("design bytes D", D, "frame", frame.shape)
print(f"n={n}: traced peak since last mark {(pk-base)/D:.2f} designs; held after {(cur-base)/D:.2f}; {time.time()-t:.0f}s")

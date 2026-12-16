"""9ab pilot: what is live at the traced peak of X143's vector MTP fit (C12d law).

usage (from external-review/library-audit-2026-12-06; PYTHONPATH=<src>:$PWD:<X143 part5>):
  python peak_snapshot.py <n>
A profile hook checks the traced memory on every Python return and keeps a snapshot each time it
passes the last one by 5%; the last snapshot is the peak's. Prints the largest allocations, with
their cleverly frames, in designs.
"""
import sys, tracemalloc, warnings
warnings.simplefilter("ignore")
import numpy as np
import cleverly, p5_law
from cleverly.interventions import JointPolicy, Shift, Support
from harness import data
from harness.learners import l0

n = int(sys.argv[1])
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
study = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**declared))
state = {"best": 0, "snap": None, "where": None}
def hook(f, event, arg):
    if event != "return":
        return
    cur = tracemalloc.get_traced_memory()[0]
    if cur > state["best"] * 1.05 and cur - base > 0.5 * D:
        state["best"] = cur
        state["snap"] = tracemalloc.take_snapshot()
        state["where"] = f"{f.f_code.co_filename}:{f.f_lineno} {f.f_code.co_name}"
tracemalloc.start(30); base = tracemalloc.get_traced_memory()[0]; start = tracemalloc.take_snapshot()
sys.setprofile(hook)
study.estimate(target, outcome_learner=l0("classification"), treatment_learner=l0("classification"), random_state=0)
sys.setprofile(None)
print(f"peak traced {(state['best'] - base) / D:.2f} designs at the return of {state['where']}")
for st in state["snap"].compare_to(start, "traceback")[:10]:
    if st.size_diff < 0.05 * D: break
    print(f"{st.size_diff / D:.2f} designs")
    for line in st.traceback.format():
        if "cleverly/" in line and "File" in line: print("   ", line.strip())

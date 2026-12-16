"""What the point MTP fit holds when the classifier ratio starts (9y pilot): tracemalloc top 12."""
import sys, tracemalloc, warnings
warnings.simplefilter("ignore")
import cleverly, p5_law
import cleverly.learners.density_ratio as dr
from cleverly.interventions import Shift, Support
from harness import data
from harness.learners import l0
n = int(sys.argv[1])
frame, truth = data.make("point", n=n, p=100, outcome="binary", treatment="continuous")
D = data.design_bytes(frame, truth)
declared = dict(truth.design); declared["treatment_support"] = Support(p5_law.lower, p5_law.upper)
target = cleverly.ModifiedTreatmentPolicyEffect(policies=(Shift(0.5, cap=None, name="half"), Shift(1.0, cap=None, name="one")))
study = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**declared))
real = dr.classifier_ratio
done = []
def cr(*a, **k):
    if not done:
        done.append(1)
        snap = tracemalloc.take_snapshot().compare_to(start, "traceback")
        for st in snap[:12]:
            if st.size_diff < 0.02 * D: break
            print(f"{st.size_diff / D:.2f} designs")
            [print("   ", l) for l in st.traceback.format() if "cleverly/" in l and "File" in l]
    return real(*a, **k)
for mod in list(sys.modules.values()):
    if getattr(mod, "classifier_ratio", None) is real: mod.classifier_ratio = cr
tracemalloc.start(25); start = tracemalloc.take_snapshot()
study.estimate(target, outcome_learner=l0("classification"), treatment_learner=l0("classification"), random_state=0)

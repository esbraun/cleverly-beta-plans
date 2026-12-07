"""X156 p07: T4 support report agrees with the fit (asymptotic: the mean ratio of a policy that
preserves support is 1). Prints each policy's support record on both routes. Run: python -I p07_support_agreement.py
"""
import sys, os, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
warnings.simplefilter("ignore")
import _law as L
from cleverly import CausalStudy, ModifiedTreatmentPolicy as MTP
from cleverly.interventions import Shift

f = L.draw(4000, 5)
for route, kw in (("classifier", {}), ("density", {"ratio": "density", "density_bins": 20})):
    r = CausalStudy(f, design=L.design()).estimate(
        MTP([Shift(0.5, cap=None), Shift(0.5, cap=1.0, name="capped")]), **L.learners(), random_state=4, **kw)
    for name, s in r.diagnostics.support().items():
        print(route, name, "mean_ratio", round(float(s.mean_ratio), 4),
              "fold means", [round(float(x), 3) for x in (s.fold_mean_ratio or [])],
              "max", round(float(s.max_ratio), 2), "ess", round(float(s.effective_sample_size)),
              "min_density", s.min_density, "unsupported", s.unsupported)

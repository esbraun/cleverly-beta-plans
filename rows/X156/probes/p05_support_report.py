"""X156 p05: the support report and the learner diagnostics on a fitted MTP (P16, P19).

mean_ratio's reference is 1 for an uncapped shift of a normal dose (TR table: the dose is normal
given W, so a shift keeps conditional support). Both routes.

Run: python -I p05_support_report.py
"""

import sys, os, warnings, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
warnings.simplefilter("ignore")
import _law as L
from cleverly import CausalStudy, ModifiedTreatmentPolicy as MTP
from cleverly.interventions import Shift

f = L.draw(3000, 21)
s = CausalStudy(f, design=L.design())
for route in ("classifier", "density"):
    extra = {} if route == "classifier" else {"ratio": "density"}
    r = s.estimate(MTP([Shift(0.5, cap=None), Shift(0.5, cap=1.5, name="capped")]), **L.learners(), random_state=2, **extra)
    print(f"== {route}")
    for name in ("support", "learners", "nuisance_models"):
        t0 = time.time()
        try:
            out = getattr(r.diagnostics, name)()
            txt = str(out)
            print(f"-- diagnostics.{name}() [{time.time()-t0:.1f}s]")
            print("\n".join(txt.splitlines()[:30]))
        except Exception as e:
            print(f"-- diagnostics.{name}(): {type(e).__name__}: {str(e)[:300]}")

"""Quickstart: planned_fits of the binary example with the default library, against counted candidate fits."""
import warnings, time; warnings.filterwarnings("ignore")
import _count
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_binary_outcome
t, _ = make_binary_outcome(n=2_000, seed=11)
eff = CausalStudy(t, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3"))).identify(ATE(reference=0))
p = eff.planned_fits(random_state=7)
print("planned", p.total_fits, p.total_candidate_fits, p.exact)
_count.reset(); t0 = time.time()
r = eff.estimate(random_state=7)
print("counted", _count.total(), dict(_count.COUNTS), "wall", round(time.time() - t0, 1), "s")

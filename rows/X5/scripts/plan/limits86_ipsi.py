"""Plan rev 8.6 (copied from review 12): IPSI large-n limits under rev 8.5's correctly specified pseudo-regressions.

Same construction as oracle_limits.py (per-arm least squares with an intercept on the law's true
u and v for the (A, W) regressions, u-bar and Delta v), and pooled least squares on 1, the true
Delta s(0, W), Delta s(1, W) and q2(W) for the two W-only regressions, Delta s and q2.  Prints the
IPSI effects' limit minus the truth in efficient SD.  R12_PSEUDO=exact gives final3.py's values.
Usage, from rows/X5/scripts/plan: python limits86_ipsi.py <law> "<cells>"
"""
import os
import sys

sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("F3_MODE", "ipsi")
law_name, cells = sys.argv[1], sys.argv[2]
sys.argv = [sys.argv[0], law_name, "truth"]
import limits86 as ol  # noqa: E402  (patches pop.cm when R12_PSEUDO=oracle)

pop, f3, L, nu0 = ol.pop, ol.f3, ol.L, ol.nu0
deltas = f3.deltas
est0 = pop.ipsi_fit(L, nu0, deltas); ie0 = pop.ipsi_effects(est0, deltas)
cm_now = pop.cm; pop.cm = ol.cm0
isd = f3.ipsi_sd(L, nu0, est0, deltas)
pop.cm = cm_now
print("cell       | " + " ".join(f"{k:>8s}" for k in ie0))
for c in cells.split(";"):
    nu, pk, us = f3.build(c); f3.set_pseudo(pk or "p2")
    est = pop.ipsi_fit(L, nu, deltas, pwrong=pk is not None); ie = pop.ipsi_effects(est, deltas)
    print(f"  {c:9s}| " + " ".join(f"{(ie[k] - ie0[k]) / isd[k]:+8.3f}" for k in ie0)
          + f"  (passes {est['_iter']}, score {est['_score']:.0e})", flush=True)
    f3.set_pseudo("p2")

"""X23: large-n limits of the composite DR-TMLE under each drift, for the study floors."""

import sys
import time
import warnings

import numpy as np

from tests.studies import canonical_composite_drtmle as s
from tests.studies import mar_arm_indexed_laws as laws

warnings.simplefilter("ignore")
N = int(sys.argv[1]) if len(sys.argv) > 1 else 200_000

WRONG_RECORDED = np.array([0.70, 0.95, 0.60])


def wrong(law):
    g = laws._two_arm(laws.WRONG_G_TWO) if law.arms == 2 else laws.WRONG_G_THREE
    rec = None if law.pi_treatment is None else WRONG_RECORDED
    return g, rec


for scenario, law in s.LAWS.items():
    truths = laws.truths(law)
    print(scenario, "recorded", np.round(law.recorded, 3), "cond g", np.round(law.conditional_g, 3).tolist())
    frame = laws.sample(law, N, 99)
    contrasts = ["ate"] if law.arms == 2 else ["ate[low vs high]", "ate[mid vs high]"]
    g, rec = wrong(law)
    for label, kw in [
        ("both_correct", {}),
        ("outcome_drift", {"mu": 1 - law.mu}),
        ("mechanism_drift", {"g": g, "recorded": rec}),
        ("both_wrong", {"mu": 1 - law.mu, "g": g, "recorded": rec}),
        ("both_wrong_coarse", {"mu": np.full_like(law.mu, 0.5), "g": g, "recorded": rec}),
    ]:
        t0 = time.time()
        res = s.fit_cleverly(frame, law, request=("ate",) if law.arms == 2 else ("ate",), simultaneous=False, **kw)
        fl = res.repeats[0].fluctuations["mean"]
        bias = {c: round(res.estimates[c].psi - truths[c], 4) for c in contrasts}
        tm = s.fit_cleverly(frame, law, guard=(), request=("ate",), simultaneous=False, **kw)
        tbias = {c: round(tm.estimates[c].psi - truths[c], 4) for c in contrasts}
        print(f"  {label:18s} dr {bias} tmle {tbias} exit={fl.reduction.exit_reason} rounds={len(fl.reduction.trace)} {time.time()-t0:.0f}s")
    # complete-case control: drop unrecorded rows, then fit with delta only
    if law.pi_treatment is not None:
        cc = frame.loc[frame["DeltaA"] == 1.0].drop(columns="DeltaA").reset_index(drop=True)
        import dataclasses
        cc_law = dataclasses.replace(law, pi_treatment=None)
        res = s.fit_cleverly(cc, cc_law, request=("ate",), simultaneous=False)
        print("  complete_case dr", {c: round(res.estimates[c].psi - truths[c], 4) for c in contrasts})

"""X23: search both-wrong drift tables for the three-arm law (DR-TMLE, differences on one frame)."""

import itertools
import sys
import warnings

import numpy as np

from tests.studies import canonical_composite_drtmle as s
from tests.studies import mar_arm_indexed_laws as laws

warnings.simplefilter("ignore")
N = int(sys.argv[1]) if len(sys.argv) > 1 else 40_000
scenario = sys.argv[2] if len(sys.argv) > 2 else s.THREE_ARM
law = s.LAWS[scenario]
k = law.arms
frame = laws.sample(law, N, 7)
contrasts = ["ate"] if k == 2 else ["ate[low vs high]", "ate[mid vs high]"]
base = s.fit_cleverly(frame, law, request=("ate",), simultaneous=False)
ref = {c: base.estimates[c].psi for c in contrasts}
mus = {
    "flip": 1 - law.mu,
    "half": np.full_like(law.mu, 0.5),
    "armroll": np.roll(law.mu, 1, axis=1),
}
gs = {
    "wrong": laws._two_arm(laws.WRONG_G_TWO) if k == 2 else laws.WRONG_G_THREE,
    "uniform": np.full((3, k), 1 / k),
    "armroll": np.roll(law.conditional_g, 1, axis=1),
}
recs = {"wrong": np.array([0.70, 0.95, 0.60]), "true": None}
for (mn, mu), (gn, g), (rn, rec) in itertools.product(mus.items(), gs.items(), recs.items()):
    if law.pi_treatment is None and rn == "wrong":
        continue
    res = s.fit_cleverly(frame, law, request=("ate",), simultaneous=False, mu=mu, g=g, recorded=rec)
    diff = {c: round(res.estimates[c].psi - ref[c], 4) for c in contrasts}
    print(mn, gn, rn, diff, res.repeats[0].fluctuations["mean"].reduction.exit_reason, flush=True)

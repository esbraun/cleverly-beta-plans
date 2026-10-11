"""X23: candidate drift tables for the both-wrong controls, as differences on one frame."""

import sys
import warnings

import numpy as np

from tests.studies import canonical_composite_drtmle as s
from tests.studies import mar_arm_indexed_laws as laws

warnings.simplefilter("ignore")
N = int(sys.argv[1]) if len(sys.argv) > 1 else 100_000
which = sys.argv[2] if len(sys.argv) > 2 else "all"

for scenario, law in s.LAWS.items():
    if which != "all" and which != scenario:
        continue
    frame = laws.sample(law, N, 7)
    contrasts = ["ate"] if law.arms == 2 else ["ate[low vs high]", "ate[mid vs high]"]
    base = s.fit_cleverly(frame, law, request=("ate",), simultaneous=False)
    ref = {c: base.estimates[c].psi for c in contrasts}
    k = law.arms
    rec_true = law.recorded
    candidates = {
        "g_uniform_mu_flip": dict(mu=1 - law.mu, g=np.full((3, k), 1 / k)),
        "g_uniform_mu_half": dict(mu=np.full_like(law.mu, 0.5), g=np.full((3, k), 1 / k)),
        "g_wrong_mu_roll": dict(
            mu=np.roll(law.mu, 1, axis=0),
            g=laws._two_arm(laws.WRONG_G_TWO) if k == 2 else laws.WRONG_G_THREE,
        ),
        "g_uniform_mu_roll": dict(mu=np.roll(law.mu, 1, axis=0), g=np.full((3, k), 1 / k)),
    }
    for name, kw in candidates.items():
        if law.pi_treatment is not None:
            kw = {**kw, "recorded": np.full(3, float(np.mean(rec_true)))}
        dr = s.fit_cleverly(frame, law, request=("ate",), simultaneous=False, **kw)
        one_mu = s.fit_cleverly(frame, law, request=("ate",), simultaneous=False, mu=kw["mu"])
        one_g = s.fit_cleverly(
            frame, law, request=("ate",), simultaneous=False,
            **{key: value for key, value in kw.items() if key != "mu"},
        )
        print(
            scenario, name,
            "both", {c: round(dr.estimates[c].psi - ref[c], 4) for c in contrasts},
            "mu-only", {c: round(one_mu.estimates[c].psi - ref[c], 4) for c in contrasts},
            "g-only", {c: round(one_g.estimates[c].psi - ref[c], 4) for c in contrasts},
            dr.repeats[0].fluctuations["mean"].reduction.exit_reason,
            flush=True,
        )

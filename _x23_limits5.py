"""X23 remediation: a dedicated both-wrong control for the three-arm low contrast.

Same-frame differences from the both-correct fit at n = 100,000, seeds 7 and 8.
"""

import sys
import warnings

import numpy as np

from tests.studies import canonical_composite_drtmle as s
from tests.studies import mar_arm_indexed_laws as laws

warnings.simplefilter("ignore")
N = int(sys.argv[1]) if len(sys.argv) > 1 else 100_000
seeds = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else [7, 8]
law = s.LAWS[s.THREE_ARM]
contrasts = ["ate[low vs high]", "ate[mid vs high]"]
mu_roll = np.roll(law.mu, 1, axis=1)
g_roll = np.roll(law.conditional_g, 1, axis=1)
g_uniform = np.full_like(law.conditional_g, 1 / 3)
recorded = np.array([0.70, 0.95, 0.60])
cases = {
    "roll_roll_wrong": dict(mu=mu_roll, g=g_roll, recorded=recorded),
    "roll_uniform_wrong": dict(mu=mu_roll, g=g_uniform, recorded=recorded),
    "roll_outcome_only": dict(mu=mu_roll),
    "roll_mechanism_only": dict(g=g_roll, recorded=recorded),
}
for seed in seeds:
    frame = laws.sample(law, N, seed)
    base = s.fit_cleverly(frame, law, request=("ate",), simultaneous=False)
    ref = {c: base.estimates[c].psi for c in contrasts}
    for name, tables in cases.items():
        res = s.fit_cleverly(frame, law, request=("ate",), simultaneous=False, **tables)
        fl = res.repeats[0].fluctuations["mean"].reduction
        print(
            seed, name, {c: round(res.estimates[c].psi - ref[c], 4) for c in contrasts},
            fl.exit_reason, len(fl.trace), flush=True,
        )

"""X23: the declared drift tables at large n, as differences from the both-correct fit."""

import sys
import warnings

import numpy as np

from tests.studies import canonical_composite_drtmle as s
from tests.studies import mar_arm_indexed_laws as laws
from tests.studies import composite_drtmle_properties as p

warnings.simplefilter("ignore")
N = int(sys.argv[1]) if len(sys.argv) > 1 else 100_000
seeds = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else [7]

for seed in seeds:
    for scenario, law in s.LAWS.items():
        frame = laws.sample(law, N, seed)
        contrasts = [name for prefix, (owner, name) in p.CONTRASTS.items() if owner == scenario]
        base = s.fit_cleverly(frame, law, request=("ate",), simultaneous=False)
        ref = {c: base.estimates[c].psi for c in contrasts}
        truth = p.TRUTHS[scenario]
        print(seed, scenario, "both_correct - truth", {c: round(ref[c] - truth[c], 4) for c in contrasts}, flush=True)
        for configuration in ("outcome_drift", "mechanism_drift", "both_wrong"):
            res = s.fit_cleverly(
                frame, law, request=("ate",), simultaneous=False, **p._tables(scenario, configuration)
            )
            fl = res.repeats[0].fluctuations["mean"].reduction
            print(
                seed, scenario, configuration,
                {c: round(res.estimates[c].psi - ref[c], 4) for c in contrasts},
                fl.exit_reason, len(fl.trace), flush=True,
            )

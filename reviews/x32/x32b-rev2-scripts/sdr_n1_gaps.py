"""M3: SDR N1 control gaps (absorbing reading) at n = 2,000 and n = 8,000, EIF-SE units.

The control's limit is X32a's ABSORBING_LIMIT (the absorbing g-formula): GLM mechanisms are
correct, so by Lemma 4 the SDR limit is that g-formula whatever the outcome fit."""
import numpy as np
from tests.studies import ltmle_repeated_law as L
from tests.studies import ltmle_repeated_properties as P

for label, limit in P.ABSORBING_LIMIT.items():
    plan, _, h = P.label_parts(label)
    plan = L.RULE if plan == "rule" else plan
    truth = L.BINARY.counterfactual(plan, h)
    sd = L.BINARY.eif_sd(plan, h)
    print(f"{label}: limit {limit:.4f}, truth {truth:.4f}, gap {(limit - truth) / (sd / np.sqrt(2000)):+.1f} SE@2000, {(limit - truth) / (sd / np.sqrt(8000)):+.1f} SE@8000")

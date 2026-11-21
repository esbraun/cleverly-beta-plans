"""Refit a few mtp-policy-variance keys under the tree on PYTHONPATH.

Usage: PYTHONPATH=<tree>/src:<tree> python refit.py <out.csv>
Property keys (family, label, replicate, n, requested) and primary keys (scenario, replicate).
"""
import sys

import cleverly
import pandas as pd
from tests.studies import canonical_mtp_policy_variance as s
from tests.studies import mtp_policy_variance_properties as p

PROPERTY_KEYS = [
    *[("policy_variance", "pricing_learned_ltmle_tau5", r, 5000, 1000) for r in range(2)],
    *[("policy_variance", "pricing_learned_sdr_tau5", r, 5000, 1000) for r in range(1)],
    *[("reporting_calibration", "up_learned_classifier_tau5_twin", r, 4000, 6400) for r in range(2)],
    *[("policy_calibration", "p4_ltmle", r, 4000, 3600) for r in range(1)],
    *[("policy_variance", "boundaries_ltmle_p4", r, 5000, 3600) for r in range(1)],
    *[("interval_calibration", "up_oracle_tau5_twin", r, 4000, 6400) for r in range(1)],
]
PRIMARY = [("atom_ltmle_tail", r) for r in range(1)] + [("pricing_ltmle_tau3_tail", 0)]
rows = []
for key in PROPERTY_KEYS:
    for row in p._fit(key, p._draw(key)):
        rows.append({"kind": "property", **row})
sizes = s.STUDY.sizes(s.STUDY.n)
for scenario, r in PRIMARY:
    key = (scenario, r, sizes[scenario])
    for row in s._replicate(key, s._draw(key)):
        rows.append({"kind": "primary", "property": "", "cell": row["scenario"], **row})
pd.DataFrame(rows).to_csv(sys.argv[1], index=False)
print(cleverly.__file__, len(rows))

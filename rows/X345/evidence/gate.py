"""Reproduce the gated SDR control read without fitting any model.

Supply the committed point and SE through a synthetic centred curve. The
accessor rejects the status before it can inspect that curve. Neither the
registered draw function nor the study's row builder is modified.
"""

import time
from dataclasses import replace
from unittest.mock import patch

import cleverly
import numpy as np
import pandas as pd
from cleverly._inference_status import CONSTANT_NODE_STATUS
from cleverly.exceptions import CapabilityError
from cleverly.inference.influence import make_estimate
from cleverly.validation._failures import recordable
from tests.studies import sdr_repeated_properties as s
from tests.studies.evidence.property_failures import allowed

r = s.STUDY
print(cleverly.__file__, r.slug, r.publication_policy)
family = "correction_necessity"
spec = next(x for x in s.FIT_SETS if x[0] == family)
payloads = s._payloads((spec,))
summary = pd.read_csv(r.artifacts / "properties.csv")
summary = summary[summary.property == family]
print(summary[["cell", "failed_replicates", "passed", "property_passed"]])
assert summary.property_passed.all()
data = pd.read_parquet(
    r.artifacts / "property-replicates.parquet", filters=[("property", "=", family)]
)
hits = []
for (payload,) in payloads:
    _, _, rep, _, seed, n = payload
    f = s._draw(payload)
    keep = (f.A1 == 1) & (f.A2 == (f.Y1 > 0)) & (f.A3 == (f.Y2 > 0)) & f.Y3.notna()
    y = f.Y3[keep]
    if y.nunique() != 2 or f.A3[keep].nunique() != 2:
        continue
    silent = [j for j in (0, 1) if y[f.A3[keep] == j].nunique() == 1]
    if not silent:
        continue
    print(rep, seed, pd.crosstab(f.A3[keep], y).to_dict())
    rows = data[data.replicate == rep].set_index("cell")
    assert len(rows) == 2 * len(s.GATED_LABELS)
    points = {}
    for label in s.GATED_LABELS:
        row = rows.loc[label + "__corrected"]
        name = s.label_estimand(label)
        curve = np.tile([-1.0, 1.0], n // 2) * row.std_error * np.sqrt(n - 1)
        points[name] = make_estimate(name, row.estimate, curve, n=n, rule_widened=False)

    def control(frame, label, rows=rows):
        return rows.loc[label + "__uncorrected", "estimate"]

    with (
        patch.object(s, "fit", return_value=points),
        patch.object(s, "uncorrected", control),
    ):
        assert len(s._fit_drawn(payload, f)) == len(rows)
        for label in ("rule_t3", "rule_vs_never_t3"):
            name = s.label_estimand(label)
            points[name] = replace(points[name], inference=CONSTANT_NODE_STATUS)
        try:
            s._fit_drawn(payload, f)
        except CapabilityError as err:
            assert not recordable(err)
            assert err.__traceback__.tb_next.tb_lineno == 731
            if not hits:
                print(str(err))
            hits.append(rep)
        else:
            raise AssertionError(rep)
limit = allowed(s.FAILURE_BOUND, len(payloads))
print(
    "fatal",
    len(hits),
    hits,
    "allowance if recordable",
    limit,
    "CPU",
    time.process_time(),
)
assert len(hits) > limit

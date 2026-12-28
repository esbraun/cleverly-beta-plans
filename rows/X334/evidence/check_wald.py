import sys

sys.path.insert(0, ".")
import pandas as pd
import numpy as np
from tests.studies import asymmetric_wald_properties as w
from tests.studies.evidence.asymmetric_audit import Group, contrast_replicates

d = pd.read_parquet("tests/canonical/asymmetric_wald/property-replicates.parquet")
out = []
for cell in (
    "d1_ate",
    "d2_ate",
    "ho_sparse_treat_ate",
    "d1_ate_v0",
    "rare_ate",
    "boundary_1000_ate",
    "boundary_2000_ate",
):
    b = d[d.cell == cell]
    shown = b[w.withheld_triggers(b) == ""]
    rows = shown.set_index("replicate")
    data = rows.rename(
        columns=dict(
            nu="curve_df",
            arm_correlation="correlation",
            arm1_estimate="minuend",
            arm1_std_error="minuend_se",
            arm0_estimate="subtrahend",
            arm0_std_error="subtrahend_se",
        )
    ).assign(no_gap=False, shared_rows=False)
    g = Group(cell, "property", "", rows, shown.index)
    keys, reading, why = contrast_replicates(g, data, alpha=0.05, gate="coverage")
    print(cell, len(b), len(shown), why)
    if reading is None:
        continue
    new = shown.arm_correlation > 0.3
    low, high = w.candidate_interval(shown, "skew_t")
    low = np.where(new, low, shown.rule_lower)
    high = np.where(new, high, shown.rule_upper)
    assert np.array_equal(w._covers(shown, low, high), reading[0])
    out.append(
        (
            cell,
            len(b),
            len(shown),
            int(new.sum()),
            int(b.covered.sum()),
            int(reading[0].sum()),
            sorted(keys & set(shown.replicate[new])),
        )
    )
    d.loc[shown.index, "rule_lower"] = low
    d.loc[shown.index, "rule_upper"] = high
    d.loc[shown.index, "covered"] = reading[0]
    d.loc[shown.index, "rejected"] = 1 - reading[0]
print(out)
pd.DataFrame(
    out,
    columns=[
        "cell",
        "total",
        "shown",
        "changed_scale",
        "covered_before",
        "covered_without_added",
        "new_rule_miss_keys",
    ],
).to_csv("../plans/rows/X334/evidence/wald-audit.csv", index=False)
print(w.mover_against_identity(d))
